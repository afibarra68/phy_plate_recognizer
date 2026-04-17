"""Adaptador EasyOCR: conversión BGR→RGB y lectura perezosa del Reader."""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt


class EasyOcrEngine:
    """Adaptador OCR con EasyOCR (inicialización perezosa del Reader)."""

    name = "easyocr"

    def __init__(self, languages: list[str] | None = None, gpu: bool = False) -> None:
        self._languages = languages or ["en"]
        self._gpu = gpu
        self._reader: Any = None

    def _ensure_reader(self) -> None:
        if self._reader is not None:
            return
        import easyocr

        self._reader = easyocr.Reader(self._languages, gpu=self._gpu, verbose=False)

    def read_text(self, region_bgr: npt.NDArray[np.uint8]) -> str:
        """Concatena líneas devueltas por EasyOCR sin detalle de cajas."""
        if region_bgr.size == 0:
            return ""
        self._ensure_reader()
        # EasyOCR espera RGB
        import cv2

        rgb = cv2.cvtColor(region_bgr, cv2.COLOR_BGR2RGB)
        results = self._reader.readtext(rgb, detail=0, paragraph=False)
        if not results:
            return ""
        return " ".join(str(x) for x in results if x)
