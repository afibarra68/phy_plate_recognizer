#!/usr/bin/env bash
# Arranca uvicorn desde la raiz del proyecto (usa .venv si existe).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PY="$ROOT/.venv/bin/python"
elif [[ -n "${PYTHON:-}" ]]; then
  PY="$PYTHON"
elif command -v python3 >/dev/null 2>&1; then
  PY="python3"
else
  PY="python"
fi

echo "Servidor: http://${HOST}:${PORT}  UI: http://${HOST}:${PORT}/ui"
exec "$PY" -m uvicorn plate_recognition.interface.api.main:app --host "$HOST" --port "$PORT" --reload
