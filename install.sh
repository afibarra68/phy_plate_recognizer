#!/usr/bin/env bash
# Instalacion de dependencias Python para reconocimiento de placas (ocr_)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ -n "${PYTHON:-}" ]]; then
  PY="$PYTHON"
elif command -v python3 >/dev/null 2>&1; then
  PY="python3"
elif command -v python >/dev/null 2>&1; then
  PY="python"
else
  echo "No se encontro python3 ni python en PATH." >&2
  exit 1
fi

echo "=== Usando: $PY ==="
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r requirements.txt

echo ""
echo "=== Tesseract (sistema, opcional) ==="
echo "El paquete tesseract-bin se instala solo en Linux/macOS vía pip."
echo "Si prefiere el binario del sistema:"
case "$(uname -s)" in
  Linux)
    if command -v apt-get >/dev/null 2>&1; then
      echo "  Debian/Ubuntu: sudo apt-get update && sudo apt-get install -y tesseract-ocr"
    elif command -v dnf >/dev/null 2>&1; then
      echo "  Fedora: sudo dnf install -y tesseract"
    elif command -v pacman >/dev/null 2>&1; then
      echo "  Arch: sudo pacman -S tesseract"
    fi
    ;;
  Darwin)
    echo "  macOS: brew install tesseract"
    ;;
esac

echo ""
echo "Listo. Arranque:"
echo "  cd \"$ROOT\""
echo "  $PY -m uvicorn plate_recognition.interface.api.main:app --host 127.0.0.1 --port 8000 --reload"
echo "Interfaz: http://127.0.0.1:8000/ui"
