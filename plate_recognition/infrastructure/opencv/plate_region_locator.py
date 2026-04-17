"""Detector heurístico de rectángulos tipo placa (contornos + Canny) sobre imagen BGR."""

from __future__ import annotations

import cv2
import numpy as np
import numpy.typing as npt


class OpenCvPlateRegionLocator:
    """Localiza rectángulos con proporción típica de placa vía contornos + Canny."""

    def __init__(
        self,
        max_side: int = 1200,
        min_area_ratio: float = 0.002,
        aspect_min: float = 2.0,
        aspect_max: float = 5.5,
        top_n_contours: int = 20,
    ) -> None:
        """max_side reduce la imagen para Canny; min_area_ratio y aspect_* filtran contornos; top_n limita candidatos."""
        self._max_side = max_side
        self._min_area_ratio = min_area_ratio
        self._aspect_min = aspect_min
        self._aspect_max = aspect_max
        self._top_n = top_n_contours

    def locate_regions(self, image_bgr: npt.NDArray[np.uint8]) -> list[npt.NDArray[np.uint8]]:
        """Devuelve recortes BGR en coordenadas originales; lista vacía si la entrada no es BGR 3 canales."""
        if image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
            return []

        orig = image_bgr
        h0, w0 = orig.shape[:2]
        small, sx, sy = self._resize_for_detection(orig)

        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        blur = cv2.bilateralFilter(gray, 11, 17, 17)
        edges = cv2.Canny(blur, 30, 200)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[: self._top_n]

        sh, sw = small.shape[:2]
        min_area = sw * sh * self._min_area_ratio
        regions: list[npt.NDArray[np.uint8]] = []

        for cnt in contours:
            x, y, cw, ch = cv2.boundingRect(cnt)
            if ch <= 0:
                continue
            ar = cw / float(ch)
            if cw * ch < min_area:
                continue
            if not (self._aspect_min <= ar <= self._aspect_max):
                continue

            pad = max(2, int(0.02 * max(cw, ch)))
            x0 = max(0, int(x * sx) - pad)
            y0 = max(0, int(y * sy) - pad)
            x1 = min(w0, int((x + cw) * sx) + pad)
            y1 = min(h0, int((y + ch) * sy) + pad)
            if x1 <= x0 or y1 <= y0:
                continue
            crop = orig[y0:y1, x0:x1]
            if crop.size > 0:
                regions.append(crop)

        return regions

    def _resize_for_detection(
        self, image_bgr: npt.NDArray[np.uint8]
    ) -> tuple[npt.NDArray[np.uint8], float, float]:
        """(imagen escalada, factor sx, factor sy) para mapear cajas de vuelta al tamaño original."""
        h0, w0 = image_bgr.shape[:2]
        if max(h0, w0) <= self._max_side:
            return image_bgr, 1.0, 1.0
        scale = self._max_side / max(h0, w0)
        small = cv2.resize(image_bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        sh, sw = small.shape[:2]
        sx = w0 / sw
        sy = h0 / sh
        return small, sx, sy
