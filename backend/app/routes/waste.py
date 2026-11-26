"""Router for AI waste classification and analysis history endpoints."""

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorResponse
from app.schemas.waste import WasteAnalyzeResponse, WasteHistoryResponse
from app.services import waste_service

router = APIRouter(prefix="/waste", tags=["Waste Classification"])


@router.post(
    "/analyze",
    response_model=WasteAnalyzeResponse,
    responses={
        400: {"model": ErrorResponse},
        413: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse},
    },
    summary="Classify an uploaded waste image",
)
async def analyze_waste_image(
    file: UploadFile = File(..., description="Waste item image (JPG, JPEG, PNG, WEBP, max 5 MB)"),
    user_id: int | None = Query(default=None, description="Optional user ID (uses default demo user if omitted)"),
    db: Session = Depends(get_db),
) -> WasteAnalyzeResponse:
    """Validate an uploaded waste image, run AI classification, store the result, and award EcoPoints."""
    return await waste_service.analyze_waste_image(file=file, db=db, user_id=user_id)


@router.get(
    "/history",
    response_model=WasteHistoryResponse,
    responses={500: {"model": ErrorResponse}},
    summary="List waste analysis history",
)
def get_waste_history(
    limit: int = Query(default=20, ge=1, le=100, description="Maximum number of items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
    db: Session = Depends(get_db),
) -> WasteHistoryResponse:
    """Return paginated waste classification history ordered from newest to oldest."""
    return waste_service.list_waste_analyses(db=db, limit=limit, offset=offset)
