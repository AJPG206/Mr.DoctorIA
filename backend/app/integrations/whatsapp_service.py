"""
WhatsApp channel.
Twilio calls the webhook and sends the TwiML answer back over WhatsApp.
"""

import logging
import os
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from twilio.rest import Client

from backend.app.integrations.session_store import SessionStore
from backend.app.integrations.twilio_webhook import answer_webhook, is_configured
from backend.app.utils.security import verify_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/whatsapp", tags=["whatsapp"])

sessions = SessionStore("whatsapp_session")


def send_whatsapp_message(to_number: str, message: str) -> None:
    """Start a message through the Twilio API (replies use TwiML instead)"""
    address = to_number if to_number.startswith("whatsapp:") else f"whatsapp:{to_number}"
    client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
    client.messages.create(
        from_=os.environ["TWILIO_WHATSAPP_NUMBER"], to=address, body=message
    )


@router.post("/webhook")
async def whatsapp_webhook(request: Request):
    """Incoming WhatsApp message, called by Twilio"""
    return await answer_webhook(request, sessions)


@router.get("/status")
async def whatsapp_status():
    """Health check for WhatsApp integration"""
    return {
        "status": "active",
        "service": "WhatsApp Bot",
        "timestamp": datetime.now().isoformat(),
        "configured": is_configured()
    }


@router.post("/send-test")
def send_test_message(
    to_number: str,
    message: str = "Hola desde Mr.DoctorIA! 🏥",
    current_user: dict = Depends(verify_token)
):
    """Send a test message - REQUIRES AUTH, it goes to a real phone"""
    if not is_configured() or not os.getenv("TWILIO_WHATSAPP_NUMBER"):
        raise HTTPException(status_code=503, detail="Twilio is not configured")
    try:
        send_whatsapp_message(to_number, message)
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")
        raise HTTPException(status_code=502, detail="Twilio did not accept the message")
    return {"status": "sent", "to": to_number}
