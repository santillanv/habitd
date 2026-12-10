from fastapi.testclient import TestClient

from app import __version__
from app.main import app

client = TestClient(app)


def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__}


def test_today_renders():
    response = client.get("/")
    assert response.status_code == 200
    assert "Hoy" in response.text


def test_manifest_is_served():
    response = client.get("/static/manifest.webmanifest")
    assert response.status_code == 200
    assert response.json()["display"] == "standalone"
