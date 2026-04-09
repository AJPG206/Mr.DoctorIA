"""
WhatsApp Bot Integration Service
Handles conversational diagnosis via WhatsApp using Twilio
"""

import os
import json
import redis
import logging
from datetime import datetime
from fastapi import APIRouter, Request, HTTPException
from twilio.rest import Client

logger = logging.getLogger(__name__)

# Initialize Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "test_sid")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "test_token")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+12345678900")

try:
    twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
except Exception as e:
    logger.warning(f"Twilio not configured: {e}")

# Redis for session management
try:
    redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
    redis_client.ping()
except Exception as e:
    logger.warning(f"Redis not available: {e}")
    redis_client = None

router = APIRouter(prefix="/api/v1/whatsapp", tags=["whatsapp"])

# Constants
CONVERSATION_STEPS = {
    "START": "start",
    "SYMPTOMS": "symptoms",
    "AGE": "age",
    "SEVERITY": "severity",
    "RESULT": "result"
}

COMMON_SYMPTOMS_ES = {
    "cabeza": "dolor de cabeza",
    "fiebre": "fiebre",
    "estómago": "dolor estomacal",
    "garganta": "dolor de garganta",
    "tos": "tos",
    "nariz": "congestión nasal",
    "fatiga": "fatiga",
    "vomito": "vómito",
    "diarrea": "diarrea",
    "cuerpo": "dolor corporal"
}


# ============= HELPER FUNCTIONS =============

def extract_symptoms_from_text(text: str) -> list:
    """Extract symptoms from Colombian Spanish text"""
    text_lower = text.lower()
    symptoms = set()
    
    for symptom_key, symptom_name in COMMON_SYMPTOMS_ES.items():
        if symptom_key in text_lower:
            symptoms.add(symptom_name)
    
    return list(symptoms) if symptoms else ["síntomas generales"]


def get_patient_session(phone_number: str) -> dict:
    """Retrieve patient conversation state from Redis"""
    if not redis_client:
        return {
            "step": CONVERSATION_STEPS["START"],
            "phone": phone_number,
            "started_at": datetime.now().isoformat(),
            "symptoms": [],
            "age": None,
            "severity": None
        }
    
    try:
        session_key = f"whatsapp_session:{phone_number}"
        session_data = redis_client.get(session_key)
        
        if not session_data:
            return {
                "step": CONVERSATION_STEPS["START"],
                "phone": phone_number,
                "started_at": datetime.now().isoformat(),
                "symptoms": [],
                "age": None,
                "severity": None
            }
        
        return json.loads(session_data)
    except Exception as e:
        logger.error(f"Error getting session: {e}")
        return {
            "step": CONVERSATION_STEPS["START"],
            "phone": phone_number,
            "started_at": datetime.now().isoformat(),
            "symptoms": [],
            "age": None,
            "severity": None
        }


def save_patient_session(phone_number: str, session: dict):
    """Save patient conversation state to Redis"""
    if not redis_client:
        return
    
    try:
        session_key = f"whatsapp_session:{phone_number}"
        redis_client.setex(
            session_key,
            3600,  # Expire after 1 hour
            json.dumps(session)
        )
    except Exception as e:
        logger.error(f"Error saving session: {e}")


def format_diagnosis_message(diagnosis_data: dict) -> str:
    """Format diagnosis result as WhatsApp message"""
    return f"""💊 *Resultado de tu diagnosis*

*Condición probable:* {diagnosis_data.get('diagnosis', 'Indeterminada')}
*Confianza:* {int(diagnosis_data.get('confidence', 0) * 100)}%

*¿Qué es esto?*
{diagnosis_data.get('explanation', 'Consulta un médico')}

*Qué hacer:*
1️⃣ Descansa
2️⃣ Toma agua
3️⃣ Monitorea síntomas

⚠️ {diagnosis_data.get('warning', 'Consulta doctor si empeora')}

¿Necesitas ayuda? Responde:
- "clínicas" para ver opciones cerca
- "doctor" para telemedicina"""


def send_whatsapp_message(to_number: str, message: str):
    """Send message via WhatsApp"""
    if not twilio_client:
        logger.info(f"[MOCK] WhatsApp message would be sent to {to_number}: {message}")
        return
    
    try:
        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            to=f"whatsapp:{to_number}",
            body=message
        )
        logger.info(f"WhatsApp message sent to {to_number}")
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")


# ============= ENDPOINTS =============

@router.post("/webhook")
async def whatsapp_webhook(request: Request):
    """
    WhatsApp incoming message webhook
    Called by Twilio when user sends message
    """
    data = await request.json()
    
    try:
        # Parse incoming message
        from_number = data.get('From', data.get('messages', [{}])[0].get('from', 'unknown'))
        message_text = data.get('Body', data.get('messages', [{}])[0].get('text', {}).get('body', ''))
        
        if not message_text:
            return {"status": "error", "message": "No message text"}
        
        # Get patient session
        session = get_patient_session(from_number)
        response_message = ""
        
        # Handle conversation flow
        if session["step"] == CONVERSATION_STEPS["START"]:
            # Extract and store symptoms
            symptoms = extract_symptoms_from_text(message_text)
            
            if symptoms:
                session["symptoms"] = symptoms
                session["step"] = CONVERSATION_STEPS["AGE"]
                response_message = f"🙋 Entendido, tienes: {', '.join(symptoms)}\n\n¿Cuántos años tienes? (ejemplo: 25)"
            else:
                response_message = "No entendí bien. ¿Qué síntomas tienes?\n\nEjemplos:\n- Dolor de cabeza\n- Fiebre\n- Dolor estomacal"
        
        elif session["step"] == CONVERSATION_STEPS["AGE"]:
            try:
                age = int(''.join(filter(str.isdigit, message_text)) or "30")
                session["age"] = age
                session["step"] = CONVERSATION_STEPS["SEVERITY"]
                response_message = f"👤 Edad: {age} años\n\n¿Qué gravedad tiene? (1=leve, 10=muy grave)"
            except ValueError:
                response_message = "Por favor, envía un número (ejemplo: 25)"
        
        elif session["step"] == CONVERSATION_STEPS["SEVERITY"]:
            try:
                severity = int(''.join(filter(str.isdigit, message_text)) or "5")
                severity = max(1, min(10, severity))  # Clamp 1-10
                session["severity"] = severity
                session["step"] = CONVERSATION_STEPS["RESULT"]
                
                # Mock prediction (en producción iría a PredictionService)
                prediction = {
                    "diagnosis": "Probable Migraña",
                    "confidence": 0.92,
                    "explanation": "La migraña es un dolor de cabeza intenso, a menudo bilateral, que puede acompañarse de náuseas.",
                    "warning": "Si el dolor es muy severo o persiste, consulta un médico."
                }
                
                # Format and send result
                response_message = format_diagnosis_message(prediction)
            except ValueError:
                response_message = "Por favor, envía un número del 1 al 10"
        
        # Save updated session
        save_patient_session(from_number, session)
        
        # Send response
        send_whatsapp_message(from_number, response_message)
        
        logger.info(f"WhatsApp conversation with {from_number}: step={session['step']}")
        return {"status": "success", "session_step": session["step"]}
    
    except Exception as e:
        logger.error(f"Error processing WhatsApp webhook: {e}")
        return {"status": "error", "message": str(e)}


@router.get("/status")
async def whatsapp_status():
    """Health check for WhatsApp integration"""
    return {
        "status": "active",
        "service": "WhatsApp Bot",
        "timestamp": datetime.now().isoformat(),
        "configured": TWILIO_ACCOUNT_SID != "test_sid"
    }


@router.post("/send-test")
async def send_test_message(to_number: str, message: str = "Hola desde Mr.DoctorIA! 🏥"):
    """Send test message (for demo purposes)"""
    try:
        send_whatsapp_message(to_number, message)
        return {"status": "sent", "to": to_number}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
