"""Entidad Placa: número validado más metadatos opcionales del OCR."""

from __future__ import annotations

from dataclasses import dataclass

from plate_recognition.domain.value_objects.plate_number import PlateNumber


@dataclass(frozen=True, slots=True)
class Plate:
    """Entidad de dominio: placa identificada con su número validado."""

    number: PlateNumber
    raw_ocr_text: str | None = None
    engine: str | None = None
