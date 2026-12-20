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
