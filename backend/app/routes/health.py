"""Health-check router."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorResponse, HealthResponse
from app.services.health_service import check_health

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=HealthResponse,
    responses={500: {"model": ErrorResponse}},
    summary="Check API and database health",
)
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Return service health status and verify SQLite database connectivity."""
    return check_health(db)
