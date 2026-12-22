"""
Voice Input Service
Handles audio transcription using Google Cloud Speech-to-Text
"""

import os
import logging
import base64
from fastapi import UploadFile, HTTPException

logger = logging.getLogger(__name__)

# Try to import Google Cloud Speech
try:
    from google.cloud import speech_v1, texttospeech_v1
    GOOGLE_CLOUD_AVAILABLE = True
except ImportError:
    GOOGLE_CLOUD_AVAILABLE = False
    logger.warning("Google Cloud libraries not available - mock mode enabled")


class VoiceService:
    def __init__(self):
        self.google_available = GOOGLE_CLOUD_AVAILABLE
        
        if self.google_available:
            try:
                self.speech_client = speech_v1.SpeechClient()
                self.tts_client = texttospeech_v1.TextToSpeechClient()
            except Exception as e:
                logger.warning(f"Google Cloud not configured: {e}")
                self.google_available = False
    
    async def transcribe_audio(self, audio_file: UploadFile) -> str:
        """
        Transcribe audio to text using Google Cloud Speech-to-Text
        Optimized for Colombian Spanish
        Falls back to mock if Google Cloud unavailable
        Returns an empty string when no speech is recognized
        """
        try:
            content = await audio_file.read()
            
            if not self.google_available:
                # Mock transcription for development
                logger.info("[MOCK] Audio transcription - returning mock result")
                return "Me duele la cabeza desde hace dos días"
            
            config = speech_v1.RecognitionConfig(
                encoding=speech_v1.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code="es-CO",  # Colombian Spanish
                enable_automatic_punctuation=True,
                model="latest_long",
            )
            
            audio = speech_v1.RecognitionAudio(content=content)
            response = self.speech_client.recognize(config=config, audio=audio)
            
            if response.results:
                # Each result is a consecutive portion of the audio
                transcript = " ".join(
                    result.alternatives[0].transcript.strip()
                    for result in response.results
                    if result.alternatives
                )
                logger.info(f"Transcribed {len(transcript)} characters")
                return transcript
            
            return ""
        
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise HTTPException(status_code=500, detail=f"Transcription error: {str(e)}")
    
    async def text_to_speech(self, text: str, language: str = "es-CO") -> bytes:
        """
        Convert text to speech in Colombian Spanish
        Falls back to mock if Google Cloud unavailable
        """
        try:
            if not self.google_available:
                # Return mock audio (silence)
                logger.info("[MOCK] Text-to-speech - returning mock audio")
                return b'\xff\xfb\x10\x00' * 100  # MP3 header repeated
            
            synthesis_input = texttospeech_v1.SynthesisInput(text=text)
            
            voice = texttospeech_v1.VoiceSelectionParams(
                language_code=language,
                name="es-CO-Neural2-A",
                ssml_gender=texttospeech_v1.SsmlVoiceGender.FEMALE,
            )
            
            audio_config = texttospeech_v1.AudioConfig(
                audio_encoding=texttospeech_v1.AudioEncoding.MP3,
                speaking_rate=0.9,  # Slightly slower for clarity
            )
            
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )
            
            logger.info(f"Generated TTS for: {text[:50]}...")
            return response.audio_content
        
        except Exception as e:
            logger.error(f"TTS error: {e}")
            raise HTTPException(status_code=500, detail=f"TTS error: {str(e)}")


# Global instance
voice_service = VoiceService()


async def get_voice_service() -> VoiceService:
    """Dependency injection for VoiceService"""
    return voice_service
