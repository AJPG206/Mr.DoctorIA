"""
Common diagnosis path for the text and voice channels.

WhatsApp, SMS and voice all go through `diagnose`, which calls the shared
PredictionService. No channel should produce a diagnosis of its own.
"""

import logging
import re
from dataclasses import dataclass
from typing import List, Optional

from backend.app.services.ml_service import PredictionService

logger = logging.getLogger(__name__)

SERVICE_ERROR_MESSAGE = (
    "No pude procesar tu consulta en este momento. "
    "Si crees que es una urgencia, llama ya a la línea de emergencias "
    "(123 en Colombia) o ve al centro de salud más cercano."
)


@dataclass
class ChannelDiagnosis:
    """What a channel needs to answer the patient"""

    message: str
    label: Optional[str] = None
    confidence: Optional[float] = None
    is_emergency: bool = False
    needs_more_information: bool = False


def diagnose(
    symptoms: List[str],
    age: Optional[int] = None,
    severity: Optional[int] = None,
) -> ChannelDiagnosis:
    """
    Get a diagnosis from the shared service.

    `symptoms` holds the patient's literal words. Unknown age or severity stay
    as None: they must never be replaced with an invented value.
    """
    result = PredictionService().make_prediction(
        model_name="",
        input_data={"symptoms": symptoms, "age": age, "severity": severity},
    )
    label = result.get("prediction_label")

    # A result with "status" carries a message already written for the patient.
    # Without it, "message" is a technical note and the text is built here.
    if result.get("status"):
        message = result["message"]
    else:
        message = (
            f"Orientación preliminar: {label or 'sin determinar'}.\n"
            "Es una demostración automática, no un diagnóstico. "
            "Consulta a un médico, y si empeoras acude a urgencias."
        )

    return ChannelDiagnosis(
        message=message,
        label=label,
        confidence=result.get("confidence"),
        is_emergency=bool(result.get("is_emergency")),
        needs_more_information=result.get("status") == "insufficient_information",
    )


def parse_age(text: str) -> Optional[int]:
    """Read an age in years from a reply to "how old are you?", or None"""
    lowered = text.lower()
    numbers = re.findall(r"\d+", lowered)
    # "llevo 3 días" is how long the symptoms have lasted, not an age
    if len(numbers) != 1 or re.search(r"\b(hace|llevo|desde)\b", lowered):
        return None
    age = int(numbers[0])
    if re.search(r"\bmes(es)?\b", lowered):
        age //= 12
    elif re.search(r"\b(d[ií]as?|semanas?)\b", lowered):
        age = 0
    return age if 0 <= age <= 120 else None


def parse_severity(text: str) -> Optional[int]:
    """Read a 1-10 severity from a reply such as "7", "7/10" or "7 de 10", or None"""
    cleaned = re.sub(r"(\d+)\s*(?:/|de|sobre)\s*10\b", r"\1", text.lower())
    numbers = re.findall(r"\d+", cleaned)
    if len(numbers) != 1:
        return None
    severity = int(numbers[0])
    return severity if 1 <= severity <= 10 else None


def find_age(speech: str) -> Optional[int]:
    """Find an age stated in free speech ("tengo 45 años"), or None"""
    # "tengo 3 años con dolor" may be a duration, so it is not taken as an age
    match = re.search(
        r"\b(?:tengo|tiene|edad(?:\s+de)?)\s+(\d{1,3})\s+años\b(?!\s+(?:con|de)\b)",
        speech.lower(),
    )
    return parse_age(match.group(1)) if match else None


def find_severity(speech: str) -> Optional[int]:
    """Find a severity stated in free speech ("gravedad 7", "7 de 10"), or None"""
    lowered = speech.lower()
    match = re.search(
        r"\b(?:gravedad|severidad|intensidad)\s+(?:de\s+|es\s+)?(\d{1,2})\b", lowered
    ) or re.search(r"\b(\d{1,2})\s*(?:/|de|sobre)\s*10\b", lowered)
    return parse_severity(match.group(1)) if match else None
