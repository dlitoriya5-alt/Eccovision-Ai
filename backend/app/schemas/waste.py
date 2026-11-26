"""Pydantic schemas for WasteAnalysis resources."""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDatetime


class WasteAnalysisBase(BaseModel):
    """Shared fields for waste classification records."""

    image_path: str = Field(..., min_length=1, max_length=500)
    predicted_category: str = Field(..., min_length=1, max_length=100)
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_recyclable: bool
    disposal_instructions: str = Field(..., min_length=1)


class WasteAnalysisCreate(WasteAnalysisBase):
    """Schema for persisting a waste analysis record."""

    user_id: int | None = None


class WasteAnalysisResponse(WasteAnalysisBase):
    """Schema returned for a stored waste analysis ORM record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int | None = None
    created_at: UTCDatetime


class DisposalGuide(BaseModel):
    """Structured smart disposal guidance for a classified waste category."""

    category_name: str
    recycling_status: str
    is_recyclable: bool
    disposal_instructions: str
    preparation_steps: list[str]
    environmental_impact: str
    safety_warnings: list[str]
    suggested_bin: str


class WasteAnalyzeResponse(BaseModel):
    """API response returned after classifying an uploaded waste image."""

    analysis_id: int
    predicted_category: str
    raw_label: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_confident: bool
    confidence_message: str
    is_recyclable: bool
    disposal_instructions: str
    disposal_guide: DisposalGuide
    image_url: str
    points_awarded: int = 0
    total_eco_points: int | None = None
    created_at: UTCDatetime


class WasteHistoryItem(BaseModel):
    """Public summary item for waste analysis history."""

    analysis_id: int
    predicted_category: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    is_confident: bool
    is_recyclable: bool
    disposal_instructions: str
    image_url: str
    created_at: UTCDatetime


class WasteHistoryResponse(BaseModel):
    """Paginated response for waste analysis history."""

    total: int
    limit: int
    offset: int
    items: list[WasteHistoryItem]
