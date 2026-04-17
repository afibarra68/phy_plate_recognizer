"""Endpoint POST /plates/recognize: multipart (archivo o cámara) → caso de uso IdentifyPlate."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from plate_recognition.application.error_messages import pipeline_error_message
from plate_recognition.interface.api.dependencies import get_camera_capture, get_identify_plate
from plate_recognition.interface.api.schemas import PlateRecognitionResponse, infer_format

router = APIRouter()


def _bytes_to_bgr(data: bytes) -> Any:
    """Decodifica bytes de imagen (JPEG/PNG/etc.) a matriz BGR OpenCV."""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=pipeline_error_message(e),
        ) from e

    try:
        arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"No se pudo leer la imagen: {pipeline_error_message(e)}",
        ) from e
    if img is None:
        raise HTTPException(status_code=400, detail="No se pudo decodificar la imagen")
    return img


@router.post(
    "/recognize",
    response_model=PlateRecognitionResponse,
    summary="Reconocer placa desde imagen o cámara",
    description=(
        "Envíe **multipart/form-data** con:\n\n"
        "- **`file`**: imagen (JPEG, PNG, etc.) **o**\n"
        "- **`use_camera`**: `true` para un fotograma del dispositivo (`CAMERA_INDEX`, por defecto 0).\n\n"
        "Debe usarse al menos una fuente. La respuesta siempre es JSON (`PlateRecognitionResponse`): "
        "en fallo lógico OCR `ok` es `false` y el cuerpo sigue siendo 200; "
        "errores de petición o dependencias no disponibles pueden devolver 400/503 con `{detail}`."
    ),
    response_description="Resultado del pipeline: placa validada o mensaje de error en `message`.",
    responses={
        200: {
            "description": "Procesamiento ejecutado; revise el campo `ok`.",
            "content": {
                "application/json": {
                    "examples": {
                        "exito_clasico": {
                            "summary": "Placa ABC123",
                            "value": {
                                "ok": True,
                                "plate": "ABC123",
                                "plate_format": "ABC123",
                                "raw_ocr": "ABC 123",
                                "engine": "tesseract",
                                "message": None,
                            },
                        },
                        "exito_mercosur": {
                            "summary": "Placa ABC12D",
                            "value": {
                                "ok": True,
                                "plate": "XYZ12A",
                                "plate_format": "ABC12D",
                                "raw_ocr": "XYZ12A",
                                "engine": "easyocr",
                                "message": None,
                            },
                        },
                        "sin_placa_valida": {
                            "summary": "OCR sin formato colombiano",
                            "value": {
                                "ok": False,
                                "plate": None,
                                "plate_format": None,
                                "raw_ocr": None,
                                "engine": None,
                                "message": "No se encontró una placa con formato colombiano válido (ABC123 o ABC12D).",
                            },
                        },
                    }
                }
            },
        },
        400: {
            "description": "Petición inválida: falta archivo y cámara, archivo vacío o imagen ilegible.",
            "content": {
                "application/json": {
                    "example": {"detail": "Debe enviar `file` (multipart) o `use_camera=true`"}
                }
            },
        },
        503: {
            "description": "Cámara u OCR no disponible, o error al decodificar imagen en el servidor.",
            "content": {
                "application/json": {
                    "examples": {
                        "camara": {"summary": "Cámara", "value": {"detail": "No se pudo abrir la cámara índice 0"}},
                        "ocr": {
                            "summary": "Sin motor OCR",
                            "value": {"detail": "No hay motor OCR disponible: instale Tesseract o easyocr..."},
                        },
                    }
                }
            },
        },
    },
)
async def recognize_plate(
    file: UploadFile | None = File(
        None,
        description="Archivo de imagen (JPEG, PNG, WebP, etc.). Obligatorio salvo que use_camera sea true.",
    ),
    use_camera: bool = Form(
        False,
        description="true = capturar un fotograma desde el dispositivo de video (índice en CAMERA_INDEX).",
    ),
    identify_plate: Any = Depends(get_identify_plate),
    camera: Any = Depends(get_camera_capture),
) -> PlateRecognitionResponse:
    """
    Reconoce placa colombiana (ABC123 o ABC12D).

    Documentación detallada y ejemplos en **Swagger UI** (`/docs`).
    """
    if use_camera:
        try:
            frame = camera.capture_frame()
        except RuntimeError as e:
            raise HTTPException(status_code=503, detail=str(e)) from e
    elif file is not None:
        data = await file.read()
        if not data:
            raise HTTPException(status_code=400, detail="Archivo vacío")
        frame = _bytes_to_bgr(data)
    else:
        raise HTTPException(
            status_code=400,
            detail="Debe enviar `file` (multipart) o `use_camera=true`",
        )

    try:
        result = identify_plate.execute(frame)
    except Exception as e:
        return PlateRecognitionResponse(
            ok=False,
            message=f"Error interno al reconocer: {pipeline_error_message(e)}",
        )

    if not result.ok or result.plate is None:
        return PlateRecognitionResponse(ok=False, message=result.message)

    value = result.plate.number.value
    return PlateRecognitionResponse(
        ok=True,
        plate=value,
        plate_format=infer_format(value),
        raw_ocr=result.plate.raw_ocr_text,
        engine=result.plate.engine,
        message=None,
    )
