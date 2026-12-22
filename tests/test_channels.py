"""
WhatsApp, SMS and voice channels. No test reaches Twilio, Google or Redis.
"""

import base64
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest
from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator

from main import app
from backend.app.integrations import (
    conversation, sms_service, twilio_webhook, voice_service, whatsapp_service
)
from backend.app.integrations.session_store import SessionStore
from backend.app.routers import voice
from backend.app.services import channel_diagnosis
from backend.app.services.channel_diagnosis import (
    find_age, find_severity, parse_age, parse_severity
)
from backend.app.utils.security import TokenManager

client = TestClient(app)

CHANNELS = {
    "sms": "+573001112233",
    "whatsapp": "whatsapp:+573001112233",
}


@pytest.fixture(autouse=True)
def isolated_channels(monkeypatch):
    for name in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN",
                 "TWILIO_WHATSAPP_NUMBER", "TWILIO_WEBHOOK_BASE_URL"):
        monkeypatch.delenv(name, raising=False)
    # Port 1 refuses connections, so sessions stay in memory
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:1/0")
    monkeypatch.setattr(sms_service, "sessions", SessionStore("sms_session"))
    monkeypatch.setattr(whatsapp_service, "sessions", SessionStore("whatsapp_session"))


@pytest.fixture
def service(monkeypatch):
    """Replaces the shared diagnosis service and records what it receives"""
    fake = SimpleNamespace(calls=[], result={"prediction_label": "Etiqueta de prueba"})

    def make_prediction(self, model_name, input_data, patient_id=None):
        fake.calls.append(input_data)
        return fake.result(input_data) if callable(fake.result) else fake.result

    monkeypatch.setattr(
        channel_diagnosis.PredictionService, "make_prediction", make_prediction
    )
    return fake


def twilio_form(sender, body):
    """Fields Twilio includes in the request for an incoming message"""
    return {
        "MessageSid": "SM00000000000000000000000000000000",
        "AccountSid": "AC00000000000000000000000000000000",
        "From": sender, "To": "+15005550006", "Body": body,
        "NumMedia": "0", "NumSegments": "1",
    }


def send(channel, body):
    """Send a message as Twilio does and return the text of the TwiML answer"""
    response = client.post(
        f"/api/v1/{channel}/webhook", data=twilio_form(CHANNELS[channel], body)
    )
    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("application/xml")
    root = ElementTree.fromstring(response.text)
    assert root.tag == "Response"
    return root.findtext("Message")


@pytest.mark.parametrize("channel", CHANNELS)
class TestConversation:
    def test_uses_shared_service_with_what_the_patient_said(self, channel, service):
        assert send(channel, "Hola") == conversation.ASK_SYMPTOMS
        assert send(channel, "fiebre y tos") == conversation.ASK_AGE
        assert send(channel, "tengo 42 años") == conversation.ASK_SEVERITY
        assert "Etiqueta de prueba" in send(channel, "6/10")
        assert service.calls[-1] == {
            "symptoms": ["fiebre y tos"], "age": 42, "severity": 6
        }

    def test_real_service_result_depends_on_the_symptoms(self, channel):
        send(channel, "diarrea y vómito")
        send(channel, "30")
        reply = send(channel, "5")
        assert "igraña" not in reply

    def test_unknown_answers_are_not_invented(self, channel, service):
        send(channel, "fiebre")
        send(channel, "no sé")
        send(channel, "No sé.")
        assert service.calls[-1]["age"] is None
        assert service.calls[-1]["severity"] is None

    def test_invalid_answers_are_asked_again(self, channel, service):
        send(channel, "fiebre")
        assert conversation.ASK_AGE in send(channel, "muchos")
        assert send(channel, "30") == conversation.ASK_SEVERITY
        assert conversation.ASK_SEVERITY in send(channel, "50")

    @pytest.mark.parametrize("previous", [[], ["fiebre"], ["fiebre", "30"],
                                          ["fiebre", "30", "5"]])
    def test_emergency_is_answered_at_any_step(self, channel, service, previous):
        def result(data):
            if "no puedo respirar" in data["symptoms"][-1]:
                return {"status": "emergency", "is_emergency": True,
                        "message": "Ve a urgencias", "prediction_label": None}
            return {"prediction_label": "Etiqueta de prueba"}

        service.result = result
        for message in previous:
            send(channel, message)
        assert send(channel, "no puedo respirar") == "Ve a urgencias"

    def test_insufficient_information_asks_for_more_symptoms(self, channel, service):
        service.result = {"status": "insufficient_information",
                          "message": "Cuéntame más", "prediction_label": None}
        for message in ("me siento mal", "30"):
            send(channel, message)
        assert send(channel, "5") == "Cuéntame más"

        service.result = {"status": "orientation", "message": "Orientación lista",
                          "prediction_label": "X"}
        assert "Orientación lista" in send(channel, "también tos")
        assert service.calls[-1]["symptoms"] == ["me siento mal", "también tos"]

    def test_restart(self, channel, service):
        send(channel, "fiebre")
        assert send(channel, "nuevo") == conversation.ASK_SYMPTOMS
        assert send(channel, "tos") == conversation.ASK_AGE

    def test_service_failure_still_answers_the_patient(self, channel, service):
        def fail(data):
            raise RuntimeError("detalle interno")

        service.result = fail
        assert send(channel, "fiebre") == channel_diagnosis.SERVICE_ERROR_MESSAGE

    def test_message_without_text(self, channel):
        assert "solo entiendo texto" in send(channel, "")


@pytest.mark.parametrize("channel", CHANNELS)
class TestTwilioSignature:
    def post(self, channel, signature, form=None):
        form = form or twilio_form(CHANNELS[channel], "Hola")
        return client.post(f"/api/v1/{channel}/webhook", data=form,
                           headers={"X-Twilio-Signature": signature})

    @pytest.mark.parametrize("base_url", [None, "https://clinica.example"])
    def test_signed_request_is_accepted(self, channel, base_url, monkeypatch):
        monkeypatch.setenv("TWILIO_AUTH_TOKEN", "token-de-prueba")
        if base_url:
            monkeypatch.setenv("TWILIO_WEBHOOK_BASE_URL", base_url)
        url = f"{base_url or 'http://testserver'}/api/v1/{channel}/webhook"
        form = twilio_form(CHANNELS[channel], "Hola")
        form["ProfileName"] = ""  # empty values are part of the signature
        signature = RequestValidator("token-de-prueba").compute_signature(url, form)
        assert self.post(channel, signature, form).status_code == 200
        form["Body"] = "otro texto"
        assert self.post(channel, signature, form).status_code == 403

    def test_unsigned_request_is_rejected(self, channel, monkeypatch):
        monkeypatch.setenv("TWILIO_AUTH_TOKEN", "token-de-prueba")
        assert self.post(channel, "").status_code == 403

    def test_production_requires_configuration(self, channel, monkeypatch):
        monkeypatch.setattr(twilio_webhook, "ENVIRONMENT", "production")
        assert self.post(channel, "").status_code == 503


class TestSendTest:
    URL = "/api/v1/whatsapp/send-test"

    def test_requires_login(self):
        response = client.post(self.URL, params={"to_number": "+573001112233"})
        assert response.status_code in (401, 403)

    def test_reports_missing_configuration(self):
        token = TokenManager.create_access_token({"sub": "tester"})
        response = client.post(self.URL, params={"to_number": "+573001112233"},
                               headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 503


class TestVoice:
    def post(self):
        return client.post("/api/v1/diagnosis/voice",
                           files={"audio": ("a.wav", b"audio", "audio/wav")})

    @pytest.fixture(autouse=True)
    def simulated(self, monkeypatch):
        monkeypatch.setattr(voice_service, "google_available", False)

    def say(self, monkeypatch, text):
        async def transcribe(audio):
            return text
        monkeypatch.setattr(voice_service, "transcribe_audio", transcribe)

    def test_uses_shared_service(self, service, monkeypatch):
        self.say(monkeypatch, "Tengo 45 años y fiebre desde hace 2 días")
        response = self.post()
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["diagnosis"] == "Etiqueta de prueba"
        assert service.calls == [{
            "symptoms": ["Tengo 45 años y fiebre desde hace 2 días"],
            "age": 45, "severity": None,
        }]
        assert base64.b64decode(data["audio_response_base64"], validate=True)

    def test_simulated_transcription_is_disclosed(self):
        data = self.post().json()
        assert data["transcription_simulated"] is True
        assert data["response_text"].startswith("Transcripción simulada")

    def test_simulation_is_disabled_in_production(self, monkeypatch):
        monkeypatch.setattr(voice, "ENVIRONMENT", "production")
        assert self.post().status_code == 503

    def test_unintelligible_audio_gets_no_diagnosis(self, service, monkeypatch):
        self.say(monkeypatch, "")
        assert self.post().status_code == 422
        assert service.calls == []


@pytest.mark.parametrize("text, expected", [
    ("25", 25), ("tengo 25 años", 25), ("8 meses", 0), ("18 meses", 1),
    ("3 semanas", 0), ("llevo 3 días", None), ("300", None), ("no", None),
    ("25 o 26", None),
])
def test_parse_age(text, expected):
    assert parse_age(text) == expected


@pytest.mark.parametrize("text, expected", [
    ("7", 7), ("7/10", 7), ("10 de 10", 10), ("0", None), ("11", None), ("alto", None),
])
def test_parse_severity(text, expected):
    assert parse_severity(text) == expected


@pytest.mark.parametrize("speech, age, severity", [
    ("Tengo 45 años, me duele 7 de 10", 45, 7),
    ("dolor desde hace 2 días", None, None),
    ("tengo 3 años con dolor de espalda", None, None),
    ("fiebre con gravedad 8", None, 8),
])
def test_find_in_speech(speech, age, severity):
    assert (find_age(speech), find_severity(speech)) == (age, severity)
