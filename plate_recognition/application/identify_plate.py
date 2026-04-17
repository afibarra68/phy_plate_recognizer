"""Caso de uso IdentifyPlate: localizar regiones, ejecutar OCR y validar placa colombiana."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from plate_recognition.application.error_messages import pipeline_error_message
from plate_recognition.application.ports import OcrEnginePort, PlateRegionLocatorPort
from plate_recognition.application.text_candidates import extract_plate_candidates, sliding_window_candidates
from plate_recognition.domain.entities.plate import Plate
from plate_recognition.domain.value_objects.plate_number import PlateNumber


@dataclass(frozen=True, slots=True)
class IdentifyPlateResult:
    """Salida de `IdentifyPlate.execute`: éxito, entidad `Plate` o mensaje de error para el cliente."""

    ok: bool
    plate: Plate | None
    message: str | None = None


class IdentifyPlate:
    """Caso de uso: localizar región(es), OCR y validar formato de placa colombiana."""

    def __init__(
        self,
        locator: PlateRegionLocatorPort,
        ocr_engines: list[OcrEnginePort],
    ) -> None:
        self._locator = locator
        self._ocr_engines = ocr_engines

    def execute(self, image_bgr: Any) -> IdentifyPlateResult:
        """Recorre regiones y motores OCR hasta obtener un `PlateNumber` válido o agota candidatos."""
        if image_bgr is None:
            return IdentifyPlateResult(ok=False, plate=None, message="Imagen vacía")
        try:
            if image_bgr.size == 0:
                return IdentifyPlateResult(ok=False, plate=None, message="Imagen vacía")
        except AttributeError:
            return IdentifyPlateResult(ok=False, plate=None, message="Imagen vacía")

        try:
            regions = self._locator.locate_regions(image_bgr)
        except Exception as e:
            return IdentifyPlateResult(
                ok=False,
                plate=None,
                message=f"No se pudo analizar la imagen: {pipeline_error_message(e)}",
            )

        if not regions:
            regions = [image_bgr]

        ocr_hints: list[str] = []
        for region in regions:
            for engine in self._ocr_engines:
                try:
                    raw = engine.read_text(region)
                except Exception as e:
                    hint = pipeline_error_message(e)
                    ocr_hints.append(f"{engine.name}: {hint}")
                    continue
                plate = self._plate_from_ocr(raw, engine.name)
                if plate:
                    return IdentifyPlateResult(ok=True, plate=plate, message=None)

        base = "No se encontró una placa con formato colombiano válido (ABC123 o ABC12D)."
        if ocr_hints:
            seen: set[str] = set()
            uniq = []
            for h in ocr_hints:
                if h not in seen:
                    seen.add(h)
                    uniq.append(h)
            return IdentifyPlateResult(ok=False, plate=None, message=f"{base} {' | '.join(uniq)}")
        return IdentifyPlateResult(ok=False, plate=None, message=base)

    def _plate_from_ocr(self, raw: str, engine_name: str) -> Plate | None:
        """Parsea texto OCR con regex y ventana deslizante de longitud fija."""
        for candidate in extract_plate_candidates(raw):
            parsed = PlateNumber.try_parse(candidate)
            if parsed:
                return Plate(number=parsed, raw_ocr_text=raw.strip() or None, engine=engine_name)

        clean = "".join(c for c in raw.upper() if c.isalnum())
        for window in sliding_window_candidates(clean, 6):
            parsed = PlateNumber.try_parse(window)
            if parsed:
                return Plate(number=parsed, raw_ocr_text=raw.strip() or None, engine=engine_name)
        return None
