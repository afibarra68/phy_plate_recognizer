"""Mapeo de excepciones técnicas a mensajes cortos para respuestas HTTP y logs al usuario."""

from __future__ import annotations


def pipeline_error_message(exc: BaseException) -> str:
    """Mensaje breve y accionable para el cliente (sin trazas)."""
    msg = str(exc).strip() or type(exc).__name__
    low = msg.lower()
    if "tesseract" in low or type(exc).__name__ == "TesseractNotFoundError":
        return (
            "Tesseract OCR no está instalado o no se encontró el ejecutable. "
            "Windows: winget install --id UB-Mannheim.TesseractOCR -e "
            "o https://github.com/UB-Mannheim/tesseract/wiki (PATH o TESSERACT_CMD). "
            "Linux/macOS: además de pytesseract puede usar pip install tesseract-bin "
            "para traer el binario al entorno virtual."
        )
    if "_umath_linalg" in msg or "dll" in low and "numpy" in low:
        return (
            "Error al cargar NumPy/OpenCV (DLL bloqueada o entorno dañado). "
            "Pruebe otra versión de Python o revise el antivirus / políticas del equipo."
        )
    return msg[:500]
