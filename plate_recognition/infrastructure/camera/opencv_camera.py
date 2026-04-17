"""Adaptador de cámara: una captura BGR por llamada, compatible con `CameraCapturePort`."""

from __future__ import annotations

import os
import sys

import cv2
import numpy as np
import numpy.typing as npt


class OpenCvCameraCapture:
    """Adaptador: captura un fotograma desde una cámara con índice OpenCV."""

    def __init__(self, device_index: int = 0) -> None:
        self._device_index = device_index

    def capture_frame(self) -> npt.NDArray[np.uint8]:
        """Abre el dispositivo, lee un frame y lo cierra. Opcional: espejo con CAMERA_FLIP_HORIZONTAL."""
        if sys.platform == "win32":
            cap = cv2.VideoCapture(self._device_index, cv2.CAP_DSHOW)
        else:
            cap = cv2.VideoCapture(self._device_index)
        if not cap.isOpened():
            cap = cv2.VideoCapture(self._device_index)
        if not cap.isOpened():
            raise RuntimeError(f"No se pudo abrir la cámara índice {self._device_index}")
        try:
            ok, frame = cap.read()
        finally:
            cap.release()
        if not ok or frame is None:
            raise RuntimeError("No se pudo leer un fotograma de la cámara")
        if os.environ.get("CAMERA_FLIP_HORIZONTAL", "").strip().lower() in ("1", "true", "yes", "on"):
            frame = cv2.flip(frame, 1)
        return frame
