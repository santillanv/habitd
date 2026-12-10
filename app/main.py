from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import __version__

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="habitd", version=__version__)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness probe for systemd, Uptime Kuma and CI."""
    return {"status": "ok", "version": __version__}


@app.get("/", response_class=HTMLResponse)
def today(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "today.html", {"version": __version__})
