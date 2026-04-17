"""Contratos (puertos) entre el caso de uso y la infraestructura: cámara, región y OCR."""

from __future__ import annotations

from typing import Any, Protocol


class CameraCapturePort(Protocol):
    """Puerto: obtiene una imagen desde la cámara (BGR, OpenCV)."""

    def capture_frame(self) -> Any:
        ...


class PlateRegionLocatorPort(Protocol):
    """Puerto: localiza posibles regiones de placa en la imagen."""

    def locate_regions(self, image_bgr: Any) -> list[Any]:
        ...


class OcrEnginePort(Protocol):
    """Puerto: extrae texto de una imagen en recorte BGR."""

    name: str

    def read_text(self, region_bgr: Any) -> str:
        ...
