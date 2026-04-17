"""Pruebas del objeto de valor `PlateNumber` (formatos clásico y Mercosur)."""

import pytest

from plate_recognition.domain.errors import InvalidPlateNumberError
from plate_recognition.domain.value_objects.plate_number import PlateNumber


def test_legacy_format() -> None:
    assert PlateNumber.parse("abc 123").value == "ABC123"


def test_mercosur_format() -> None:
    assert PlateNumber.parse("ab c12 d").value == "ABC12D"


def test_invalid() -> None:
    with pytest.raises(InvalidPlateNumberError):
        PlateNumber.parse("AB1234")
