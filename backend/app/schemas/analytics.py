"""Pydantic schemas for waste analytics endpoints."""

from pydantic import BaseModel

from app.schemas.waste import WasteHistoryItem


class CategoryBreakdown(BaseModel):
    """Count and share for a single waste category."""

    category: str
    count: int
    percentage: float


class DailyAnalysisTrendItem(BaseModel):
    """Daily count breakdown of waste analyses."""

    date: str
    count: int
    recyclable_count: int
    non_recyclable_count: int
    uncertain_count: int


class AnalyticsSummaryResponse(BaseModel):
    """Aggregated waste analytics summary derived from real SQLite records."""

    total_analyses: int
    category_distribution: list[CategoryBreakdown]
    recyclable_count: int
    non_recyclable_count: int
    uncertain_count: int
    recyclable_percentage: float
    recent_analyses: list[WasteHistoryItem]
    daily_analysis_trend: list[DailyAnalysisTrendItem]
    prediction_note: str
