"""Main FastAPI application entry point for EcoVision AI."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import init_db
from app.routes import api_router
from app.schemas.common import RootResponse
from app.utils.exceptions import register_exception_handlers
from app.utils.file_utils import ensure_upload_dir

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Initialize required local directories and database tables on startup."""
    ensure_upload_dir()
    init_db()
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    application = FastAPI(
        title=settings.app_name,
        description=(
            f"{settings.app_tagline} — Backend API for waste image classification, "
            "disposal guidance, EcoPoints rewards, and sustainability analytics."
        ),
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept", "Origin"],
    )

    register_exception_handlers(application)
    application.include_router(api_router)

    upload_dir = ensure_upload_dir()
    application.mount("/uploads", StaticFiles(directory=str(upload_dir)), name="uploads")

    @application.get("/", response_model=RootResponse, tags=["Root"])
    def read_root() -> RootResponse:
        """Return basic API metadata and discovery links."""
        return RootResponse(
            name=settings.app_name,
            tagline=settings.app_tagline,
            version=settings.app_version,
            environment=settings.environment,
            docs_url="/docs",
            health_url="/api/health",
        )

    return application


app = create_app()
