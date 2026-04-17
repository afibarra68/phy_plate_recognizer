@echo off
setlocal EnableExtensions
cd /d "%~dp0"

where python >nul 2>&1
if errorlevel 1 (
  echo No se encontro "python" en PATH. Instale Python 3.10+ y marque "Add to PATH".
  exit /b 1
)

echo === Actualizando pip ===
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1

echo === Instalando dependencias (requirements.txt) ===
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

echo.
echo === Tesseract OCR (opcional) ===
echo Sin Tesseract puede usar EasyOCR (ya en requirements). Para instalar Tesseract con winget ejecute:
echo   set INSTALL_TESSERACT=1
echo   install.bat
if /i "%INSTALL_TESSERACT%"=="1" (
  where winget >nul 2>&1
  if errorlevel 1 (
    echo winget no disponible: https://github.com/UB-Mannheim/tesseract/wiki
  ) else (
    winget install --id UB-Mannheim.TesseractOCR -e --accept-package-agreements --accept-source-agreements
  )
)

echo.
echo Listo. Arranque el servidor:
echo   python -m uvicorn plate_recognition.interface.api.main:app --host 127.0.0.1 --port 8000 --reload
echo Interfaz: http://127.0.0.1:8000/ui
exit /b 0
