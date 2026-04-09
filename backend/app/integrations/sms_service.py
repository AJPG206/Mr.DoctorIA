"""
SMS Service for patients without data connection
Uses Twilio SMS API for fallback diagnosis
"""

import os
import json
import redis
import logging
from datetime import datetime
from fastapi import APIRouter, Request

logger = logging.getLogger(__name__)

# Initialize Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "test_sid")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "test_token")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "+12345678900")

try:
    from twilio.rest import Client
    twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
except Exception as e:
    logger.warning(f"Twilio not configured: {e}")
    twilio_client = None

# Redis for session management (separate DB for SMS)
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    redis_client.ping()
except Exception as e:
    logger.warning(f"Redis not available: {e}")
    redis_client = None

router = APIRouter(prefix="/api/v1/sms", tags=["sms"])

# Constants
SMS_STATES = {
    "START": "start",
    "SYMPTOMS": "symptoms",
    "AGE": "age",
    "SEVERITY": "severity",
    "RESULT": "result"
}


class SMSService:
    @staticmethod
    def get_session(phone: str) -> dict:
        """Get SMS conversation session from Redis"""
        if not redis_client:
            return {
                "step": SMS_STATES["START"],
                "phone": phone,
                "symptoms": [],
                "age": None,
                "severity": None
            }
        
        try:
            key = f"sms_session:{phone}"
            data = redis_client.get(key)
            return json.loads(data) if data else {
                "step": SMS_STATES["START"],
                "phone": phone,
                "symptoms": [],
                "age": None,
                "severity": None
            }
        except Exception as e:
            logger.error(f"Error getting SMS session: {e}")
            return {
                "step": SMS_STATES["START"],
                "phone": phone,
                "symptoms": [],
                "age": None,
                "severity": None
            }
    
    @staticmethod
    def save_session(phone: str, session: dict):
        """Save SMS conversation session to Redis"""
        if not redis_client:
            return
        
        try:
            key = f"sms_session:{phone}"
            redis_client.setex(key, 3600, json.dumps(session))
        except Exception as e:
            logger.error(f"Error saving SMS session: {e}")
    
    @staticmethod
    def send_sms(to_phone: str, message: str):
        """Send SMS via Twilio"""
        if not twilio_client:
            logger.info(f"[MOCK] SMS to {to_phone}: {message}")
            return
        
        try:
            twilio_client.messages.create(
                from_=TWILIO_PHONE_NUMBER,
                to=to_phone,
                body=message
            )
            logger.info(f"SMS sent to {to_phone}")
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
    
    @staticmethod
    async def process_sms(from_phone: str, message_text: str):
        """Process incoming SMS and respond with diagnosis"""
        session = SMSService.get_session(from_phone)
        
        # Command handling
        msg_lower = message_text.lower().strip()
        
        if msg_lower in ['start', 'nuevo', 'reset']:
            session = {
                "step": SMS_STATES["START"],
                "phone": from_phone,
                "symptoms": [],
                "age": None,
                "severity": None
            }
        
        # Conversation flow
        if session["step"] == SMS_STATES["START"]:
            session["step"] = SMS_STATES["SYMPTOMS"]
            response = "Mr.DoctorIA SMS\n\nCuéntame tus síntomas (ej: dolor cabeza, fiebre)"
        
        elif session["step"] == SMS_STATES["SYMPTOMS"]:
            session["symptoms"] = message_text
            session["step"] = SMS_STATES["AGE"]
            response = "¿Cuántos años tienes? (ej: 25)"
        
        elif session["step"] == SMS_STATES["AGE"]:
            try:
                age = int(''.join(filter(str.isdigit, message_text)) or "30")
                session["age"] = age
                session["step"] = SMS_STATES["SEVERITY"]
                response = f"Edad: {age}\n\nSeveridad 1-10? (ej: 7)"
            except ValueError:
                response = "Por favor envía un número (ej: 25)"
        
        elif session["step"] == SMS_STATES["SEVERITY"]:
            try:
                severity = int(''.join(filter(str.isdigit, message_text)) or "5")
                severity = max(1, min(10, severity))
                
                # Mock prediction
                diagnosis = "Probable Migraña"
                diagnosis_short = "Probable migraña (92%)\n\nDescansa, toma agua.\nSi empeora, ve a clínica.\n\nNuevo? Escribe 'start'"
                
                response = diagnosis_short
                session["step"] = SMS_STATES["RESULT"]
            except ValueError:
                response = "Por favor envía número 1-10"
        
        else:
            response = "Escribe 'start' para nuevo diagnosis"
        
        SMSService.save_session(from_phone, session)
        SMSService.send_sms(from_phone, response)
        
        logger.info(f"SMS conversation with {from_phone}: step={session['step']}")
        return response


# ============= ENDPOINTS =============

@router.post("/webhook")
async def sms_webhook(request: Request):
    """
    SMS incoming message webhook
    Called by Twilio when user sends SMS
    """
    data = await request.json()
    
    try:
        from_phone = data.get('From', 'unknown')
        message = data.get('Body', '')
        
        if not message:
            return {"status": "error"}
        
        await SMSService.process_sms(from_phone, message)
        return {"status": "ok"}
    
    except Exception as e:
        logger.error(f"Error processing SMS webhook: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/status")
async def sms_status():
    """Health check for SMS integration"""
    return {
        "status": "active",
        "service": "SMS Bot",
        "timestamp": datetime.now().isoformat(),
        "configured": TWILIO_ACCOUNT_SID != "test_sid"
    }
