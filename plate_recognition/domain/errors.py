"""Excepciones del dominio (reglas de negocio), independientes de HTTP o OCR."""


class DomainError(Exception):
    """Error de reglas de negocio en el dominio."""


class InvalidPlateNumberError(DomainError):
    """El texto no cumple el formato de placa colombiana (ABC123 o ABC12D)."""
