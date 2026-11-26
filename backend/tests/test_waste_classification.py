"""Tests for waste image upload, AI classification, SQLite persistence, and history."""

from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.config import Settings, get_settings
from app.database import Base, get_db
from app.main import app
from app.models.waste_analysis import WasteAnalysis
from app.services import classification_service
from app.services.classification_service import ClassificationResult
from app.utils.exceptions import ModelUnavailableError


def _make_image_bytes(fmt: str = "JPEG", size: tuple[int, int] = (128, 128), color: tuple[int, int, int] = (40, 140, 80)) -> bytes:
    """Generate valid in-memory image bytes using Pillow."""
    buffer = BytesIO()
    Image.new("RGB", size, color=color).save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.fixture()
def test_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide an isolated SQLite database and upload directory per test."""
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

    custom_settings = Settings(
        database_url=f"sqlite:///{db_path}",
        upload_dir=upload_dir,
        max_upload_size_mb=5,
        waste_model_id="watersplash/waste-classification",
        waste_confidence_threshold=0.55,
    )

    monkeypatch.setattr("app.config.get_settings", lambda: custom_settings)
    monkeypatch.setattr("app.utils.file_utils.get_settings", lambda: custom_settings)
    monkeypatch.setattr("app.services.classification_service.get_settings", lambda: custom_settings)
    monkeypatch.setattr("app.services.waste_service.get_settings", lambda: custom_settings)

    app.dependency_overrides[get_db] = override_get_db
    get_settings.cache_clear()

    with TestClient(app) as client:
        yield {
            "client": client,
            "session_factory": TestingSessionLocal,
            "upload_dir": upload_dir,
        }

    app.dependency_overrides.clear()
    engine.dispose()


def test_valid_image_upload_and_db_record_creation(test_env):
    """Valid JPEG upload triggers inference, stores WasteAnalysis, and returns safe image_url."""
    client: TestClient = test_env["client"]
    session_factory = test_env["session_factory"]
    upload_dir: Path = test_env["upload_dir"]

    mocked_result = ClassificationResult(
        raw_label="plastic",
        predicted_category="Plastic",
        confidence=0.9234,
        is_confident=True,
        confidence_message="Identified as Plastic with 92.3% confidence.",
        is_recyclable=True,
        disposal_instructions="Empty and rinse plastic container before recycling.",
    )

    with patch.object(classification_service, "classify_image", return_value=mocked_result):
        response = client.post(
            "/api/waste/analyze",
            files={"file": ("../../malicious/bottle.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["analysis_id"] >= 1
    assert body["predicted_category"] == "Plastic"
    assert body["raw_label"] == "plastic"
    assert body["confidence"] == 0.9234
    assert body["is_confident"] is True
    assert body["is_recyclable"] is True
    assert body["image_url"].startswith("/uploads/")
    assert "malicious" not in body["image_url"]
    assert ".." not in body["image_url"]
    assert body["created_at"]

    saved_files = list(upload_dir.iterdir())
    assert len(saved_files) == 1
    assert saved_files[0].suffix == ".jpg"

    with session_factory() as db:
        row = db.scalar(select(WasteAnalysis).where(WasteAnalysis.id == body["analysis_id"]))
        assert row is not None
        assert row.predicted_category == "Plastic"
        assert row.confidence == pytest.approx(0.9234)
        assert row.is_recyclable is True
        assert row.image_path.startswith("uploads/")
        assert ":" not in row.image_path


def test_supported_image_formats_png_and_webp(test_env):
    """PNG and WEBP uploads are accepted and verified via Pillow."""
    client: TestClient = test_env["client"]
    mocked_result = ClassificationResult(
        raw_label="cardboard",
        predicted_category="Cardboard",
        confidence=0.88,
        is_confident=True,
        confidence_message="Identified as Cardboard with 88.0% confidence.",
        is_recyclable=True,
        disposal_instructions="Flatten cardboard box.",
    )

    with patch.object(classification_service, "classify_image", return_value=mocked_result):
        png_resp = client.post(
            "/api/waste/analyze",
            files={"file": ("box.png", _make_image_bytes("PNG"), "image/png")},
        )
        webp_resp = client.post(
            "/api/waste/analyze",
            files={"file": ("box.webp", _make_image_bytes("WEBP"), "image/webp")},
        )

    assert png_resp.status_code == 200
    assert webp_resp.status_code == 200


def test_invalid_file_type_rejected(test_env):
    """Non-image extensions and content types are rejected with HTTP 400."""
    client: TestClient = test_env["client"]
    response = client.post(
        "/api/waste/analyze",
        files={"file": ("notes.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["error"] == "unsupported_file_type"


def test_corrupted_image_rejected(test_env):
    """Corrupted bytes masquerading as a .jpg image are rejected with HTTP 400."""
    client: TestClient = test_env["client"]
    upload_dir: Path = test_env["upload_dir"]

    response = client.post(
        "/api/waste/analyze",
        files={"file": ("broken.jpg", b"\xff\xd8\xff\xe0corrupted-jpeg-data", "image/jpeg")},
    )
    assert response.status_code == 400
    assert response.json()["error"] == "corrupted_image"
    assert list(upload_dir.iterdir()) == []


def test_oversized_image_rejected(test_env):
    """Images exceeding the 5 MB limit are rejected with HTTP 413."""
    client: TestClient = test_env["client"]
    upload_dir: Path = test_env["upload_dir"]

    oversized_payload = b"0" * (5 * 1024 * 1024 + 128)
    response = client.post(
        "/api/waste/analyze",
        files={"file": ("huge.jpg", oversized_payload, "image/jpeg")},
    )
    assert response.status_code == 413
    assert response.json()["error"] == "file_too_large"
    assert list(upload_dir.iterdir()) == []


def test_low_confidence_returns_uncertain_message(test_env):
    """Low-confidence classification must not present the prediction as guaranteed."""
    client: TestClient = test_env["client"]
    session_factory = test_env["session_factory"]

    with patch.object(classification_service, "get_model_bundle") as mock_bundle:
        import torch

        class FakeModelConfig:
            id2label = {0: "plastic", 1: "trash"}

        class FakeOutputs:
            logits = torch.tensor([[0.04, 0.0]])

        class FakeModel:
            config = FakeModelConfig()

            def __call__(self, **kwargs):
                return FakeOutputs()

        class FakeProcessor:
            def __call__(self, images, return_tensors="pt"):
                return {"pixel_values": torch.zeros((1, 3, 224, 224))}

        mock_bundle.return_value = (FakeProcessor(), FakeModel())

        response = client.post(
            "/api/waste/analyze",
            files={"file": ("blurry.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["is_confident"] is False
    assert body["is_recyclable"] is False
    assert "Uncertain" in body["predicted_category"]
    assert "cannot confidently identify" in body["confidence_message"].lower()
    assert 0.50 <= body["confidence"] < 0.55

    with session_factory() as db:
        row = db.scalar(select(WasteAnalysis).where(WasteAnalysis.id == body["analysis_id"]))
        assert row is not None
        assert row.is_recyclable is False


def test_model_unavailable_returns_503_and_cleans_up(test_env):
    """Model loading/download failure returns 503 and deletes temporary uploaded file."""
    client: TestClient = test_env["client"]
    upload_dir: Path = test_env["upload_dir"]
    session_factory = test_env["session_factory"]

    classification_service.reset_model_cache()
    with patch.object(
        classification_service,
        "_load_processor",
        side_effect=OSError("Network unreachable"),
    ):
        response = client.post(
            "/api/waste/analyze",
            files={"file": ("can.jpg", _make_image_bytes("JPEG"), "image/jpeg")},
        )

    assert response.status_code == 503
    assert response.json()["error"] == "model_unavailable"
    assert list(upload_dir.iterdir()) == []
    with session_factory() as db:
        assert db.scalars(select(WasteAnalysis)).all() == []


def test_history_pagination_and_safe_paths(test_env):
    """GET /api/waste/history returns newest first, supports limit/offset, and hides server paths."""
    client: TestClient = test_env["client"]
    session_factory = test_env["session_factory"]

    with session_factory() as db:
        for i in range(25):
            db.add(
                WasteAnalysis(
                    image_path=f"uploads/sample_{i}.jpg",
                    predicted_category="Paper" if i % 2 == 0 else "General Trash",
                    confidence=0.85,
                    is_recyclable=(i % 2 == 0),
                    disposal_instructions="Test disposal instructions.",
                )
            )
        db.commit()

    default_resp = client.get("/api/waste/history")
    assert default_resp.status_code == 200
    default_body = default_resp.json()
    assert default_body["total"] == 25
    assert default_body["limit"] == 20
    assert default_body["offset"] == 0
    assert len(default_body["items"]) == 20
    assert default_body["items"][0]["analysis_id"] == 25
    assert default_body["items"][0]["image_url"] == "/uploads/sample_24.jpg"

    page2_resp = client.get("/api/waste/history?limit=10&offset=20")
    assert page2_resp.status_code == 200
    page2_body = page2_resp.json()
    assert len(page2_body["items"]) == 5
    assert page2_body["items"][0]["analysis_id"] == 5


def test_real_model_inference_and_history_end_to_end(test_env):
    """Run real cached Hugging Face ViT inference and verify DB + history output."""
    client: TestClient = test_env["client"]
    classification_service.reset_model_cache()

    response = client.post(
        "/api/waste/analyze",
        files={"file": ("sample.jpg", _make_image_bytes("JPEG", size=(224, 224)), "image/jpeg")},
    )
    assert response.status_code == 200
    analyzed = response.json()
    assert 0.0 <= analyzed["confidence"] <= 1.0
    assert analyzed["raw_label"]
    assert analyzed["image_url"].startswith("/uploads/")

    history = client.get("/api/waste/history")
    assert history.status_code == 200
    items = history.json()["items"]
    assert len(items) == 1
    assert items[0]["analysis_id"] == analyzed["analysis_id"]
    assert items[0]["confidence"] == analyzed["confidence"]
