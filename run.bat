@echo off
setlocal EnableExtensions
cd /d "%~dp0"

if defined PORT (set "UV_PORT=%PORT%") else (set "UV_PORT=8000")
if defined HOST (set "UV_HOST=%HOST%") else (set "UV_HOST=127.0.0.1")

if exist ".venv\Scripts\python.exe" (
  set "PY=.venv\Scripts\python.exe"
) else (
  set "PY=python"
)

echo Servidor: http://%UV_HOST%:%UV_PORT%  UI: http://%UV_HOST%:%UV_PORT%/ui
"%PY%" -m uvicorn plate_recognition.interface.api.main:app --host %UV_HOST% --port %UV_PORT% --reload
exit /b %ERRORLEVEL%
