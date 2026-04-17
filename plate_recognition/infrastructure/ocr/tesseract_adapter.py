"""Resolución del binario Tesseract y adaptador `OcrEnginePort` (Otsu + whitelist alfanumérica)."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import numpy.typing as npt
import pytesseract
from PIL import Image
from pytesseract import TesseractNotFoundError


def _path_from_tesseract_bin_package() -> str | None:
    """Wheel `tesseract-bin` (Linux/macOS): ejecutable dentro del paquete."""
    try:
        import tesseract_bin
    except ImportError:
        return None
    raw = Path(tesseract_bin.TESSERACT_PATH)
    if raw.is_file():
        return str(raw)
    if sys.platform == "win32":
        win = raw.with_suffix(".exe")
        if win.is_file():
            return str(win)
    return None


def _ensure_tesseract_bin_tessdata() -> None:
    """Si se usa el wheel tesseract-bin, fija TESSDATA_PREFIX para que encuentre idiomas."""
    try:
        import tesseract_bin
    except ImportError:
        return
    td = Path(tesseract_bin.TESSDATA_PREFIX)
    if td.is_dir():
        os.environ.setdefault("TESSDATA_PREFIX", str(td.resolve()))


def _windows_tesseract_from_registry() -> str | None:
    """Ubicación del instalador oficial / MSI aunque el PATH del proceso no esté actualizado."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:
        return None

    for hive, subkey in (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Tesseract-OCR"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Tesseract-OCR"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Tesseract-OCR"),
    ):
        try:
            with winreg.OpenKey(hive, subkey) as k:
                for value_name in ("InstallDir", "Path", ""):
                    try:
                        base, _ = winreg.QueryValueEx(k, value_name)
                    except OSError:
                        continue
                    if not base or not isinstance(base, str):
                        continue
                    exe = Path(base.strip().strip('"')) / "tesseract.exe"
                    if exe.is_file():
                        return str(exe)
        except OSError:
            continue

    uninstall_roots = (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    )
    for hive, root in uninstall_roots:
        try:
            with winreg.OpenKey(hive, root) as uk:
                n_sub, _, _ = winreg.QueryInfoKey(uk)
                for i in range(n_sub):
                    try:
                        sk_name = winreg.EnumKey(uk, i)
                        with winreg.OpenKey(uk, sk_name) as sk:
                            try:
                                disp, _ = winreg.QueryValueEx(sk, "DisplayName")
                            except OSError:
                                continue
                            if "tesseract" not in str(disp).lower():
                                continue
                            for loc_key in ("InstallLocation", "InstallDir", "DisplayIcon"):
                                try:
                                    loc, _ = winreg.QueryValueEx(sk, loc_key)
                                except OSError:
                                    continue
                                if not loc or not isinstance(loc, str):
                                    continue
                                loc = loc.strip().strip('"').split(",")[0].strip()
                                p = Path(loc)
                                if p.suffix.lower() == ".exe" and p.name.lower() == "tesseract.exe" and p.is_file():
                                    return str(p)
                                exe = p / "tesseract.exe"
                                if exe.is_file():
                                    return str(exe)
                    except OSError:
                        continue
        except OSError:
            continue

    return None


def _windows_extra_install_paths() -> list[Path]:
    """Rutas habituales de instaladores MSI, Scoop y Chocolatey cuando `which` falla."""
    paths: list[Path] = []
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pfx86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    lad = os.environ.get("LOCALAPPDATA", "")
    appd = os.environ.get("APPDATA", "")
    paths.extend(
        [
            Path(pf) / "Tesseract-OCR" / "tesseract.exe",
            Path(pfx86) / "Tesseract-OCR" / "tesseract.exe",
            Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
            Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
        ]
    )
    if lad:
        paths.append(Path(lad) / "Programs" / "Tesseract-OCR" / "tesseract.exe")
    if appd:
        paths.append(Path(appd) / "Tesseract-OCR" / "tesseract.exe")
    scoop = Path.home() / "scoop" / "shims" / "tesseract.exe"
    paths.append(scoop)
    paths.append(Path.home() / "scoop" / "apps" / "tesseract" / "current" / "tesseract.exe")
    paths.append(Path(r"C:\ProgramData\chocolatey\bin\tesseract.exe"))
    return paths


def _resolve_tesseract_executable() -> str | None:
    """
    Orden: TESSERACT_CMD, paquete pip tesseract-bin, PATH, registro/rutas Windows.
    """
    env = os.environ.get("TESSERACT_CMD", "").strip().strip('"')
    if env and Path(env).is_file():
        return env

    bundled = _path_from_tesseract_bin_package()
    if bundled:
        return bundled

    which = shutil.which("tesseract")
    if which:
        return which

    reg = _windows_tesseract_from_registry()
    if reg:
        return reg

    for candidate in _windows_extra_install_paths():
        if candidate.is_file():
            return str(candidate)

    return None


def is_tesseract_executable_available() -> bool:
    """True si existe un `tesseract` usable (PATH, registro Windows, TESSERACT_CMD, tesseract-bin, etc.)."""
    return _resolve_tesseract_executable() is not None


class TesseractOcrEngine:
    """Adaptador OCR con Tesseract (binario externo; ver TESSERACT_CMD y PATH)."""

    name = "tesseract"

    def __init__(self, psm: int = 7) -> None:
        """psm: modo de segmentación de Tesseract (7 = una línea de texto, habitual en recortes de placa)."""
        self._psm = psm
        cmd = _resolve_tesseract_executable()
        if not cmd:
            raise RuntimeError(
                "No hay ejecutable de Tesseract. Instálelo (winget UB-Mannheim.TesseractOCR) "
                "o defina TESSERACT_CMD."
            )
        bundled = _path_from_tesseract_bin_package()
        pytesseract.pytesseract.tesseract_cmd = cmd
        if bundled and cmd == bundled:
            _ensure_tesseract_bin_tessdata()

    def read_text(self, region_bgr: npt.NDArray[np.uint8]) -> str:
        """Binariza con Otsu, escala x2 y PSM configurable (por defecto 7, línea única)."""
        if region_bgr.size == 0:
            return ""
        gray = cv2.cvtColor(region_bgr, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        pil = Image.fromarray(th)
        config = (
            f"--psm {self._psm} "
            "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        )
        try:
            return pytesseract.image_to_string(pil, config=config) or ""
        except TesseractNotFoundError as e:
            raise RuntimeError(
                "Tesseract no está instalado o no está en el PATH del sistema."
            ) from e
