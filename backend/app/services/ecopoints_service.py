"""EcoPoints rewards and activity tracking service backed by SQLite."""

from datetime import datetime, timedelta, timezone
import logging

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.eco_activity import EcoActivity
from app.models.user import User
from app.schemas.ecopoints import (
    ActivityBreakdownItem,
    EcoActivityCreate,
    EcoActivityResponse,
    EcoPointsSummaryResponse,
)
from app.utils.exceptions import (
    DuplicateActivityError,
    InvalidActivityError,
    ResourceNotFoundError,
)

logger = logging.getLogger(__name__)

ACTIVITY_POINT_RULES: dict[str, int] = {
    "waste_analysis": 5,
    "disposal_action": 10,
    "campus_waste_report": 15,
}

DEFAULT_USER_USERNAME = "eco_demo"
DEFAULT_USER_EMAIL = "demo@ecovision.local"
DEFAULT_USER_FULL_NAME = "EcoVision Demo User"
DUPLICATE_COOLDOWN_SECONDS = 60


def _ensure_utc(dt: datetime) -> datetime:
    """Normalize naive SQLite datetimes to UTC for safe comparison."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def resolve_user(db: Session, user_id: int | None = None) -> User:
    """Fetch a user by ID or return/create the default hackathon demo user."""
    if user_id is not None:
        user = db.scalar(select(User).where(User.id == user_id))
        if user is None:
            raise ResourceNotFoundError(f"User with id {user_id} was not found.")
        return user

    demo_user = db.scalar(select(User).where(User.username == DEFAULT_USER_USERNAME))
    if demo_user is None:
        demo_user = User(
            username=DEFAULT_USER_USERNAME,
            email=DEFAULT_USER_EMAIL,
            full_name=DEFAULT_USER_FULL_NAME,
            eco_points=0,
            is_active=True,
        )
        db.add(demo_user)
        db.flush()
    return demo_user


def get_points_for_activity(activity_type: str) -> tuple[str, int]:
    """Validate an activity type and return its normalized name and backend point value."""
    normalized = activity_type.strip().lower()
    if normalized not in ACTIVITY_POINT_RULES:
        allowed = ", ".join(sorted(ACTIVITY_POINT_RULES))
        raise InvalidActivityError(
            f"Invalid activity_type '{activity_type}'. Allowed values: {allowed}."
        )
    return normalized, ACTIVITY_POINT_RULES[normalized]


def _check_duplicate_activity(
    db: Session,
    *,
    user_id: int,
    activity_type: str,
    description: str,
    reference_id: str | None,
) -> None:
    """Prevent duplicate reference_id submissions or rapid identical double-submissions."""
    if reference_id is not None:
        existing_ref = db.scalar(
            select(EcoActivity).where(EcoActivity.reference_id == reference_id)
        )
        if existing_ref is not None:
            raise DuplicateActivityError(
                f"Activity with reference_id '{reference_id}' has already been recorded."
            )

    cutoff = datetime.now(timezone.utc) - timedelta(seconds=DUPLICATE_COOLDOWN_SECONDS)
    recent_match = db.scalar(
        select(EcoActivity)
        .where(
            EcoActivity.user_id == user_id,
            EcoActivity.activity_type == activity_type,
            EcoActivity.description == description,
        )
        .order_by(EcoActivity.created_at.desc(), EcoActivity.id.desc())
        .limit(1)
    )
    if recent_match is not None and _ensure_utc(recent_match.created_at) >= cutoff:
        raise DuplicateActivityError(
            "Duplicate activity submission detected within the cooldown window."
        )


def award_ecopoints(
    db: Session,
    payload: EcoActivityCreate,
) -> EcoActivityResponse:
    """Validate, record an EcoActivity, and atomically update the user's EcoPoints balance."""
    normalized_type, awarded_points = get_points_for_activity(payload.activity_type)
    clean_description = payload.description.strip()
    clean_reference = payload.reference_id.strip() if payload.reference_id else None

    try:
        user = resolve_user(db, payload.user_id)
        _check_duplicate_activity(
            db,
            user_id=user.id,
            activity_type=normalized_type,
            description=clean_description,
            reference_id=clean_reference,
        )

        activity = EcoActivity(
            user_id=user.id,
            activity_type=normalized_type,
            points=awarded_points,
            description=clean_description,
            reference_id=clean_reference,
        )
        db.add(activity)
        user.eco_points += awarded_points
        db.commit()
        db.refresh(activity)
    except DuplicateActivityError:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateActivityError(
            "This activity has already been recorded."
        ) from exc
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database transaction failed while awarding EcoPoints.")
        raise

    return EcoActivityResponse.model_validate(activity)


def award_points_for_waste_analysis(
    db: Session,
    *,
    user: User,
    analysis_id: int,
    predicted_category: str,
) -> tuple[int, EcoActivity | None]:
    """Award EcoPoints for a completed WasteAnalysis inside the caller's DB transaction."""
    reference_id = f"waste_analysis:{analysis_id}"
    existing = db.scalar(
        select(EcoActivity).where(EcoActivity.reference_id == reference_id)
    )
    if existing is not None:
        return 0, None

    points = ACTIVITY_POINT_RULES["waste_analysis"]
    activity = EcoActivity(
        user_id=user.id,
        activity_type="waste_analysis",
        points=points,
        description=f"Completed waste image analysis #{analysis_id} ({predicted_category}).",
        reference_id=reference_id,
    )
    db.add(activity)
    user.eco_points += points
    db.flush()
    return points, activity


def get_ecopoints_summary(
    db: Session,
    user_id: int | None = None,
    recent_limit: int = 10,
) -> EcoPointsSummaryResponse:
    """Return real EcoPoints totals, recent activities, and per-type breakdown from SQLite."""
    user = resolve_user(db, user_id)
    db.commit()
    db.refresh(user)

    total_activities = (
        db.scalar(
            select(func.count())
            .select_from(EcoActivity)
            .where(EcoActivity.user_id == user.id)
        )
        or 0
    )

    recent_rows = db.scalars(
        select(EcoActivity)
        .where(EcoActivity.user_id == user.id)
        .order_by(EcoActivity.created_at.desc(), EcoActivity.id.desc())
        .limit(recent_limit)
    ).all()

    breakdown_rows = db.execute(
        select(
            EcoActivity.activity_type,
            func.count(EcoActivity.id),
            func.coalesce(func.sum(EcoActivity.points), 0),
        )
        .where(EcoActivity.user_id == user.id)
        .group_by(EcoActivity.activity_type)
        .order_by(EcoActivity.activity_type.asc())
    ).all()

    return EcoPointsSummaryResponse(
        user_id=user.id,
        username=user.username,
        total_points=user.eco_points,
        total_activities=total_activities,
        recent_activities=[
            EcoActivityResponse.model_validate(row) for row in recent_rows
        ],
        activity_breakdown=[
            ActivityBreakdownItem(
                activity_type=row[0],
                count=int(row[1]),
                total_points=int(row[2]),
            )
            for row in breakdown_rows
        ],
    )
