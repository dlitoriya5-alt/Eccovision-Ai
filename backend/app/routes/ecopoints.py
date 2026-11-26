"""Router for EcoPoints rewards and sustainability activity tracking."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorResponse
from app.schemas.ecopoints import (
    EcoActivityCreate,
    EcoActivityResponse,
    EcoPointsSummaryResponse,
)
from app.services import ecopoints_service

router = APIRouter(prefix="/ecopoints", tags=["EcoPoints"])


@router.get(
    "/summary",
    response_model=EcoPointsSummaryResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    summary="Get EcoPoints summary and recent activities",
)
def get_ecopoints_summary(
    user_id: int | None = Query(default=None, description="Optional user ID (defaults to demo user)"),
    limit: int = Query(default=10, ge=1, le=50, description="Number of recent activities to include"),
    db: Session = Depends(get_db),
) -> EcoPointsSummaryResponse:
    """Return total EcoPoints, activity counts, recent activities, and breakdown from SQLite."""
    return ecopoints_service.get_ecopoints_summary(
        db=db, user_id=user_id, recent_limit=limit
    )


@router.post(
    "/activities",
    response_model=EcoActivityResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
    summary="Record a sustainability activity and award EcoPoints",
)
def create_eco_activity(
    payload: EcoActivityCreate,
    db: Session = Depends(get_db),
) -> EcoActivityResponse:
    """Validate activity type, calculate EcoPoints on the backend, and persist atomically."""
    return ecopoints_service.award_ecopoints(db=db, payload=payload)
