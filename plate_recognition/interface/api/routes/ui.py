"""Sirve la página HTML de prueba desde `interface/web/index.html`."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["ui"])

_UI_PATH = Path(__file__).resolve().parent.parent.parent / "web" / "index.html"


@router.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def plate_ui() -> HTMLResponse:
    """GET /ui — formulario cliente para subir imagen o usar cámara contra la API."""
    html = _UI_PATH.read_text(encoding="utf-8")
    return HTMLResponse(content=html)
