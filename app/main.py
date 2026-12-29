from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import StringConstraints

from app import __version__, db

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="habitd", version=__version__)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

MealText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1), Form()]


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness probe for systemd, Uptime Kuma and CI."""
    return {"status": "ok", "version": __version__}


@app.get("/", response_class=HTMLResponse)
def today(request: Request) -> HTMLResponse:
    with closing(db.connect(db.DB_PATH)) as conn:
        meals = db.meals_on(conn, datetime.now(db.TZ).date())
    return templates.TemplateResponse(
        request, "today.html", {"version": __version__, "meals": meals}
    )


@app.post("/meals")
def create_meal(
    description: MealText, eaten_at: Annotated[datetime | None, Form()] = None
) -> RedirectResponse:
    when = eaten_at.replace(tzinfo=db.TZ) if eaten_at else datetime.now(db.TZ)
    with closing(db.connect(db.DB_PATH)) as conn:
        db.add_meal(conn, description, when)
    return RedirectResponse("/", status_code=303)


@app.get("/meals/{meal_id}/edit", response_class=HTMLResponse)
def edit_meal(request: Request, meal_id: int) -> HTMLResponse:
    with closing(db.connect(db.DB_PATH)) as conn:
        meal = db.get_meal(conn, meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Esa comida no existe")
    return templates.TemplateResponse(request, "edit.html", {"meal": meal})


@app.post("/meals/{meal_id}")
def save_meal(
    meal_id: int, description: MealText, eaten_at: Annotated[datetime, Form()]
) -> RedirectResponse:
    with closing(db.connect(db.DB_PATH)) as conn:
        if db.get_meal(conn, meal_id) is None:
            raise HTTPException(status_code=404, detail="Esa comida no existe")
        db.update_meal(conn, meal_id, description, eaten_at.replace(tzinfo=db.TZ))
    return RedirectResponse("/", status_code=303)


@app.get("/meals/{meal_id}/delete", response_class=HTMLResponse)
def confirm_delete(request: Request, meal_id: int) -> HTMLResponse:
    with closing(db.connect(db.DB_PATH)) as conn:
        meal = db.get_meal(conn, meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Esa comida no existe")
    return templates.TemplateResponse(request, "delete.html", {"meal": meal})


@app.post("/meals/{meal_id}/delete")
def remove_meal(meal_id: int) -> RedirectResponse:
    with closing(db.connect(db.DB_PATH)) as conn:
        if db.get_meal(conn, meal_id) is None:
            raise HTTPException(status_code=404, detail="Esa comida no existe")
        db.delete_meal(conn, meal_id)
    return RedirectResponse("/", status_code=303)
