"""
Integrations package for Mr.DoctorIA
Contains external service integrations: WhatsApp, SMS, Voice, etc.
"""

try:
    from .whatsapp_service import router as whatsapp_router
except Exception as e:
    print(f"Warning: Could not load WhatsApp service: {e}")
    whatsapp_router = None

try:
    from .sms_service import router as sms_router
except Exception as e:
    print(f"Warning: Could not load SMS service: {e}")
    sms_router = None

from .voice_service import voice_service, get_voice_service

__all__ = [
    'whatsapp_router',
    'sms_router',
    'voice_service',
    'get_voice_service'
]
