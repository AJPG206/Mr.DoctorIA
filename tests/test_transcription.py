"""
Tests for the voice transcription endpoint (without loading a real Whisper model)
"""

import io
import wave
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

pytest.importorskip("faster_whisper")

from backend.app.routers.transcription import router
from backend.app.services import transcription_service as module

app = FastAPI()
app.include_router(router)
client = TestClient(app)


def wav(seconds):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(8000)
        file.writeframes(b"\x00\x00" * int(8000 * seconds))
    return buffer.getvalue()


def post(content):
    return client.post("/api/v1/transcriptions", files={"audio": ("voz.wav", content)})


class FakeModel:
    def __init__(self, *texts):
        self.texts = texts

    def transcribe(self, samples, **options):
        assert options["language"] == "es"
        assert options["vad_filter"] is True
        return iter(SimpleNamespace(text=text) for text in self.texts), None


@pytest.fixture
def use_model(monkeypatch):
    def set_model(model):
        monkeypatch.setattr(module.transcription_service, "_model", model)

    return set_model


def test_returns_what_whisper_heard(use_model):
    use_model(FakeModel(" Tengo tos", " y fiebre."))
    response = post(wav(1))
    assert response.status_code == 200
    assert response.json() == {"text": "Tengo tos y fiebre."}


def test_silence_gives_empty_text_not_invented_text(use_model):
    use_model(FakeModel())
    assert post(wav(1)).json() == {"text": ""}


def test_unreadable_audio_is_rejected(use_model):
    use_model(FakeModel("no debe usarse"))
    assert post(b"esto no es audio").status_code == 422


def test_too_long_audio_is_rejected(use_model):
    use_model(FakeModel("no debe usarse"))
    assert post(wav(module.MAX_AUDIO_SECONDS + 1)).status_code == 422


def test_too_big_audio_is_rejected(use_model):
    use_model(FakeModel("no debe usarse"))
    assert post(b"0" * (module.MAX_AUDIO_BYTES + 1)).status_code == 413


def test_missing_model_is_an_error_not_a_simulation(use_model, monkeypatch):
    use_model(None)
    monkeypatch.setenv("WHISPER_MODEL", "/no/existe")
    assert post(wav(1)).status_code == 503
