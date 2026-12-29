from datetime import datetime, timedelta

from fastapi.testclient import TestClient

from app.db import TZ
from app.main import app

client = TestClient(app)


def test_meal_appears_on_today():
    response = client.post("/meals", data={"description": "3 huevos + bistec + pan"})

    assert response.status_code == 200
    assert "3 huevos + bistec + pan" in response.text


def test_time_can_be_edited():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "pollo", "eaten_at": f"{today}T14:05"})

    assert "14:05" in client.get("/").text


def test_meal_from_yesterday_is_not_listed():
    yesterday = (datetime.now(TZ) - timedelta(days=1)).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "tamales", "eaten_at": f"{yesterday}T22:00"})

    assert "tamales" not in client.get("/").text


def test_empty_meal_is_rejected():
    response = client.post("/meals", data={"description": "   "})

    assert response.status_code == 422


def test_edit_form_shows_current_values():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "pollo", "eaten_at": f"{today}T14:05"})

    page = client.get("/meals/1/edit").text

    assert 'value="pollo"' in page
    assert f'value="{today}T14:05"' in page


def test_edited_meal_appears_on_today():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "pollo", "eaten_at": f"{today}T14:05"})

    response = client.post("/meals/1", data={"description": "atún", "eaten_at": f"{today}T15:30"})

    assert "atún" in response.text
    assert "15:30" in response.text
    assert "pollo" not in response.text


def test_missing_meal_returns_404():
    data = {"description": "atún", "eaten_at": "2026-12-28T15:30"}

    assert client.get("/meals/999/edit").status_code == 404
    assert client.post("/meals/999", data=data).status_code == 404
    assert client.get("/meals/999/delete").status_code == 404
    assert client.post("/meals/999/delete").status_code == 404


def test_delete_page_asks_before_deleting():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "pollo", "eaten_at": f"{today}T14:05"})

    page = client.get("/meals/1/delete").text

    assert "pollo" in page
    assert "pollo" in client.get("/").text


def test_deleted_meal_disappears_from_today():
    today = datetime.now(TZ).strftime("%Y-%m-%d")
    client.post("/meals", data={"description": "pollo", "eaten_at": f"{today}T14:05"})

    response = client.post("/meals/1/delete")

    assert response.status_code == 200
    assert "pollo" not in response.text
