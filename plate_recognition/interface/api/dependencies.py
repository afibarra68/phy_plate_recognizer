"""Inyección de dependencias: ensambla `IdentifyPlate`, motores OCR desde env y captura de cámara."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import TYPE_CHECKING, Any

from fastapi import HTTPException

from plate_recognition.application.error_messages import pipeline_error_message

if TYPE_CHECKING:
    from plate_recognition.application.identify_plate import IdentifyPlate
    from plate_recognition.infrastructure.camera.opencv_camera import OpenCvCameraCapture


def _ocr_engines_from_env() -> list[Any]:
    """Construye la lista según PLATE_OCR_ENGINES y políticas de fallback (EasyOCR / Tesseract)."""
    from plate_recognition.infrastructure.ocr.easyocr_adapter import EasyOcrEngine
    from plate_recognition.infrastructure.ocr.tesseract_adapter import (
        TesseractOcrEngine,
        is_tesseract_executable_available,
    )

    # Coma-separado: tesseract, easyocr. Por defecto intenta Tesseract y, si no hay .exe, EasyOCR (pip).
    raw = os.environ.get("PLATE_OCR_ENGINES", "tesseract").lower()
    names = [x.strip() for x in raw.split(",") if x.strip()]
    fallback_easy = os.environ.get("PLATE_OCR_FALLBACK_EASYOCR", "1").strip().lower() not in (
        "0",
        "false",
        "no",
        "off",
    )
    engines: list[Any] = []
    for name in names:
        try:
            if name == "tesseract":
                if is_tesseract_executable_available():
                    engines.append(TesseractOcrEngine())
            elif name == "easyocr":
                engines.append(EasyOcrEngine())
        except Exception as e:
            raise HTTPException(
                status_code=503,
                detail=f"No se pudo inicializar el motor OCR «{name}»: {pipeline_error_message(e)}",
            ) from e

    if not engines and fallback_easy and "easyocr" not in names:
        try:
            engines.append(EasyOcrEngine())
        except ImportError:
            pass
        except Exception as e:
            raise HTTPException(
                status_code=503,
                detail=f"No se pudo usar EasyOCR como respaldo: {pipeline_error_message(e)}",
            ) from e

    if not engines:
        try:
            if is_tesseract_executable_available():
                engines.append(TesseractOcrEngine())
        except Exception as e:
            raise HTTPException(
                status_code=503,
                detail=f"No se pudo inicializar Tesseract: {pipeline_error_message(e)}",
            ) from e

    if not engines:
        raise HTTPException(
            status_code=503,
            detail=(
                "No hay motor OCR disponible: instale Tesseract (winget install --id UB-Mannheim.TesseractOCR -e) "
                "o «pip install easyocr» y reinicie el servidor. "
                "Opcional: PLATE_OCR_ENGINES=easyocr o PLATE_OCR_FALLBACK_EASYOCR=1 (por defecto)."
            ),
        )
    return engines


@lru_cache
def get_identify_plate() -> Any:
    """Singleton del caso de uso con `OpenCvPlateRegionLocator` y motores OCR resueltos por entorno."""
    try:
        from plate_recognition.application.identify_plate import IdentifyPlate
        from plate_recognition.infrastructure.opencv.plate_region_locator import OpenCvPlateRegionLocator

        return IdentifyPlate(
            locator=OpenCvPlateRegionLocator(),
            ocr_engines=_ocr_engines_from_env(),
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Servicio de reconocimiento no disponible: {pipeline_error_message(e)}",
        ) from e


@lru_cache
def get_camera_capture() -> Any:
    """Singleton de `OpenCvCameraCapture` usando CAMERA_INDEX (por defecto 0)."""
    try:
        from plate_recognition.infrastructure.camera.opencv_camera import OpenCvCameraCapture

        idx = int(os.environ.get("CAMERA_INDEX", "0"))
        return OpenCvCameraCapture(device_index=idx)
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Cámara no disponible: {pipeline_error_message(e)}",
        ) from e
