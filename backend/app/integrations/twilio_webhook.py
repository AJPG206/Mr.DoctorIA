"""
Twilio webhook plumbing shared by WhatsApp and SMS.

Twilio posts incoming messages as application/x-www-form-urlencoded, signs them
with X-Twilio-Signature, and expects TwiML (XML) back.
https://www.twilio.com/docs/messaging/guides/webhook-request
https://www.twilio.com/docs/usage/webhooks/webhooks-security
"""

import logging
import os
from typing import Optional

from fastapi import HTTPException, Request, Response
from starlette.datastructures import FormData
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse

from backend.app.integrations.conversation import handle_message
from backend.app.integrations.session_store import SessionStore
from backend.config import ENVIRONMENT

logger = logging.getLogger(__name__)

# Twilio rejects message bodies longer than this
MAX_BODY_LENGTH = 1600


def is_configured() -> bool:
    return bool(os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"))


async def read_verified_form(request: Request) -> FormData:
    """Read the form Twilio sent, rejecting requests that Twilio did not sign"""
    form = await request.form()
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")

    if not auth_token:
        if ENVIRONMENT == "production":
            raise HTTPException(status_code=503, detail="Twilio is not configured")
        logger.warning("TWILIO_AUTH_TOKEN not set: webhook signature not checked")
        return form

    # Twilio signs the public URL, which differs from request.url behind a proxy
    url = str(request.url)
    base_url = os.getenv("TWILIO_WEBHOOK_BASE_URL")
    if base_url:
        query = f"?{request.url.query}" if request.url.query else ""
        url = f"{base_url.rstrip('/')}{request.url.path}{query}"

    signature = request.headers.get("X-Twilio-Signature", "")
    if not RequestValidator(auth_token).validate(url, form, signature):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
    return form


def twiml_reply(message: Optional[str] = None) -> Response:
    """Build the TwiML answer. Without a message, Twilio sends nothing."""
    twiml = MessagingResponse()
    if message:
        twiml.message(message[:MAX_BODY_LENGTH])
    return Response(content=str(twiml), media_type="application/xml")


async def answer_webhook(request: Request, sessions: SessionStore) -> Response:
    """Handle one incoming message from either channel"""
    form = await read_verified_form(request)
    sender = form.get("From")
    if not sender:
        raise HTTPException(status_code=400, detail="Missing From")

    body = form.get("Body") or ""
    if not body.strip():
        return twiml_reply("Por ahora solo entiendo texto. Escríbeme tus síntomas.")

    session, reply = handle_message(sessions.get(sender), body)
    sessions.save(sender, session)
    return twiml_reply(reply)
