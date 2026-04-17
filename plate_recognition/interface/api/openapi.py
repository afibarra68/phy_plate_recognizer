"""Metadatos OpenAPI 3 (Swagger UI /docs, ReDoc /redoc)."""

from __future__ import annotations

OPENAPI_TAGS: list[dict[str, str]] = [
    {
        "name": "plates",
        "description": (
            "Reconocimiento de placas colombianas (formato **ABC123** clásico o **ABC12D** Mercosur). "
            "Pipeline: localización de región → OCR (Tesseract/EasyOCR) → validación de dominio."
        ),
    },
    {
        "name": "system",
        "description": "Descubrimiento del servicio, salud y documentación interactiva.",
    },
]
