"""Router for SQLite-backed waste sorting analytics endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics import AnalyticsSummaryResponse
from app.schemas.common import ErrorResponse
from app.services import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/summary",
    response_model=AnalyticsSummaryResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Get real waste sorting analytics summary",
)
def get_analytics_summary(
    recent_limit: int = Query(default=10, ge=1, le=50, description="Number of recent analyses to include"),
    db: Session = Depends(get_db),
) -> AnalyticsSummaryResponse:
    """Return aggregated waste analytics derived from stored WasteAnalysis records."""
    return analytics_service.get_analytics_summary(db=db, recent_limit=recent_limit)
