"""
Voice Input Router
Handles voice diagnosis endpoints
"""

import logging
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
from backend.app.integrations.voice_service import get_voice_service, VoiceService
from backend.app.utils.security import verify_token
from backend.app.services.ml_service import PredictionService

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
    2. Extract symptoms
    3. Make prediction
    4. Return result with audio response option
    """
    try:
        # Transcribe audio
        transcription = await voice_service.transcribe_audio(audio)
        
        # Extract age from transcription (simple heuristic)
        words = transcription.split()
        age = 30  # Default
        for word in words:
            if word.isdigit() and 1 < int(word) < 120:
                age = int(word)
                break
        
        # Extract severity (if mentioned as number)
        severity = 5  # Default
        for word in words:
            if word.isdigit() and 1 <= int(word) <= 10:
                severity = int(word)
        
        # Make prediction
        prediction_service = PredictionService()
        prediction = await prediction_service.make_prediction(
            model_name="Random Forest",
            input_data={
                "age": age,
                "symptoms": [transcription],
                "severity": severity
            }
        )
        
        # Generate spoken response
        response_text = (
            f"Según lo que dijiste, podría ser {prediction.get('diagnosis', 'indeterminado')}. "
            f"Con una confianza de {int(prediction.get('confidence', 0) * 100)} por ciento. "
            f"Te recomiendo descansar y beber agua."
        )
        
        # Generate audio response
        audio_response = await voice_service.text_to_speech(response_text)
        
        # Return response
        return {
            "transcription": transcription,
            "diagnosis": prediction.get('diagnosis'),
            "confidence": prediction.get('confidence'),
            "audio_response_base64": audio_response.hex(),  # Return as hex string
            "response_text": response_text,
            "age": age,
            "severity": severity
        }
    
    except Exception as e:
        logger.error(f"Voice diagnosis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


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
            "audio_base64": audio.hex(),
            "text": text,
            "language": language
        }
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
