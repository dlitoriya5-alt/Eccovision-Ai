"""Real SQLite-backed waste sorting analytics service."""

from collections import Counter, defaultdict
from datetime import timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.waste_analysis import WasteAnalysis
from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    CategoryBreakdown,
    DailyAnalysisTrendItem,
)
from app.schemas.waste import WasteHistoryItem
from app.utils.file_utils import sanitize_image_url


def _is_uncertain_record(row: WasteAnalysis, threshold: float) -> bool:
    """Return True if a stored analysis represents an uncertain/low-confidence result."""
    return row.predicted_category.startswith("Uncertain") or row.confidence < threshold


def get_analytics_summary(
    db: Session, recent_limit: int = 10
) -> AnalyticsSummaryResponse:
    """Compute waste classification statistics from stored WasteAnalysis records."""
    threshold = get_settings().waste_confidence_threshold

    rows = db.scalars(
        select(WasteAnalysis).order_by(
            WasteAnalysis.created_at.desc(), WasteAnalysis.id.desc()
        )
    ).all()

    total_analyses = len(rows)
    recyclable_count = 0
    non_recyclable_count = 0
    uncertain_count = 0
    category_counts: Counter[str] = Counter()
    daily_buckets: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "count": 0,
            "recyclable_count": 0,
            "non_recyclable_count": 0,
            "uncertain_count": 0,
        }
    )

    for row in rows:
        category_counts[row.predicted_category] += 1
        created_utc = (
            row.created_at.replace(tzinfo=timezone.utc)
            if row.created_at.tzinfo is None
            else row.created_at.astimezone(timezone.utc)
        )
        date_key = created_utc.date().isoformat()
        bucket = daily_buckets[date_key]
        bucket["count"] += 1

        if _is_uncertain_record(row, threshold):
            uncertain_count += 1
            bucket["uncertain_count"] += 1
        elif row.is_recyclable:
            recyclable_count += 1
            bucket["recyclable_count"] += 1
        else:
            non_recyclable_count += 1
            bucket["non_recyclable_count"] += 1

    confident_total = recyclable_count + non_recyclable_count
    recyclable_percentage = (
        round((recyclable_count / confident_total) * 100.0, 2)
        if confident_total > 0
        else 0.0
    )

    category_distribution = [
        CategoryBreakdown(
            category=category,
            count=count,
            percentage=round((count / total_analyses) * 100.0, 2)
            if total_analyses > 0
            else 0.0,
        )
        for category, count in sorted(
            category_counts.items(), key=lambda item: (-item[1], item[0])
        )
    ]

    daily_analysis_trend = [
        DailyAnalysisTrendItem(
            date=date_key,
            count=counts["count"],
            recyclable_count=counts["recyclable_count"],
            non_recyclable_count=counts["non_recyclable_count"],
            uncertain_count=counts["uncertain_count"],
        )
        for date_key, counts in sorted(daily_buckets.items())
    ]

    recent_analyses = [
        WasteHistoryItem(
            analysis_id=row.id,
            predicted_category=row.predicted_category,
            confidence=row.confidence,
            is_confident=not _is_uncertain_record(row, threshold),
            is_recyclable=row.is_recyclable,
            disposal_instructions=row.disposal_instructions,
            image_url=sanitize_image_url(row.image_path),
            created_at=row.created_at,
        )
        for row in rows[:recent_limit]
    ]

    return AnalyticsSummaryResponse(
        total_analyses=total_analyses,
        category_distribution=category_distribution,
        recyclable_count=recyclable_count,
        non_recyclable_count=non_recyclable_count,
        uncertain_count=uncertain_count,
        recyclable_percentage=recyclable_percentage,
        recent_analyses=recent_analyses,
        daily_analysis_trend=daily_analysis_trend,
        prediction_note=(
            "Statistics reflect AI model predictions stored in SQLite and exclude uncertain "
            "predictions from recyclable_percentage. Actual recycling outcomes depend on local "
            "municipal rules and item cleanliness."
        ),
    )
