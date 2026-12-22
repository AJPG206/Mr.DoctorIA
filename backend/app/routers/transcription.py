"""
Transcription Router
Turns a voice recording into text. The patient reviews the text before it is used.
"""

import logging

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from backend.app.services.transcription_service import (
    MAX_AUDIO_BYTES,
    InvalidAudio,
    TranscriptionUnavailable,
    transcription_service,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/transcriptions", tags=["voice"])


@router.post("")
async def create_transcription(audio: UploadFile = File(...)):
    """Return {"text": ...}. The text is empty when no speech is heard."""
    content = await audio.read(MAX_AUDIO_BYTES + 1)
    if len(content) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="La grabación es demasiado grande")

    try:
        text = await run_in_threadpool(transcription_service.transcribe, content)
    except InvalidAudio as error:
        logger.warning("Rejected audio: %s", error)
        raise HTTPException(status_code=422, detail="No se pudo leer la grabación") from error
    except TranscriptionUnavailable as error:
        logger.error("Transcription unavailable: %s", error, exc_info=True)
        raise HTTPException(
            status_code=503, detail="El dictado por voz no está disponible ahora"
        ) from error

    return {"text": text}
