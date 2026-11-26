"""Application configuration loaded from environment variables."""

from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)


def _parse_bool(value: str | None, default: bool = False) -> bool:
    """Parse a boolean environment variable safely."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_origins(value: str | None, environment: str = "development") -> list[str]:
    """Parse comma-separated CORS origins; forbid wildcard origins in production."""
    if not value:
        if environment.strip().lower() == "production":
            return []
        return [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5173",
        ]
    origins = [origin.strip() for origin in value.split(",") if origin.strip()]
    if environment.strip().lower() == "production":
        origins = [origin for origin in origins if origin != "*"]
    return origins


class Settings(BaseModel):
    """Typed runtime settings for EcoVision AI."""

    app_name: str = Field(default_factory=lambda: os.getenv("APP_NAME", "EcoVision AI"))
    app_tagline: str = Field(
        default_factory=lambda: os.getenv("APP_TAGLINE", "See Waste. Sort Smart. Save Earth.")
    )
    app_version: str = Field(default_factory=lambda: os.getenv("APP_VERSION", "0.1.0"))
    environment: str = Field(default_factory=lambda: os.getenv("ENVIRONMENT", "development"))
    debug: bool = Field(default_factory=lambda: _parse_bool(os.getenv("DEBUG"), default=True))

    host: str = Field(default_factory=lambda: os.getenv("HOST", "127.0.0.1"))
    port: int = Field(default_factory=lambda: int(os.getenv("PORT", "8000")))

    database_url: str = Field(
        default_factory=lambda: os.getenv("DATABASE_URL", "sqlite:///./ecovision.db")
    )
    cors_origins: list[str] = Field(
        default_factory=lambda: _parse_origins(
            os.getenv("CORS_ORIGINS"),
            os.getenv("ENVIRONMENT", "development"),
        )
    )

    upload_dir: Path = Field(
        default_factory=lambda: Path(os.getenv("UPLOAD_DIR", "uploads"))
    )
    max_upload_size_mb: int = Field(
        default_factory=lambda: int(os.getenv("MAX_UPLOAD_SIZE_MB", "5"))
    )

    waste_model_id: str = Field(
        default_factory=lambda: os.getenv(
            "WASTE_MODEL_ID", "watersplash/waste-classification"
        )
    )
    waste_confidence_threshold: float = Field(
        default_factory=lambda: float(os.getenv("WASTE_CONFIDENCE_THRESHOLD", "0.55"))
    )

    ai_vision_api_key: str | None = Field(
        default_factory=lambda: os.getenv("AI_VISION_API_KEY") or None
    )
    chat_provider: str = Field(
        default_factory=lambda: os.getenv("CHAT_PROVIDER", "gemini").strip().lower()
    )
    chat_model: str | None = Field(
        default_factory=lambda: os.getenv("CHAT_MODEL") or None
    )
    chat_timeout_seconds: float = Field(
        default_factory=lambda: float(os.getenv("CHAT_TIMEOUT_SECONDS", "20"))
    )
    chat_llm_api_key: str | None = Field(
        default_factory=lambda: os.getenv("CHAT_LLM_API_KEY") or None
    )
    gemini_api_key: str | None = Field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY") or None
    )
    mistral_api_key: str | None = Field(
        default_factory=lambda: os.getenv("MISTRAL_API_KEY") or None
    )

    @property
    def resolved_upload_dir(self) -> Path:
        """Return an absolute path for the upload directory."""
        if self.upload_dir.is_absolute():
            return self.upload_dir
        return BASE_DIR / self.upload_dir

    @property
    def max_upload_size_bytes(self) -> int:
        """Return the maximum upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
