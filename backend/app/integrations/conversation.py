"""
Guided conversation shared by WhatsApp and SMS: symptoms, age, severity, result.
"""

import logging
import re
from typing import Tuple

from backend.app.services.channel_diagnosis import (
    SERVICE_ERROR_MESSAGE,
    diagnose,
    parse_age,
    parse_severity,
)

logger = logging.getLogger(__name__)

RESTART_WORDS = {"nuevo", "nueva", "start", "reset", "reiniciar"}
GREETINGS = {
    "hola", "buenas", "buenos dias", "buenos días", "buenas tardes",
    "buenas noches", "hello", "hi",
}
UNKNOWN_ANSWERS = {"no se", "no sé", "no lo se", "no lo sé", "prefiero no decir"}

ASK_SYMPTOMS = (
    "Hola, soy Mr.DoctorIA. Cuéntame qué síntomas tienes "
    "(ejemplo: fiebre y tos desde ayer)."
)
ASK_AGE = "¿Cuántos años tienes? (ejemplo: 25). Si no lo sabes, escribe «no sé»."
ASK_SEVERITY = (
    "Del 1 al 10, ¿qué tan fuerte es? (1 leve, 10 muy grave). "
    "Si no lo sabes, escribe «no sé»."
)
RESTART_HINT = "Para otra consulta escribe «nuevo»."


def handle_message(session: dict, text: str) -> Tuple[dict, str]:
    """Process one incoming message. Returns the new session and the reply."""
    try:
        return _advance(dict(session), text.strip())
    except Exception as e:
        # The patient must always get an answer. The session is left as it was,
        # so sending the message again retries the same step.
        logger.error("Error handling conversation: %s", type(e).__name__, exc_info=True)
        return session, SERVICE_ERROR_MESSAGE


def _advance(session: dict, text: str) -> Tuple[dict, str]:
    normalized = re.sub(r"[^\w\s]", "", text.lower()).strip()

    if normalized in RESTART_WORDS:
        return {}, ASK_SYMPTOMS
    if not normalized or normalized in GREETINGS:
        return session, _next_question(session)

    # Warning signs are checked in every message, whatever was being asked.
    check = diagnose([text], session.get("age"), session.get("severity"))
    if check.is_emergency:
        return {"done": True}, check.message

    if session.get("done"):
        return session, RESTART_HINT

    if not session.get("symptoms") or session.get("needs_more"):
        session["symptoms"] = session.get("symptoms", []) + [text]
        session["needs_more"] = False
    elif "age" not in session:
        age = parse_age(text)
        if age is None and normalized not in UNKNOWN_ANSWERS:
            return session, f"No entendí la edad. {ASK_AGE}"
        session["age"] = age
    else:
        severity = parse_severity(text)
        if severity is None and normalized not in UNKNOWN_ANSWERS:
            return session, f"No entendí el número. {ASK_SEVERITY}"
        session["severity"] = severity

    if "age" not in session or "severity" not in session:
        return session, _next_question(session)

    result = diagnose(session["symptoms"], session["age"], session["severity"])
    if result.needs_more_information:
        session["needs_more"] = True
        return session, result.message
    return {"done": True}, f"{result.message}\n\n{RESTART_HINT}"


def _next_question(session: dict) -> str:
    if session.get("done"):
        return RESTART_HINT
    if not session.get("symptoms") or session.get("needs_more"):
        return ASK_SYMPTOMS
    if "age" not in session:
        return ASK_AGE
    return ASK_SEVERITY
