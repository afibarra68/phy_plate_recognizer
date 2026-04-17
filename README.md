# Reconocimiento de placas — Arquitectura

Este servicio sigue una **arquitectura en capas alineada con DDD y puertos/adaptadores (hexagonal)**. El objetivo es que las reglas de negocio y el flujo de reconocimiento no dependan de FastAPI, OpenCV ni de un motor OCR concreto.

## Capas y responsabilidades

| Capa | Paquete | Rol |
|------|---------|-----|
| **Dominio** | `plate_recognition/domain/` | Entidades, objetos de valor y errores del negocio (p. ej. formato de placa colombiana). Sin frameworks. |
| **Aplicación** | `plate_recognition/application/` | Casos de uso (`IdentifyPlate`), **puertos** (`Protocol`) y utilidades del flujo (candidatos de texto). Orquesta el proceso sin conocer implementaciones concretas. |
| **Infraestructura** | `plate_recognition/infrastructure/` | **Adaptadores**: cámara OpenCV, localización de región con OpenCV, motores OCR (Tesseract, EasyOCR). Implementan los puertos. |
| **Interfaz** | `plate_recognition/interface/` | Entrada al sistema: API FastAPI, esquemas HTTP y UI estática. Traduce HTTP ↔ caso de uso. |

## Flujo del proceso (alineación)

1. **Entrada**: la interfaz recibe una imagen (`multipart`) o un fotograma de cámara (`use_camera`).
2. **Imagen BGR**: se decodifica o captura en infraestructura/interfaz; el caso de uso trabaja sobre una matriz compatible con OpenCV.
3. **Localización** (`PlateRegionLocatorPort`): se obtienen recortes candidatos de placa; si no hay regiones, se usa la imagen completa.
4. **OCR** (`OcrEnginePort`): cada motor configurado lee texto de cada región (orden y lista definidos por configuración).
5. **Dominio**: el texto crudo se normaliza y se valida contra el formato colombiano (`PlateNumber`); si aplica, se construye la entidad `Plate`.

Las dependencias apuntan **hacia dentro**: dominio no importa aplicación; aplicación no importa infraestructura; solo la **composición** (en `interface/api/dependencies.py`) ensambla adaptadores concretos.

## Puertos (contratos)

Definidos en `plate_recognition/application/ports.py`:

- `CameraCapturePort` — obtiene un fotograma.
- `PlateRegionLocatorPort` — devuelve regiones candidatas en la imagen.
- `OcrEnginePort` — extrae texto de un recorte BGR.

Cualquier implementación nueva (otra cámara, otro detector, otro OCR) debe cumplir estos protocolos sin modificar el caso de uso.

## Composición y configuración

- **Wiring**: `get_identify_plate()` y `get_camera_capture()` en `plate_recognition/interface/api/dependencies.py` crean `IdentifyPlate` con `OpenCvPlateRegionLocator` y la lista de motores OCR.
- **Motores OCR**: variable de entorno `PLATE_OCR_ENGINES` (p. ej. `tesseract`, `easyocr` o ambos separados por coma). Respaldo opcional con `PLATE_OCR_FALLBACK_EASYOCR`.
- **Cámara**: `CAMERA_INDEX` para el índice del dispositivo.

## Por qué esta arquitectura

- **Probar y cambiar motores** sin tocar la lógica de validación de placas.
- **Sustituir la fuente de imagen** (archivo vs cámara vs otro backend) manteniendo el mismo caso de uso.
- **Documentar el proceso** como un pipeline claro: localizar → OCR → validar dominio.

Para dependencias de Python y ejecución, ver `requirements.txt`, `run.bat` / `run.sh` e `install.bat` / `install.sh`.

## API (OpenAPI / Swagger)

Con el servidor en marcha: **[Swagger UI](http://127.0.0.1:8000/docs)** (probar `POST /plates/recognize`), **[ReDoc](http://127.0.0.1:8000/redoc)** y esquema **[openapi.json](http://127.0.0.1:8000/openapi.json)**. La descripción del servicio, etiquetas, ejemplos de respuesta y textos de parámetros `multipart` salen del código en `interface/api/main.py`, `openapi.py`, `routes/plates.py` y `schemas.py`.
