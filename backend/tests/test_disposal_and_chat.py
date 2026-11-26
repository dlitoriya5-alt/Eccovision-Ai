"""Tests for Smart Disposal Guide (12 categories) and EcoChat AI endpoint."""

from io import BytesIO
from pathlib import Path
import re
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
import httpx
from PIL import Image
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import Settings, get_settings
from app.database import Base, get_db
from app.main import app
from app.services import classification_service
from app.services.classification_service import ClassificationResult
from app.services.disposal_service import (
    DISPOSAL_GUIDES,
    SUPPORTED_WASTE_CATEGORIES,
    get_disposal_guide,
)


def _make_image_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (128, 128), color=(60, 120, 180)).save(buf, format="JPEG")
    return buf.getvalue()


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide an isolated SQLite DB, upload dir, and configurable Settings per test."""
    db_path = tmp_path / "test_ecovision.db"
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    def apply_settings(custom_settings: Settings) -> None:
        monkeypatch.setattr("app.config.get_settings", lambda: custom_settings)
        monkeypatch.setattr("app.utils.file_utils.get_settings", lambda: custom_settings)
        monkeypatch.setattr("app.services.classification_service.get_settings", lambda: custom_settings)
        monkeypatch.setattr("app.services.waste_service.get_settings", lambda: custom_settings)
        monkeypatch.setattr("app.services.chat_service.get_settings", lambda: custom_settings)

    default_settings = Settings(
        database_url=f"sqlite:///{db_path}",
        upload_dir=upload_dir,
        max_upload_size_mb=5,
        waste_model_id="watersplash/waste-classification",
        waste_confidence_threshold=0.55,
        chat_provider="gemini",
        chat_model="gemini-2.5-flash",
        chat_timeout_seconds=10.0,
        chat_llm_api_key="test-secret-key-do-not-leak",
    )
    apply_settings(default_settings)
    app.dependency_overrides[get_db] = override_get_db
    get_settings.cache_clear()

    with TestClient(app) as client:
        yield {
            "client": client,
            "db_path": db_path,
            "upload_dir": upload_dir,
            "apply_settings": apply_settings,
        }

    app.dependency_overrides.clear()
    engine.dispose()


def test_disposal_guidance_covers_all_12_categories():
    """All 12 model categories have complete, non-empty structured guidance."""
    assert len(SUPPORTED_WASTE_CATEGORIES) == 12
    for category in SUPPORTED_WASTE_CATEGORIES:
        assert category in DISPOSAL_GUIDES
        guide = get_disposal_guide(category)
        assert guide.category_name
        assert guide.recycling_status
        assert guide.disposal_instructions
        assert len(guide.preparation_steps) >= 2
        assert guide.environmental_impact
        assert guide.suggested_bin
        combined_text = " ".join(
            [
                guide.disposal_instructions,
                guide.environmental_impact,
                *guide.preparation_steps,
                *guide.safety_warnings,
            ]
        )
        assert not re.search(r"\b\d+\s*%", combined_text)
        assert "co2" not in combined_text.lower()


def test_battery_safety_instructions():
    """Battery guidance marks hazardous waste, prohibits trash/opening/burning, and points to drop-off."""
    guide = get_disposal_guide("battery")
    assert guide.is_recyclable is False
    assert "hazardous" in guide.recycling_status.lower()

    full_text = " ".join(
        [guide.disposal_instructions, *guide.preparation_steps, *guide.safety_warnings, guide.suggested_bin]
    ).lower()
    assert "never" in full_text
    assert "household trash" in full_text or "ordinary household" in full_text
    assert "open" in full_text
    assert "burn" in full_text
    assert "e-waste" in full_text or "authorized battery" in full_text


def test_category_specific_disposal_practices():
    """Verify composting, broken glass safety, textile reuse, and trash local-rule guidance."""
    bio = get_disposal_guide("biological")
    assert bio.is_recyclable is False
    assert "compost" in bio.disposal_instructions.lower()

    for glass_key in ("brown-glass", "green-glass", "white-glass"):
        glass = get_disposal_guide(glass_key)
        assert glass.is_recyclable is True
        assert "broken" in " ".join(glass.safety_warnings).lower()
        assert "local" in glass.disposal_instructions.lower()

    for textile_key in ("clothes", "shoes"):
        textile = get_disposal_guide(textile_key)
        assert textile.is_recyclable is False
        assert "donate" in textile.disposal_instructions.lower() or "reuse" in textile.disposal_instructions.lower()

    trash = get_disposal_guide("trash")
    assert trash.is_recyclable is False
    assert "local" in trash.disposal_instructions.lower()


def test_waste_analyze_includes_smart_disposal_guide(isolated_client):
    """POST /api/waste/analyze returns structured disposal_guide matching the predicted category."""
    client: TestClient = isolated_client["client"]
    battery_guide = get_disposal_guide("battery")
    mocked_result = ClassificationResult(
        raw_label="battery",
        predicted_category=battery_guide.category_name,
        confidence=0.91,
        is_confident=True,
        confidence_message="Identified as Battery (Hazardous / E-Waste) with 91.0% confidence.",
        is_recyclable=battery_guide.is_recyclable,
        disposal_instructions=battery_guide.disposal_instructions,
        disposal_guide=battery_guide,
    )

    with patch.object(classification_service, "classify_image", return_value=mocked_result):
        resp = client.post(
            "/api/waste/analyze",
            files={"file": ("battery.jpg", _make_image_bytes(), "image/jpeg")},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["predicted_category"] == "Battery (Hazardous / E-Waste)"
    assert body["is_recyclable"] is False
    guide = body["disposal_guide"]
    assert guide["category_name"] == "Battery (Hazardous / E-Waste)"
    assert guide["is_recyclable"] is False
    assert len(guide["preparation_steps"]) >= 2
    assert len(guide["safety_warnings"]) >= 1
    assert "collection" in guide["suggested_bin"].lower()


def test_chat_validation_rules(isolated_client):
    """POST /api/chat rejects empty, whitespace-only, missing, and >2000 char messages."""
    client: TestClient = isolated_client["client"]

    for invalid_payload in [{}, {"message": ""}, {"message": "    \n\t  "}, {"message": "a" * 2001}]:
        resp = client.post("/api/chat", json=invalid_payload)
        assert resp.status_code == 422
        assert resp.json()["error"] == "validation_error"


def test_chat_success_gemini_provider(isolated_client):
    """POST /api/chat returns a clean reply from the mocked Gemini provider without exposing keys."""
    client: TestClient = isolated_client["client"]

    mock_http_response = httpx.Response(
        status_code=200,
        json={
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": (
                                    "Rinse plastic bottles before recycling, and check your local "
                                    "municipal rules because accepted plastic types can vary."
                                )
                            }
                        ]
                    }
                }
            ]
        },
    )

    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_http_response)) as mock_post:
        resp = client.post(
            "/api/chat",
            json={"message": "How should I prepare plastic bottles for recycling?"},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert "Rinse plastic bottles" in body["reply"]
    assert body["model"] == "gemini-2.5-flash"
    assert body["provider"] == "gemini"

    call_args = mock_post.call_args
    called_url = call_args.args[0] if call_args.args else call_args.kwargs["url"]
    called_headers = call_args.kwargs["headers"]
    assert "test-secret-key-do-not-leak" not in called_url
    assert called_headers["x-goog-api-key"] == "test-secret-key-do-not-leak"


def test_chat_success_mistral_provider(isolated_client):
    """POST /api/chat supports switching to the Mistral provider via configuration."""
    client: TestClient = isolated_client["client"]
    apply_settings = isolated_client["apply_settings"]
    db_path: Path = isolated_client["db_path"]
    upload_dir: Path = isolated_client["upload_dir"]

    apply_settings(
        Settings(
            database_url=f"sqlite:///{db_path}",
            upload_dir=upload_dir,
            chat_provider="mistral",
            chat_model="mistral-small-latest",
            chat_timeout_seconds=10.0,
            mistral_api_key="mistral-secret-key",
        )
    )

    mock_http_response = httpx.Response(
        status_code=200,
        json={
            "choices": [
                {
                    "message": {
                        "content": "Take spent batteries to an authorized battery drop-off point, never household trash."
                    }
                }
            ]
        },
    )

    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=mock_http_response)):
        resp = client.post(
            "/api/chat",
            json={"message": "Where do I dispose of old AA batteries?"},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert "battery drop-off" in body["reply"].lower()
    assert body["provider"] == "mistral"
    assert body["model"] == "mistral-small-latest"


def test_chat_provider_timeout_returns_504(isolated_client):
    """Timeout from the AI provider returns HTTP 504 with safe error payload."""
    client: TestClient = isolated_client["client"]

    with patch(
        "httpx.AsyncClient.post",
        new=AsyncMock(side_effect=httpx.ReadTimeout("Upstream timed out")),
    ):
        resp = client.post(
            "/api/chat",
            json={"message": "Can I compost banana peels?"},
        )

    assert resp.status_code == 504
    body = resp.json()
    assert body["error"] == "ai_provider_timeout"
    assert "test-secret-key-do-not-leak" not in str(body)


def test_chat_provider_unavailable_when_missing_key_or_upstream_error(isolated_client):
    """Missing API key or upstream provider failure returns HTTP 503 without fake replies."""
    client: TestClient = isolated_client["client"]
    apply_settings = isolated_client["apply_settings"]
    db_path: Path = isolated_client["db_path"]
    upload_dir: Path = isolated_client["upload_dir"]

    error_response = httpx.Response(status_code=503, json={"error": "overloaded"})
    with patch("httpx.AsyncClient.post", new=AsyncMock(return_value=error_response)):
        resp_upstream = client.post(
            "/api/chat",
            json={"message": "What goes in the green bin?"},
        )
    assert resp_upstream.status_code == 503
    assert resp_upstream.json()["error"] == "ai_provider_unavailable"
    assert "test-secret-key-do-not-leak" not in str(resp_upstream.json())

    apply_settings(
        Settings(
            database_url=f"sqlite:///{db_path}",
            upload_dir=upload_dir,
            chat_provider="gemini",
            chat_llm_api_key=None,
            gemini_api_key=None,
        )
    )
    resp_no_key = client.post(
        "/api/chat",
        json={"message": "How do I recycle cardboard?"},
    )
    assert resp_no_key.status_code == 503
    assert resp_no_key.json()["error"] == "ai_provider_unavailable"
