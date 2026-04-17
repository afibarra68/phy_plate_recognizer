"""Modelos Pydantic de respuesta HTTP para POST /plates/recognize."""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field

_LEGACY = re.compile(r"^[A-Z]{3}\d{3}$")


class PlateRecognitionResponse(BaseModel):
    """Cuerpo JSON unificado para éxito (placa + motor) o fallo (message)."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "ok": True,
                    "plate": "ABC123",
                    "plate_format": "ABC123",
                    "raw_ocr": "ABC 123",
                    "engine": "tesseract",
                    "message": None,
                },
                {
                    "ok": True,
                    "plate": "XYZ12A",
                    "plate_format": "ABC12D",
                    "raw_ocr": "XYZ 12 A",
                    "engine": "easyocr",
                    "message": None,
                },
                {
                    "ok": False,
                    "plate": None,
                    "plate_format": None,
                    "raw_ocr": None,
                    "engine": None,
                    "message": "No se encontró una placa con formato colombiano válido (ABC123 o ABC12D).",
                },
            ]
        }
    )

    ok: bool = Field(description="True si se validó y extrajo una placa colombiana")
    plate: str | None = Field(default=None, description="Placa normalizada (sin separadores, mayúsculas)")
    plate_format: str | None = Field(
        default=None,
        description="Etiqueta de esquema: **ABC123** (clásico) o **ABC12D** (Mercosur)",
    )
    raw_ocr: str | None = Field(
        default=None,
        description="Texto crudo devuelto por el motor OCR antes de validar (si hubo candidato)",
    )
    engine: str | None = Field(
        default=None,
        description="Motor que produjo el texto aceptado: `tesseract`, `easyocr`, etc.",
    )
    message: str | None = Field(
        default=None,
        description="En error lógico (`ok=false`), motivo; en éxito suele ser null",
    )


def infer_format(plate: str) -> str:
    """Etiqueta legible según si coincide el patrón clásico de 6 caracteres o el estilo Mercosur."""
    return "ABC123" if _LEGACY.fullmatch(plate) else "ABC12D"
