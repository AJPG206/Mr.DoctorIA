"""
SMS channel for patients without a data connection.
Twilio calls the webhook and sends the TwiML answer back as an SMS.
"""

from datetime import datetime

from fastapi import APIRouter, Request

from backend.app.integrations.session_store import SessionStore
from backend.app.integrations.twilio_webhook import answer_webhook, is_configured

router = APIRouter(prefix="/api/v1/sms", tags=["sms"])

sessions = SessionStore("sms_session")


@router.post("/webhook")
async def sms_webhook(request: Request):
    """Incoming SMS, called by Twilio"""
    return await answer_webhook(request, sessions)


@router.get("/status")
async def sms_status():
    """Health check for SMS integration"""
    return {
        "status": "active",
        "service": "SMS Bot",
        "timestamp": datetime.now().isoformat(),
        "configured": is_configured()
    }
