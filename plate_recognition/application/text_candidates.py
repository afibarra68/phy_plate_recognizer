"""Extrae posibles placas colombianas desde texto ruidoso del OCR."""

from __future__ import annotations

import re

_CANDIDATE_RE = re.compile(r"(?:[A-Z]{3}\d{3}|[A-Z]{3}\d{2}[A-Z])")


def extract_plate_candidates(ocr_text: str) -> list[str]:
    """Subcadenas que encajan en patrón ABC123 / ABC12D sobre texto ya limpio (mayúsculas, alfanumérico)."""
    clean = re.sub(r"[^A-Z0-9]", "", ocr_text.upper())
    return _CANDIDATE_RE.findall(clean)


def sliding_window_candidates(clean_alnum: str, length: int = 6) -> list[str]:
    """Útil si el OCR concatena basura sin separadores claros."""
    if len(clean_alnum) < length:
        return []
    return [clean_alnum[i : i + length] for i in range(len(clean_alnum) - length + 1)]
