from datetime import date, datetime

from app.db import TZ, add_meal, connect, meals_on


def test_meal_is_listed_on_its_day(tmp_path):
    conn = connect(tmp_path / "test.db")
    add_meal(conn, "3 huevos + bistec + pan", datetime(2026, 12, 20, 22, 0, tzinfo=TZ))

    meals = meals_on(conn, date(2026, 12, 20))

    assert [m["description"] for m in meals] == ["3 huevos + bistec + pan"]
    assert meals[0]["eaten_at"] == "2026-12-20T22:00-06:00"
    assert meals_on(conn, date(2026, 12, 21)) == []


def test_midnight_belongs_to_the_new_day(tmp_path):
    conn = connect(tmp_path / "test.db")
    add_meal(conn, "yogurt", datetime(2026, 12, 21, 0, 0, tzinfo=TZ))

    assert meals_on(conn, date(2026, 12, 20)) == []
    assert len(meals_on(conn, date(2026, 12, 21))) == 1
