"""Health check service."""

from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.schemas.common import HealthResponse


def check_health(db: Session) -> HealthResponse:
    """Verify database connectivity and return application health status."""
    settings = get_settings()
    db.execute(text("SELECT 1"))
    return HealthResponse(
        status="healthy",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        database="connected",
        timestamp=datetime.now(timezone.utc),
    )
