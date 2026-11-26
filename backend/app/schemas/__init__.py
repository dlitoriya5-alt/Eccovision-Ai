"""Pydantic schemas package."""

from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    CategoryBreakdown,
    DailyAnalysisTrendItem,
)
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.schemas.common import ErrorResponse, HealthResponse, RootResponse
from app.schemas.ecopoints import (
    ActivityBreakdownItem,
    EcoActivityCreate,
    EcoActivityResponse,
    EcoPointsSummaryResponse,
)
from app.schemas.user import UserCreate, UserResponse
from app.schemas.waste import (
    DisposalGuide,
    WasteAnalysisCreate,
    WasteAnalysisResponse,
    WasteAnalyzeResponse,
    WasteHistoryItem,
    WasteHistoryResponse,
)

__all__ = [
    "RootResponse",
    "HealthResponse",
    "ErrorResponse",
    "UserCreate",
    "UserResponse",
    "DisposalGuide",
    "WasteAnalysisCreate",
    "WasteAnalysisResponse",
    "WasteAnalyzeResponse",
    "WasteHistoryItem",
    "WasteHistoryResponse",
    "EcoActivityCreate",
    "EcoActivityResponse",
    "ActivityBreakdownItem",
    "EcoPointsSummaryResponse",
    "CategoryBreakdown",
    "DailyAnalysisTrendItem",
    "AnalyticsSummaryResponse",
    "ChatMessageRequest",
    "ChatMessageResponse",
]
