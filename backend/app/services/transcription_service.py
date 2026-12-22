"""
Speech-to-text with Whisper, running on this server.
Patient audio is kept in memory only: it is never stored, logged or sent to third parties.
"""

import io
import logging
import os
import threading

logger = logging.getLogger(__name__)

SAMPLE_RATE = 16000
MAX_AUDIO_BYTES = 2 * 1024 * 1024
MAX_AUDIO_SECONDS = 40  # The web client stops recording at 30 seconds
QUEUE_TIMEOUT_SECONDS = 30


class TranscriptionUnavailable(Exception):
    """Whisper is not installed, could not load its model, or is too busy"""


class InvalidAudio(Exception):
    """The audio cannot be decoded or is too long"""


class TranscriptionService:
    """Transcribe Spanish audio. The model is loaded on first use."""

    def __init__(self):
        self._model = None
        # One transcription at a time: each one already uses every CPU core
        self._lock = threading.Lock()

    def _get_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(
                os.getenv("WHISPER_MODEL", "small"),
                device=os.getenv("WHISPER_DEVICE", "cpu"),
                compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "int8"),
            )
        return self._model

    @staticmethod
    def _decode(audio: bytes):
        try:
            from av.error import FFmpegError
            from faster_whisper.audio import decode_audio
        except ImportError as error:
            raise TranscriptionUnavailable("faster-whisper is not installed") from error

        try:
            samples = decode_audio(io.BytesIO(audio), sampling_rate=SAMPLE_RATE)
        except (FFmpegError, IndexError, ValueError) as error:
            raise InvalidAudio("audio could not be decoded") from error

        if len(samples) > MAX_AUDIO_SECONDS * SAMPLE_RATE:
            raise InvalidAudio("audio is too long")
        return samples

    def transcribe(self, audio: bytes) -> str:
        """Return the spoken text, or an empty string if no speech is heard"""
        samples = self._decode(audio)

        if not self._lock.acquire(timeout=QUEUE_TIMEOUT_SECONDS):
            raise TranscriptionUnavailable("transcription queue is full")
        try:
            try:
                model = self._get_model()
            except Exception as error:
                raise TranscriptionUnavailable("Whisper model could not be loaded") from error

            # Whisper can make up text on silence, so silence is removed first
            segments, _ = model.transcribe(
                samples,
                language="es",
                vad_filter=True,
                condition_on_previous_text=False,
            )
            return " ".join(segment.text.strip() for segment in segments).strip()
        finally:
            self._lock.release()


transcription_service = TranscriptionService()
