import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_maintenance_blocks_requests_and_discovery(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "fixture.sqlite3"))
    monkeypatch.setenv("ADMIN_PASSWORD", "synthetic-password-long-enough")
    monkeypatch.setenv("PUBLIC_MODE", "false")
    monkeypatch.setenv("CHRISTMAS_MAINTENANCE", "true")
    monkeypatch.setenv("DISCOVERY_ENABLED", "true")
    monkeypatch.setattr("app.main.start_worker", lambda: pytest.fail("Discovery started during maintenance"))
    with TestClient(app) as client:
        assert client.get("/api/health").json()["maintenance"] is True
        for method in ("GET", "POST", "PUT", "DELETE"):
            assert client.request(method, "/api/admin/events/fixture").status_code == 503
        assert client.get("/").status_code == 503
