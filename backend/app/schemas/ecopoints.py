"""Pydantic schemas for EcoPoints and EcoActivity resources."""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import UTCDatetime


class EcoActivityCreate(BaseModel):
    """Schema for recording a new EcoActivity (points are strictly calculated by backend)."""

    model_config = ConfigDict(extra="forbid")

    activity_type: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Allowed values: 'waste_analysis', 'disposal_action', 'campus_waste_report'.",
    )
    description: str = Field(..., min_length=1, max_length=500)
    user_id: int | None = None
    reference_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
        description="Optional idempotency reference key to prevent duplicate submissions.",
    )

    @field_validator("activity_type", "description")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        """Reject whitespace-only strings."""
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be empty or whitespace only.")
        return stripped


class EcoActivityResponse(BaseModel):
    """Schema returned for a recorded EcoActivity."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None = None
    activity_type: str
    points: int
    description: str
    reference_id: str | None = None
    created_at: UTCDatetime


class ActivityBreakdownItem(BaseModel):
    """Aggregated counts and points for one activity type."""

    activity_type: str
    count: int
    total_points: int


class EcoPointsSummaryResponse(BaseModel):
    """Aggregated EcoPoints summary calculated from SQLite."""

    user_id: int
    username: str
    total_points: int
    total_activities: int
    recent_activities: list[EcoActivityResponse]
    activity_breakdown: list[ActivityBreakdownItem]
