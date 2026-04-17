"""Aplicación FastAPI: monta rutas REST de placas y la UI estática en /ui."""

from fastapi import FastAPI

from plate_recognition.interface.api.openapi import OPENAPI_TAGS
from plate_recognition.interface.api.routes import plates, ui

app = FastAPI(
    title="Reconocimiento de placas (Colombia)",
    description=(
        "API REST para leer placas vehiculares colombianas (**ABC123** o **ABC12D**) desde imagen o cámara.\n\n"
        "- **Arquitectura**: capas DDD (dominio, aplicación, infraestructura) y puertos/adaptadores.\n"
        "- **Documentación interactiva**: [Swagger UI](/docs) · [ReDoc](/redoc) · esquema [OpenAPI JSON](/openapi.json).\n"
        "- **UI web de prueba**: [GET /ui](/ui)"
    ),
    version="0.1.0",
    openapi_tags=OPENAPI_TAGS,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.include_router(plates.router, prefix="/plates", tags=["plates"])
app.include_router(ui.router)


@app.get(
    "/",
    tags=["system"],
    summary="Información del servicio",
    description="Enlaces a documentación OpenAPI (Swagger), salud y flujo de reconocimiento.",
    response_description="Mapa de rutas útiles para clientes y operadores.",
)
def root() -> dict[str, str]:
    return {
        "service": app.title,
        "docs": "/docs",
        "openapi": "/openapi.json",
        "health": "/health",
        "ui": "/ui",
        "recognize": "POST /plates/recognize (multipart: file o use_camera=true)",
    }


@app.get(
    "/health",
    tags=["system"],
    summary="Comprobación de vida",
    description="Indica que el proceso HTTP responde; no valida cámara ni motores OCR.",
    response_description="Estado fijo `ok` mientras el servidor está arriba.",
)
def health() -> dict[str, str]:
    return {"status": "ok"}
