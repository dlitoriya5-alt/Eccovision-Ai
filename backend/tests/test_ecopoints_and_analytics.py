"""Tests for EcoPoints rewards, Analytics summary, and Waste-EcoPoints integration."""

from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from app.config import Settings, get_settings
from app.database import Base, get_db
from app.main import app
from app.models.eco_activity import EcoActivity
from app.models.user import User
from app.models.waste_analysis import WasteAnalysis
from app.services import classification_service, ecopoints_service
from app.services.classification_service import ClassificationResult
from app.services.disposal_service import get_disposal_guide


def _make_image_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (128, 128), color=(90, 160, 110)).save(buf, format="JPEG")
    return buf.getvalue()


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide an isolated SQLite DB and upload directory per test."""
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
    monkeypatch.setattr("app.services.analytics_service.get_settings", lambda: custom_settings)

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


def test_ecopoints_rules_persistence_and_summary(isolated_env):
    """Recording valid activities awards backend-defined points and updates summary."""
    client: TestClient = isolated_env["client"]
    session_factory = isolated_env["session_factory"]

    r1 = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "waste_analysis",
            "description": "Classified a PET plastic bottle",
            "reference_id": "manual-analysis-1",
        },
    )
    assert r1.status_code == 201
    assert r1.json()["points"] == 5

    r2 = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "disposal_action",
            "description": "Rinsed and placed bottle into blue recycling bin",
            "reference_id": "disposal-1",
        },
    )
    assert r2.status_code == 201
    assert r2.json()["points"] == 10

    r3 = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "campus_waste_report",
            "description": "Reported overflowing bin near engineering block",
            "reference_id": "report-1",
        },
    )
    assert r3.status_code == 201
    assert r3.json()["points"] == 15

    summary_resp = client.get("/api/ecopoints/summary")
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["total_points"] == 30
    assert summary["total_activities"] == 3
    assert len(summary["recent_activities"]) == 3
    assert summary["recent_activities"][0]["activity_type"] == "campus_waste_report"

    breakdown = {item["activity_type"]: item for item in summary["activity_breakdown"]}
    assert breakdown["waste_analysis"] == {"activity_type": "waste_analysis", "count": 1, "total_points": 5}
    assert breakdown["disposal_action"] == {"activity_type": "disposal_action", "count": 1, "total_points": 10}
    assert breakdown["campus_waste_report"] == {"activity_type": "campus_waste_report", "count": 1, "total_points": 15}

    with session_factory() as db:
        user = db.scalar(select(User).where(User.id == summary["user_id"]))
        assert user is not None
        assert user.eco_points == 30
        assert len(db.scalars(select(EcoActivity)).all()) == 3


def test_ecopoints_rejects_invalid_activity_type_and_arbitrary_points(isolated_env):
    """Unknown activity types return 400 and client-supplied points are rejected with 422."""
    client: TestClient = isolated_env["client"]

    invalid_type = client.post(
        "/api/ecopoints/activities",
        json={"activity_type": "magic_bonus", "description": "Trying invalid type"},
    )
    assert invalid_type.status_code == 400
    assert invalid_type.json()["error"] == "invalid_activity_type"

    arbitrary_points = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "disposal_action",
            "description": "Trying to set arbitrary points",
            "points": 9999,
        },
    )
    assert arbitrary_points.status_code == 422
    assert arbitrary_points.json()["error"] == "validation_error"


def test_ecopoints_duplicate_activity_protection(isolated_env):
    """Duplicate reference_id or rapid identical submissions return HTTP 409."""
    client: TestClient = isolated_env["client"]

    first = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "campus_waste_report",
            "description": "Reported litter near library",
            "reference_id": "report-abc",
        },
    )
    assert first.status_code == 201

    dup_ref = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "campus_waste_report",
            "description": "Different description same reference",
            "reference_id": "report-abc",
        },
    )
    assert dup_ref.status_code == 409
    assert dup_ref.json()["error"] == "duplicate_activity"

    dup_cooldown = client.post(
        "/api/ecopoints/activities",
        json={
            "activity_type": "campus_waste_report",
            "description": "Reported litter near library",
        },
    )
    assert dup_cooldown.status_code == 409
    assert dup_cooldown.json()["error"] == "duplicate_activity"

    summary = client.get("/api/ecopoints/summary").json()
    assert summary["total_points"] == 15
    assert summary["total_activities"] == 1


def test_ecopoints_transaction_rollback_on_db_failure(isolated_env):
    """Database commit failure rolls back both EcoActivity creation and User.eco_points."""
    client: TestClient = isolated_env["client"]
    session_factory = isolated_env["session_factory"]

    init_summary = client.get("/api/ecopoints/summary").json()
    assert init_summary["total_points"] == 0

    with patch("sqlalchemy.orm.Session.commit", side_effect=SQLAlchemyError("Simulated DB commit failure")):
        resp = client.post(
            "/api/ecopoints/activities",
            json={
                "activity_type": "disposal_action",
                "description": "Sorted aluminum can",
            },
        )
    assert resp.status_code == 500
    assert resp.json()["error"] == "database_error"

    with session_factory() as db:
        user = db.scalar(select(User).where(User.id == init_summary["user_id"]))
        assert user is not None
        assert user.eco_points == 0
        assert db.scalars(select(EcoActivity)).all() == []


def test_analytics_empty_database(isolated_env):
    """GET /api/analytics/summary handles an empty database cleanly with zero division errors."""
    client: TestClient = isolated_env["client"]

    resp = client.get("/api/analytics/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_analyses"] == 0
    assert body["recyclable_count"] == 0
    assert body["non_recyclable_count"] == 0
    assert body["uncertain_count"] == 0
    assert body["recyclable_percentage"] == 0.0
    assert body["category_distribution"] == []
    assert body["recent_analyses"] == []
    assert body["daily_analysis_trend"] == []
    assert "AI model predictions" in body["prediction_note"]


def test_analytics_real_counts_uncertain_exclusion_and_daily_trend(isolated_env):
    """Analytics excludes uncertain records from recyclable_percentage and groups daily trends."""
    client: TestClient = isolated_env["client"]
    session_factory = isolated_env["session_factory"]

    day1 = datetime(2026, 11, 24, 10, 0, tzinfo=timezone.utc)
    day2 = datetime(2026, 11, 25, 14, 0, tzinfo=timezone.utc)

    with session_factory() as db:
        db.add_all(
            [
                WasteAnalysis(
                    image_path="uploads/a1.jpg",
                    predicted_category="Plastic",
                    confidence=0.92,
                    is_recyclable=True,
                    disposal_instructions="Rinse plastic.",
                    created_at=day1,
                ),
                WasteAnalysis(
                    image_path="uploads/a2.jpg",
                    predicted_category="Metal",
                    confidence=0.88,
                    is_recyclable=True,
                    disposal_instructions="Rinse can.",
                    created_at=day1,
                ),
                WasteAnalysis(
                    image_path="uploads/a3.jpg",
                    predicted_category="General Trash",
                    confidence=0.81,
                    is_recyclable=False,
                    disposal_instructions="General bin.",
                    created_at=day2,
                ),
                WasteAnalysis(
                    image_path="uploads/a4.jpg",
                    predicted_category="Uncertain (closest match: Paper)",
                    confidence=0.31,
                    is_recyclable=False,
                    disposal_instructions="Verify manually.",
                    created_at=day2,
                ),
            ]
        )
        db.commit()

    resp = client.get("/api/analytics/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_analyses"] == 4
    assert body["recyclable_count"] == 2
    assert body["non_recyclable_count"] == 1
    assert body["uncertain_count"] == 1
    assert body["recyclable_percentage"] == pytest.approx(66.67)

    dist = {item["category"]: item for item in body["category_distribution"]}
    assert dist["Plastic"]["count"] == 1
    assert dist["Plastic"]["percentage"] == 25.0
    assert dist["Uncertain (closest match: Paper)"]["count"] == 1

    assert len(body["daily_analysis_trend"]) == 2
    assert body["daily_analysis_trend"][0] == {
        "date": "2026-11-24",
        "count": 2,
        "recyclable_count": 2,
        "non_recyclable_count": 0,
        "uncertain_count": 0,
    }
    assert body["daily_analysis_trend"][1] == {
        "date": "2026-11-25",
        "count": 2,
        "recyclable_count": 0,
        "non_recyclable_count": 1,
        "uncertain_count": 1,
    }
    assert len(body["recent_analyses"]) == 4
    assert body["recent_analyses"][0]["image_url"].startswith("/uploads/")


def test_waste_analysis_awards_ecopoints_and_prevents_duplicate_retry(isolated_env):
    """Successful POST /api/waste/analyze awards 5 EcoPoints and prevents duplicate award on retry."""
    client: TestClient = isolated_env["client"]
    session_factory = isolated_env["session_factory"]

    guide = get_disposal_guide("paper")
    mocked_result = ClassificationResult(
        raw_label="paper",
        predicted_category=guide.category_name,
        confidence=0.90,
        is_confident=True,
        confidence_message="Identified as Paper with 90.0% confidence.",
        is_recyclable=guide.is_recyclable,
        disposal_instructions=guide.disposal_instructions,
        disposal_guide=guide,
    )

    with patch.object(classification_service, "classify_image", return_value=mocked_result):
        resp = client.post(
            "/api/waste/analyze",
            files={"file": ("paper.jpg", _make_image_bytes(), "image/jpeg")},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["points_awarded"] == 5
    assert body["total_eco_points"] == 5

    summary = client.get("/api/ecopoints/summary").json()
    assert summary["total_points"] == 5
    assert summary["total_activities"] == 1
    assert summary["recent_activities"][0]["activity_type"] == "waste_analysis"

    with session_factory() as db:
        user = db.scalar(select(User).where(User.id == summary["user_id"]))
        awarded, activity = ecopoints_service.award_points_for_waste_analysis(
            db,
            user=user,
            analysis_id=body["analysis_id"],
            predicted_category=body["predicted_category"],
        )
        assert awarded == 0
        assert activity is None
        assert user.eco_points == 5


def test_failed_classification_awards_no_points(isolated_env):
    """Corrupted image or inference failure must never award EcoPoints."""
    client: TestClient = isolated_env["client"]

    bad_upload = client.post(
        "/api/waste/analyze",
        files={"file": ("corrupt.jpg", b"invalid-bytes", "image/jpeg")},
    )
    assert bad_upload.status_code == 400

    with patch.object(
        classification_service,
        "_load_processor",
        side_effect=OSError("Model download failed"),
    ):
        classification_service.reset_model_cache()
        model_fail = client.post(
            "/api/waste/analyze",
            files={"file": ("item.jpg", _make_image_bytes(), "image/jpeg")},
        )
    assert model_fail.status_code == 503

    summary = client.get("/api/ecopoints/summary").json()
    assert summary["total_points"] == 0
    assert summary["total_activities"] == 0
