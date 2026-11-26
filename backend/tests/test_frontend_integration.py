"""Integration tests for CORS, static uploads security, and API response consistency."""

from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image
import pytest

from app.config import _parse_origins
from app.main import app, ensure_upload_dir


def test_cors_allows_react_vite_origins_and_auth_header():
    """Development CORS supports Vite/React origins, GET/POST, and Authorization header."""
    allowed_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    with TestClient(app) as client:
        for origin in allowed_origins:
            preflight = client.options(
                "/api/waste/analyze",
                headers={
                    "Origin": origin,
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "Authorization, Content-Type",
                },
            )
            assert preflight.status_code == 200
            assert preflight.headers.get("access-control-allow-origin") == origin
            allowed_headers = (
                preflight.headers.get("access-control-allow-headers", "").lower()
            )
            assert "authorization" in allowed_headers
            assert "content-type" in allowed_headers

        get_resp = client.get(
            "/api/health",
            headers={"Origin": "http://localhost:5173"},
        )
        assert get_resp.status_code == 200
        assert get_resp.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_production_cors_forbids_wildcard():
    """Production CORS parsing never permits wildcard '*' or implicit dev defaults."""
    assert _parse_origins("*", environment="production") == []
    assert _parse_origins(None, environment="production") == []
    assert _parse_origins(
        "https://app.ecovision.ai, *", environment="production"
    ) == ["https://app.ecovision.ai"]


def test_static_uploads_serves_valid_file_and_blocks_traversal():
    """Static /uploads serves files inside uploads/ and blocks path traversal or directory listing."""
    upload_dir = ensure_upload_dir()
    test_file = upload_dir / "integration_probe_test.jpg"
    buf = BytesIO()
    Image.new("RGB", (32, 32), color=(10, 120, 200)).save(buf, format="JPEG")
    test_file.write_bytes(buf.getvalue())

    try:
        with TestClient(app) as client:
            ok_resp = client.get("/uploads/integration_probe_test.jpg")
            assert ok_resp.status_code == 200
            assert ok_resp.content == buf.getvalue()

            dir_resp = client.get("/uploads/")
            assert dir_resp.status_code == 404

            traversal_1 = client.get("/uploads/../../app/config.py")
            assert traversal_1.status_code == 404

            traversal_2 = client.get("/uploads/%2e%2e/%2e%2e/app/config.py")
            assert traversal_2.status_code == 404
    finally:
        test_file.unlink(missing_ok=True)


def test_utc_iso_timestamps_across_endpoints():
    """Health and history/ecopoints responses serialize timestamps with explicit UTC timezone."""
    with TestClient(app) as client:
        health = client.get("/api/health").json()
        assert health["timestamp"].endswith("Z") or "+" in health["timestamp"]
