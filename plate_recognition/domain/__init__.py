"""Reexporta tipos de dominio usados desde tests u otros paquetes."""

from plate_recognition.domain.entities.plate import Plate

from plate_recognition.domain.errors import InvalidPlateNumberError
from plate_recognition.domain.value_objects.plate_number import PlateNumber

__all__ = ["Plate", "PlateNumber", "InvalidPlateNumberError"]
