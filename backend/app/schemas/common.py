"""Shared API response and error schemas."""

from datetime import datetime, timezone
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, Field


def _ensure_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes (such as SQLite timestamps) to UTC."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


UTCDatetime = Annotated[datetime, AfterValidator(_ensure_utc)]


class RootResponse(BaseModel):
    """Response schema for the root endpoint."""

    name: str
    tagline: str
    version: str
    environment: str
    docs_url: str
    health_url: str


class HealthResponse(BaseModel):
    """Response schema for the health-check endpoint."""

    status: str = Field(..., examples=["healthy"])
    app_name: str
    version: str
    environment: str
    database: str = Field(..., examples=["connected"])
    timestamp: UTCDatetime


class ErrorResponse(BaseModel):
    """Standardized API error response."""

    error: str
    detail: str
    status_code: int
    path: str | None = None
    extra: dict[str, Any] | None = None
