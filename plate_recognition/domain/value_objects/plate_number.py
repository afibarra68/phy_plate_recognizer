"""Valor de dominio: placa colombiana normalizada (ABC123 o ABC12D)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from plate_recognition.domain.errors import InvalidPlateNumberError

# Formato clásico: 3 letras + 3 dígitos. Mercosur / actual: 3 letras + 2 dígitos + 1 letra.
_PLATE_PATTERN = re.compile(r"^(?:[A-Z]{3}\d{3}|[A-Z]{3}\d{2}[A-Z])$")


@dataclass(frozen=True, slots=True)
class PlateNumber:
    """Objeto de valor: número de placa colombiano normalizado (mayúsculas, sin separadores)."""

    value: str

    def __post_init__(self) -> None:
        if not _PLATE_PATTERN.fullmatch(self.value):
            raise InvalidPlateNumberError(
                f"Formato inválido: se espera ABC123 o ABC12D, recibido {self.value!r}"
            )

    @classmethod
    def parse(cls, raw: str) -> PlateNumber:
        """Normaliza y valida; lanza `InvalidPlateNumberError` si no cumple el patrón."""
        normalized = _normalize(raw)
        return cls(normalized)

    @staticmethod
    def try_parse(raw: str) -> PlateNumber | None:
        """Igual que `parse` pero devuelve None en lugar de lanzar."""
        try:
            return PlateNumber.parse(raw)
        except InvalidPlateNumberError:
            return None


def _normalize(raw: str) -> str:
    """Quita separadores y pasa a mayúsculas antes de validar el patrón."""
    return re.sub(r"[^A-Z0-9]", "", raw.upper())
