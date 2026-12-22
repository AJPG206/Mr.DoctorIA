"""
Voice Input Router
Handles voice diagnosis endpoints
"""

import base64
import logging
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from backend.app.integrations.voice_service import get_voice_service, VoiceService
from backend.app.services.channel_diagnosis import diagnose, find_age, find_severity
from backend.config import ENVIRONMENT

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/diagnosis", tags=["voice"])


@router.post("/voice")
async def voice_diagnosis(
    audio: UploadFile = File(...),
    voice_service: VoiceService = Depends(get_voice_service)
):
    """
    Process voice input:
    1. Transcribe audio to text
    2. Get the diagnosis from the shared service
    3. Return the result with an audio response
    """
    simulated = not voice_service.google_available
    if simulated and ENVIRONMENT == "production":
        # The simulated transcription is a fixed sentence, not what the patient said
        raise HTTPException(status_code=503, detail="Voice transcription is not configured")

    try:
        transcription = await voice_service.transcribe_audio(audio)
        if not transcription:
            raise HTTPException(
                status_code=422,
                detail="No se pudo entender el audio. Intenta grabarlo de nuevo."
            )

        # Only what the patient actually said: unknown values stay as None
        age = find_age(transcription)
        severity = find_severity(transcription)
        result = diagnose([transcription], age, severity)

        response_text = result.message
        if simulated:
            response_text = (
                "Transcripción simulada: este resultado no corresponde a tu audio. "
                + response_text
            )
        audio_response = await voice_service.text_to_speech(response_text)

        return {
            "transcription": transcription,
            "transcription_simulated": simulated,
            "diagnosis": result.label,
            "confidence": result.confidence,
            "is_emergency": result.is_emergency,
            "needs_more_information": result.needs_more_information,
            "audio_response_base64": base64.b64encode(audio_response).decode("ascii"),
            "response_text": response_text,
            "age": age,
            "severity": severity
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice diagnosis error: {e}")
        raise HTTPException(status_code=500, detail="Voice diagnosis failed")


@router.post("/text-to-speech")
async def convert_text_to_speech(
    text: str,
    language: str = "es-CO",
    voice_service: VoiceService = Depends(get_voice_service)
):
    """
    Convert text to speech in Colombian Spanish
    """
    try:
        audio = await voice_service.text_to_speech(text, language)
        return {
            "audio_base64": base64.b64encode(audio).decode("ascii"),
            "text": text,
            "language": language
        }
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
