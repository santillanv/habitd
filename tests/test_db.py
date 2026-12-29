from datetime import date, datetime

from app.db import TZ, add_meal, connect, delete_meal, get_meal, meals_on, update_meal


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


def test_update_changes_only_one_meal(tmp_path):
    conn = connect(tmp_path / "test.db")
    add_meal(conn, "pollo", datetime(2026, 12, 28, 14, 0, tzinfo=TZ))
    add_meal(conn, "yogurt", datetime(2026, 12, 28, 20, 0, tzinfo=TZ))

    update_meal(conn, 1, "pollo + arroz", datetime(2026, 12, 28, 14, 30, tzinfo=TZ))

    edited = get_meal(conn, 1)
    other = get_meal(conn, 2)
    assert edited["description"] == "pollo + arroz"
    assert edited["eaten_at"] == "2026-12-28T14:30-06:00"
    assert other["description"] == "yogurt"
    assert other["eaten_at"] == "2026-12-28T20:00-06:00"


def test_delete_removes_only_one_meal(tmp_path):
    conn = connect(tmp_path / "test.db")
    add_meal(conn, "pollo", datetime(2026, 12, 29, 14, 0, tzinfo=TZ))
    add_meal(conn, "yogurt", datetime(2026, 12, 29, 20, 0, tzinfo=TZ))

    delete_meal(conn, 1)

    assert get_meal(conn, 1) is None
    assert get_meal(conn, 2)["description"] == "yogurt"
