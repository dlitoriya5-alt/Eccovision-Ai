"""Custom exceptions and global FastAPI error handlers."""

import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.common import ErrorResponse

logger = logging.getLogger(__name__)


class EcoVisionException(Exception):
    """Base application exception."""

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error: str = "application_error",
        extra: dict[str, Any] | None = None,
    ) -> None:
        self.detail = detail
        self.status_code = status_code
        self.error = error
        self.extra = extra
        super().__init__(detail)


class FeatureNotImplementedError(EcoVisionException):
    """Raised when a planned API endpoint is not implemented yet."""

    def __init__(self, feature: str) -> None:
        super().__init__(
            detail=f"{feature} is not implemented yet. This endpoint is a placeholder for a later step.",
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            error="not_implemented",
        )


class InvalidFileError(EcoVisionException):
    """Raised when an uploaded file fails format, size, or image verification."""

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error: str = "invalid_file",
    ) -> None:
        super().__init__(
            detail=detail,
            status_code=status_code,
            error=error,
        )


class ModelUnavailableError(EcoVisionException):
    """Raised when the waste classification model cannot be loaded or reached."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error="model_unavailable",
        )


class ClassificationError(EcoVisionException):
    """Raised when image classification inference fails unexpectedly."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error="classification_error",
        )


class AIProviderUnavailableError(EcoVisionException):
    """Raised when the configured EcoChat AI provider is unavailable or unconfigured."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error="ai_provider_unavailable",
        )


class AIProviderTimeoutError(EcoVisionException):
    """Raised when the configured EcoChat AI provider times out."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            error="ai_provider_timeout",
        )


class InvalidActivityError(EcoVisionException):
    """Raised when an unknown or invalid EcoPoints activity type is submitted."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_activity_type",
        )


class DuplicateActivityError(EcoVisionException):
    """Raised when a duplicate EcoPoints activity submission is detected."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_409_CONFLICT,
            error="duplicate_activity",
        )


class ResourceNotFoundError(EcoVisionException):
    """Raised when a requested database record does not exist."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_404_NOT_FOUND,
            error="not_found",
        )


def _error_json(
    request: Request,
    status_code: int,
    error: str,
    detail: str,
    extra: dict[str, Any] | None = None,
) -> JSONResponse:
    """Build a consistent JSON error response."""
    payload = ErrorResponse(
        error=error,
        detail=detail,
        status_code=status_code,
        path=request.url.path,
        extra=extra,
    )
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(payload.model_dump()),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application."""

    @app.exception_handler(EcoVisionException)
    async def handle_ecovision_exception(
        request: Request, exc: EcoVisionException
    ) -> JSONResponse:
        return _error_json(
            request=request,
            status_code=exc.status_code,
            error=exc.error,
            detail=exc.detail,
            extra=exc.extra,
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        return _error_json(
            request=request,
            status_code=exc.status_code,
            error="http_error",
            detail=str(exc.detail),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _error_json(
            request=request,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            error="validation_error",
            detail="Request validation failed.",
            extra={"errors": exc.errors()},
        )

    @app.exception_handler(SQLAlchemyError)
    async def handle_sqlalchemy_error(
        request: Request, exc: SQLAlchemyError
    ) -> JSONResponse:
        logger.exception("Database error on %s", request.url.path, exc_info=exc)
        return _error_json(
            request=request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error="database_error",
            detail="A database error occurred while processing the request.",
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unhandled error on %s", request.url.path, exc_info=exc)
        return _error_json(
            request=request,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error="internal_server_error",
            detail="An unexpected internal server error occurred.",
        )
