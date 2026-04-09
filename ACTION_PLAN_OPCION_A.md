# 🚀 ACTION PLAN - OPCIÓN A (ACCESIBILIDAD FULL)
## Mr.DoctorIA: Diagnosis para TODO colombiano

**Objetivo**: Implementar sistema accesible + diferenciador en 6 horas  
**Timeline**: Comenzar AHORA (31 Marzo 2026)  
**Resultado**: MVP accesible con WhatsApp + Voice + SMS

---

## 📋 ESTRUCTURA DEL PLAN

```
FASE 1: Frontend React (2-3 horas)
├─ UI simple (5 botones grandes, emojis)
├─ Chatbot conversacional (no formularios)
└─ Sin jerga médica

FASE 2: WhatsApp Bot Backend (1.5 horas)
├─ Twilio WhatsApp Business API
├─ NLP para síntomas en español
└─ Integration con ML models

FASE 3: Voice Input (1.5 horas)
├─ Google Speech-to-Text (Spanish)
├─ Text-to-Speech respuesta
└─ React component integration

FASE 4: SMS Fallback (1 hora)
├─ Twilio SMS API
├─ State management en Redis
└─ Dialog flow similar a WhatsApp

FASE 5: Testing + Demo Prep (30 min)
├─ Verificación de flujos
├─ QR for WhatsApp demo
└─ Recording voice demo

TOTAL: 6-7 horas
```

---

## 🎯 FASE 1: FRONTEND REACT (2-3 HORAS)

### Paso 1.1: Simplificar App.jsx
**Archivo**: `frontend/src/App.jsx`

```jsx
import React, { useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ChakraProvider, Box, Container } from '@chakra-ui/react';
import ChatbotInterface from './pages/ChatbotInterface';
import ResultsPage from './pages/ResultsPage';
import VoiceInput from './components/VoiceInput';

function App() {
  const [diagnosis, setDiagnosis] = useState(null);

  return (
    <ChakraProvider>
      <BrowserRouter>
        <Container maxW="container.md" bg="white" minH="100vh">
          <Routes>
            <Route 
              path="/" 
              element={<ChatbotInterface onDiagnosis={setDiagnosis} />}
            />
            <Route 
              path="/results" 
              element={<ResultsPage diagnosis={diagnosis} />}
            />
          </Routes>
        </Container>
      </BrowserRouter>
    </ChakraProvider>
  );
}

export default App;
```

### Paso 1.2: Crear ChatbotInterface (Conversacional, Sin Formularios)
**Archivo**: `frontend/src/pages/ChatbotInterface.jsx`

```jsx
import React, { useState } from 'react';
import {
  Box,
  Button,
  VStack,
  HStack,
  Text,
  Heading,
  useToast,
} from '@chakra-ui/react';
import { useNavigate } from 'react-router-dom';
import VoiceInput from '../components/VoiceInput';
import axios from 'axios';

const CONVERSATION_STEPS = {
  INICIO: 'inicio',
  SINTOMAS: 'sintomas',
  EDAD: 'edad',
  SEVERIDAD: 'severidad',
  RESULTADO: 'resultado',
};

export default function ChatbotInterface({ onDiagnosis }) {
  const [step, setStep] = useState(CONVERSATION_STEPS.INICIO);
  const [patientData, setPatientData] = useState({});
  const [messages, setMessages] = useState([
    { type: 'bot', text: '👋 Hola! ¿Cómo estás hoy?' }
  ]);
  const toast = useToast();
  const navigate = useNavigate();

  const handleResponse = async (input) => {
    // Add user message
    setMessages(prev => [...prev, { type: 'user', text: input }]);

    try {
      switch (step) {
        case CONVERSATION_STEPS.INICIO:
          // Collect general symptoms
          setPatientData(prev => ({
            ...prev,
            symptom_description: input
          }));
          setMessages(prev => [...prev, {
            type: 'bot',
            text: '¿Cuántos años tienes? (ejemplo: 25)'
          }]);
          setStep(CONVERSATION_STEPS.EDAD);
          break;

        case CONVERSATION_STEPS.EDAD:
          const age = parseInt(input) || 25;
          setPatientData(prev => ({ ...prev, age }));
          setMessages(prev => [...prev, {
            type: 'bot',
            text: '¿Qué tanta gravedad tiene? (1 = leve, 10 = muy grave)'
          }]);
          setStep(CONVERSATION_STEPS.SEVERIDAD);
          break;

        case CONVERSATION_STEPS.SEVERIDAD:
          const severity = Math.min(10, Math.max(1, parseInt(input) || 5));
          const finalData = {
            ...patientData,
            severity,
            symptoms: patientData.symptom_description
          };

          // Call backend
          const response = await axios.post(
            '/api/v1/predictions/',
            { patient_data: finalData },
            { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
          );

          onDiagnosis(response.data);
          navigate('/results');
          break;
      }
    } catch (error) {
      toast({ title: 'Error', description: error.message, status: 'error' });
    }
  };

  return (
    <Box bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" minH="100vh" p={4}>
      <VStack spacing={4} align="stretch">
        {/* Header */}
        <Box textAlign="center" color="white">
          <Heading size="lg">🏥 Mr.DoctorIA</Heading>
          <Text fontSize="sm">Diagnosis inteligente</Text>
        </Box>

        {/* Chat Messages */}
        <Box
          bg="white"
          borderRadius="lg"
          p={4}
          minH="400px"
          maxH="500px"
          overflowY="auto"
          boxShadow="lg"
        >
          <VStack align="start" spacing={3}>
            {messages.map((msg, idx) => (
              <HStack
                key={idx}
                w="100%"
                justify={msg.type === 'user' ? 'flex-end' : 'flex-start'}
              >
                <Box
                  bg={msg.type === 'user' ? '#667eea' : '#f0f0f0'}
                  color={msg.type === 'user' ? 'white' : 'black'}
                  borderRadius="lg"
                  p={3}
                  maxW="80%"
                  wordBreak="break-word"
                >
                  <Text fontSize="md">{msg.text}</Text>
                </Box>
              </HStack>
            ))}
          </VStack>
        </Box>

        {/* Input Options */}
        <VStack spacing={2} w="100%">
          {/* Quick response buttons */}
          {step === CONVERSATION_STEPS.INICIO && (
            <VStack w="100%" spacing={2}>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                onClick={() => handleResponse('Me duele la cabeza')}
              >
                😷 Me duele la cabeza
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                onClick={() => handleResponse('Tengo fiebre')}
              >
                🤒 Tengo fiebre
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                onClick={() => handleResponse('Me duele el estómago')}
              >
                🤢 Me duele el estómago
              </Button>
              <Button
                w="100%"
                size="lg"
                bg="white"
                color="#667eea"
                fontWeight="bold"
                onClick={() => handleResponse('Otro')}
              >
                ✍️ Escribir otro
              </Button>
            </VStack>
          )}

          {/* Number inputs */}
          {(step === CONVERSATION_STEPS.EDAD || step === CONVERSATION_STEPS.SEVERIDAD) && (
            <HStack w="100%">
              <input
                type="text"
                placeholder="Tu respuesta..."
                style={{
                  flex: 1,
                  padding: '12px',
                  borderRadius: '8px',
                  border: 'none',
                  fontSize: '16px'
                }}
                onKeyPress={(e) => {
                  if (e.key === 'Enter') {
                    handleResponse(e.target.value);
                    e.target.value = '';
                  }
                }}
              />
              <Button
                colorScheme="purple"
                onClick={(e) => {
                  const input = e.target.previousSibling.value;
                  handleResponse(input);
                  e.target.previousSibling.value = '';
                }}
              >
                ➤
              </Button>
            </HStack>
          )}
        </VStack>

        {/* Voice Input */}
        <VoiceInput onResult={handleResponse} />
      </VStack>
    </Box>
  );
}
```

### Paso 1.3: Crear ResultsPage (Explicación Simple)
**Archivo**: `frontend/src/pages/ResultsPage.jsx`

```jsx
import React from 'react';
import {
  Box,
  Button,
  VStack,
  Heading,
  Text,
  List,
  ListItem,
  ListIcon,
} from '@chakra-ui/react';
import { CheckCircleIcon, WarningIcon } from '@chakra-ui/icons';
import { useNavigate } from 'react-router-dom';

export default function ResultsPage({ diagnosis }) {
  const navigate = useNavigate();

  if (!diagnosis) {
    return <Text>Cargando resultado...</Text>;
  }

  const isSevere = diagnosis.confidence > 0.8;

  return (
    <Box bg="linear-gradient(135deg, #667eea 0%, #764ba2 100%)" minH="100vh" p={4}>
      <VStack spacing={6} align="stretch">
        {/* Result Card */}
        <Box bg="white" borderRadius="lg" p={6} boxShadow="lg">
          <Heading size="lg" mb={4} color="#667eea">
            💊 {diagnosis.diagnosis || 'Resultado'}
          </Heading>

          <Box bg="#f9f9f9" p={4} borderRadius="md" mb={4}>
            <Text fontSize="sm" color="gray">
              <strong>Confianza:</strong> {Math.round(diagnosis.confidence * 100)}%
            </Text>
            <Text fontSize="sm" color={isSevere ? 'red' : 'green'} fontWeight="bold">
              {isSevere ? '⚠️ Requiere atención médica' : '✅ Probablemente manejable'}
            </Text>
          </Box>

          {/* Simple Explanation */}
          <Box bg="#fffbea" p={4} borderRadius="md" mb={4}>
            <Text fontSize="md" fontWeight="bold" mb={2}>¿Qué es esto?</Text>
            <Text fontSize="sm" lineHeight="1.6">
              {diagnosis.explanation || 'Este síntoma puede indicar una condición que debe ser evaluada.'}
            </Text>
          </Box>

          {/* What to Do */}
          <Box bg="#f0f9ff" p={4} borderRadius="md" mb={4}>
            <Text fontSize="md" fontWeight="bold" mb={2}>¿Qué debo hacer?</Text>
            <List spacing={2}>
              <ListItem fontSize="sm">
                <ListIcon as={CheckCircleIcon} color="green.500" />
                Descansa en lugar oscuro y tranquilo
              </ListItem>
              <ListItem fontSize="sm">
                <ListIcon as={CheckCircleIcon} color="green.500" />
                Toma mucha agua
              </ListItem>
              <ListItem fontSize="sm">
                <ListIcon as={CheckCircleIcon} color="green.500" />
                Evita pantallas por un tiempo
              </ListItem>
            </List>
          </Box>

          {/* When to See Doctor */}
          {isSevere && (
            <Box bg="#fee" p={4} borderRadius="md" mb={4}>
              <Text fontSize="md" fontWeight="bold" mb={2} color="red">
                ⚠️ Consulta un doctor si:
              </Text>
              <List spacing={2}>
                <ListItem fontSize="sm">
                  <ListIcon as={WarningIcon} color="red.500" />
                  El dolor no mejora en 2 horas
                </ListItem>
                <ListItem fontSize="sm">
                  <ListIcon as={WarningIcon} color="red.500" />
                  Tienes fiebre alta (>38°C)
                </ListItem>
                <ListItem fontSize="sm">
                  <ListIcon as={WarningIcon} color="red.500" />
                  Se acompaña de vómito/mareo
                </ListItem>
              </List>
            </Box>
          )}
        </Box>

        {/* Action Buttons */}
        <VStack spacing={3} w="100%">
          <Button
            w="100%"
            size="lg"
            bg="white"
            color="#667eea"
            fontWeight="bold"
            onClick={() => {
              // TODO: Integrate clinic finder
            }}
          >
            🏥 Buscar clínicas cercanas
          </Button>
          <Button
            w="100%"
            size="lg"
            bg="white"
            color="#667eea"
            fontWeight="bold"
            onClick={() => {
              // TODO: Integrate telemedicine
            }}
          >
            ☎️ Hablar con doctor ($25k)
          </Button>
          <Button
            w="100%"
            size="lg"
            bg="rgba(255,255,255,0.2)"
            color="white"
            fontWeight="bold"
            onClick={() => navigate('/')}
          >
            ← Nueva búsqueda
          </Button>
        </VStack>
      </VStack>
    </Box>
  );
}
```

### Paso 1.4: Crear VoiceInput Component
**Archivo**: `frontend/src/components/VoiceInput.jsx`

```jsx
import React, { useRef, useState } from 'react';
import { Button, HStack, Text, Spinner, useToast } from '@chakra-ui/react';
import axios from 'axios';

export default function VoiceInput({ onResult }) {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const mediaRecorder = useRef(null);
  const audioChunks = useRef([]);
  const toast = useToast();

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      
      recorder.ondataavailable = (event) => {
        audioChunks.current.push(event.data);
      };

      recorder.onstop = async () => {
        setIsProcessing(true);
        const blob = new Blob(audioChunks.current, { type: 'audio/wav' });
        audioChunks.current = [];

        try {
          const formData = new FormData();
          formData.append('audio', blob);
          formData.append('language', 'es-CO');

          const response = await axios.post('/api/v1/diagnosis/voice', formData);
          onResult(response.data.transcription);
        } catch (error) {
          toast({ title: 'Error', description: 'No pude procesar el audio', status: 'error' });
        } finally {
          setIsProcessing(false);
        }
      };

      mediaRecorder.current = recorder;
      recorder.start();
      setIsRecording(true);

      // Stop after 30 seconds
      setTimeout(() => {
        if (recorder.state !== 'inactive') {
          recorder.stop();
          setIsRecording(false);
        }
      }, 30000);
    } catch (error) {
      toast({ title: 'Error', description: 'No puedo acceder al micrófono', status: 'error' });
    }
  };

  const stopRecording = () => {
    if (mediaRecorder.current && mediaRecorder.current.state === 'recording') {
      mediaRecorder.current.stop();
      setIsRecording(false);
    }
  };

  return (
    <HStack w="100%" spacing={2} justify="center">
      {isRecording ? (
        <>
          <Spinner color="white" />
          <Text color="white" fontWeight="bold">Escuchando...</Text>
          <Button
            colorScheme="red"
            size="sm"
            onClick={stopRecording}
          >
            Detener
          </Button>
        </>
      ) : isProcessing ? (
        <>
          <Spinner color="white" />
          <Text color="white">Procesando...</Text>
        </>) : (
        <Button
          w="100%"
          size="lg"
          colorScheme="green"
          fontWeight="bold"
          onClick={startRecording}
        >
          🎤 Presiona para hablar
        </Button>
      )}
    </HStack>
  );
}
```

---

## 🔌 FASE 2: WHATSAPP BOT BACKEND (1.5 HORAS)

### Paso 2.1: Crear WhatsApp Service
**Archivo**: `backend/app/services/whatsapp_service.py`

```python
"""
WhatsApp Bot Integration Service
Handles conversational diagnosis via WhatsApp
"""

from fastapi import APIRouter, Request, HTTPException
from twilio.rest import Client
import spacy
import json
import redis
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Initialize Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+12345678900")
twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Load NLP
nlp = spacy.load("es_core_news_sm")

# Redis for session management
redis_client = redis.Redis(host='localhost', port=6379, db=0)

router = APIRouter(prefix="/api/v1/whatsapp", tags=["whatsapp"])

# ============= CONSTANTS =============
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
    """
    Extract symptoms from Colombian Spanish text using NLP
    """
    doc = nlp(text.lower())
    symptoms = []
    
    for token in doc:
        for symptom_key, symptom_name in COMMON_SYMPTOMS_ES.items():
            if symptom_key in token.text:
                symptoms.append(symptom_name)
    
    return list(set(symptoms))  # Remove duplicates

def get_patient_session(phone_number: str) -> dict:
    """Retrieve patient conversation state from Redis"""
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

def save_patient_session(phone_number: str, session: dict):
    """Save patient conversation state to Redis"""
    session_key = f"whatsapp_session:{phone_number}"
    redis_client.setex(
        session_key,
        3600,  # Expire after 1 hour
        json.dumps(session)
    )

def format_diagnosis_message(diagnosis_data: dict) -> str:
    """Format diagnosis result as WhatsApp message"""
    return f"""
💊 *Resultado de tu diagnosis*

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
- "doctor" para telemedicina
"""

def send_whatsapp_message(to_number: str, message: str):
    """Send message via WhatsApp"""
    try:
        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            to=f"whatsapp:{to_number}",
            body=message
        )
        logger.info(f"WhatsApp message sent to {to_number}")
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}")
        raise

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
        from_number = data['messages'][0]['from']
        message_text = data['messages'][0]['text']['body']
        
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
                response_message = "🙋 Entendido, tienes: " + ", ".join(symptoms) + "\n\n¿Cuántos años tienes? (ejemplo: 25)"
            else:
                response_message = "No entendí bien. ¿Qué síntomas tienes?\n\nEjemplos:\n- Dolor de cabeza\n- Fiebre\n- Dolor estomacal"
        
        elif session["step"] == CONVERSATION_STEPS["AGE"]:
            try:
                age = int(message_text.strip())
                session["age"] = age
                session["step"] = CONVERSATION_STEPS["SEVERITY"]
                response_message = f"👤 Edad: {age} años\n\n¿Qué gravedad tiene? (1=leve, 10=muy grave)"
            except ValueError:
                response_message = "Por favor, envía un número (ejemplo: 25)"
        
        elif session["step"] == CONVERSATION_STEPS["SEVERITY"]:
            try:
                severity = int(message_text.strip())
                severity = max(1, min(10, severity))  # Clamp 1-10
                session["severity"] = severity
                session["step"] = CONVERSATION_STEPS["RESULT"]
                
                # Call ML prediction
                prediction_service = PredictionService()
                prediction = await prediction_service.make_prediction(
                    model_name="Random Forest",
                    input_data={
                        "age": session["age"],
                        "symptoms": session["symptoms"],
                        "severity": severity
                    }
                )
                
                # Format and send result
                response_message = format_diagnosis_message(prediction)
            except ValueError:
                response_message = "Por favor, envía un número del 1 al 10"
        
        # Save updated session
        save_patient_session(from_number, session)
        
        # Send response
        send_whatsapp_message(from_number, response_message)
        
        return {"status": "success"}
    
    except Exception as e:
        logger.error(f"Error processing WhatsApp webhook: {e}")
        send_whatsapp_message(from_number, "❌ Ocurrió un error. Por favor intenta de nuevo.")
        return {"status": "error", "message": str(e)}

@router.get("/status")
async def whatsapp_status():
    """Health check for WhatsApp integration"""
    return {
        "status": "active",
        "service": "WhatsApp Bot",
        "timestamp": datetime.now().isoformat()
    }
```

### Paso 2.2: Agregar a main.py
**Archivo**: `backend/main.py` (agregar al inicio)

```python
from app.services.whatsapp_service import router as whatsapp_router

# Include WhatsApp router
app.include_router(whatsapp_router)
```

### Paso 2.3: Actualizar requirements.txt
```
twilio==9.0.0
spacy==3.7.2
redis==5.0.0
```

---

## 🎤 FASE 3: VOICE INPUT (1.5 HORAS)

### Paso 3.1: Crear Voice Service Backend
**Archivo**: `backend/app/services/voice_service.py`

```python
"""
Voice Input Service
Handles audio transcription and text-to-speech responses
"""

from fastapi import File, UploadFile
from google.cloud import speech_v1, texttospeech_v1
import io
import base64
import logging

logger = logging.getLogger(__name__)

class VoiceService:
    def __init__(self):
        self.speech_client = speech_v1.SpeechClient()
        self.tts_client = texttospeech_v1.TextToSpeechClient()
    
    async def transcribe_audio(self, audio_file: UploadFile) -> str:
        """
        Transcribe audio to text using Google Cloud Speech-to-Text
        Optimized for Colombian Spanish
        """
        try:
            content = await audio_file.read()
            
            config = speech_v1.RecognitionConfig(
                encoding=speech_v1.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code="es-CO",  # Colombian Spanish
                enable_automatic_punctuation=True,
                model="latest_long",
            )
            
            audio = speech_v1.RecognitionAudio(content=content)
            response = self.speech_client.recognize(config=config, audio=audio)
            
            if response.results:
                transcript = response.results[0].alternatives[0].transcript
                logger.info(f"Transcribed: {transcript}")
                return transcript
            
            return ""
        
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            raise
    
    async def text_to_speech(self, text: str, language: str = "es-CO") -> bytes:
        """
        Convert text to speech in Colombian Spanish
        """
        try:
            synthesis_input = texttospeech_v1.SynthesisInput(text=text)
            
            voice = texttospeech_v1.VoiceSelectionParams(
                language_code=language,
                name="es-CO-Neural2-A",  # Colombian Spanish voice
                ssml_gender=texttospeech_v1.SsmlVoiceGender.FEMALE,
            )
            
            audio_config = texttospeech_v1.AudioConfig(
                audio_encoding=texttospeech_v1.AudioEncoding.MP3,
                speaking_rate=0.9,  # Slightly slower for clarity
            )
            
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )
            
            return response.audio_content
        
        except Exception as e:
            logger.error(f"TTS error: {e}")
            raise

# Endpoint in main.py or predictions router
voice_service = VoiceService()

@app.post("/api/v1/diagnosis/voice")
async def voice_diagnosis(audio: UploadFile = File(...)):
    """
    Process voice input:
    1. Transcribe to text
    2. Extract symptoms
    3. Make prediction
    4. Convert response to speech
    """
    try:
        # Transcribe
        transcription = await voice_service.transcribe_audio(audio)
        
        # Extract symptoms (reuse NLP)
        symptoms = extract_symptoms_from_text(transcription)
        
        # Basic age extraction from speech (can be improved)
        words = transcription.split()
        age = 30  # Default
        for word in words:
            if word.isdigit() and 1 < int(word) < 120:
                age = int(word)
                break
        
        # Get severity (if mentioned)
        severity = 5  # Default
        for i, word in enumerate(words):
            if word.isdigit() and 1 <= int(word) <= 10:
                severity = int(word)
        
        # Make prediction
        prediction_service = PredictionService()
        prediction = await prediction_service.make_prediction(
            model_name="Random Forest",
            input_data={
                "age": age,
                "symptoms": symptoms,
                "severity": severity
            }
        )
        
        # Generate spoken response
        response_text = f"Según lo que dijiste, podría ser {prediction['diagnosis']}. " \
                       f"Con una confianza de {int(prediction['confidence'] * 100)} por ciento. " \
                       f"Te recomiendo descansar y beber agua."
        
        audio_response = await voice_service.text_to_speech(response_text)
        
        # Return as base64 for frontend
        return {
            "transcription": transcription,
            "diagnosis": prediction,
            "audio_response": base64.b64encode(audio_response).decode(),
            "response_text": response_text
        }
    
    except Exception as e:
        logger.error(f"Voice diagnosis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 💬 FASE 4: SMS FALLBACK (1 HORA)

### Paso 4.1: Crear SMS Service
**Archivo**: `backend/app/services/sms_service.py`

```python
"""
SMS Service for patients without data connection
Uses Twilio SMS API
"""

from twilio.rest import Client
import redis
import json
from datetime import datetime

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "+12345678900")
twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

redis_client = redis.Redis(host='localhost', port=6379, db=1)  # Different DB for SMS

class SMSService:
    STATES = {
        "START": "start",
        "SYMPTOMS": "symptoms",
        "AGE": "age",
        "SEVERITY": "severity",
        "RESULT": "result"
    }
    
    @staticmethod
    def get_session(phone: str) -> dict:
        key = f"sms_session:{phone}"
        data = redis_client.get(key)
        return json.loads(data) if data else {
            "step": "start",
            "phone": phone,
            "symptoms": [],
            "age": None,
            "severity": None
        }
    
    @staticmethod
    def save_session(phone: str, session: dict):
        redis_client.setex(f"sms_session:{phone}", 3600, json.dumps(session))
    
    @staticmethod
    def send_sms(to_phone: str, message: str):
        twilio_client.messages.create(
            from_=TWILIO_PHONE_NUMBER,
            to=to_phone,
            body=message
        )
    
    async def process_sms(self, from_phone: str, message_text: str):
        """Process incoming SMS and respond with diagnosis"""
        session = self.get_session(from_phone)
        
        if session["step"] == "start":
            # First message: ask about symptoms
            session["step"] = "symptoms"
            response = "Hola! Escribe tus síntomas. Ej: dolor cabeza, fiebre, tos"
        
        elif session["step"] == "symptoms":
            session["symptoms"] = message_text
            session["step"] = "age"
            response = "¿Cuántos años? (ej: 25)"
        
        elif session["step"] == "age":
            session["age"] = int(message_text) or 30
            session["step"] = "severity"
            response = "Severidad 1-10? (ej: 7)"
        
        elif session["step"] == "severity":
            severity = int(message_text) or 5
            
            # Get prediction
            prediction_service = PredictionService()
            prediction = await prediction_service.make_prediction(
                model_name="Random Forest",
                input_data={
                    "age": session["age"],
                    "symptoms": session["symptoms"].split(","),
                    "severity": severity
                }
            )
            
            response = f"Resultado: {prediction['diagnosis']} ({int(prediction['confidence']*100)}%)\n" \
                      f"Descansa, toma agua. Si empeora, ve a clínica."
            session["step"] = "result"
        
        self.save_session(from_phone, session)
        self.send_sms(from_phone, response)
        
        return response

# Webhook endpoint in main.py
@app.post("/api/v1/sms/webhook")
async def sms_webhook(request: Request):
    data = await request.json()
    from_phone = data['From']
    message = data['Body']
    
    sms_service = SMSService()
    await sms_service.process_sms(from_phone, message)
    
    return {"status": "ok"}
```

---

## ✅ FASE 5: TESTING + DEMO PREP (30 MIN)

### Paso 5.1: Verificar Flujos
```bash
# 1. Test Frontend
cd frontend
npm run dev
# Visita http://localhost:5173

# 2. Test Backend
cd ..
python -m pytest tests/

# 3. Test WhatsApp (needs Twilio setup)
# Create test webhook locally with ngrok:
# ngrok http 8000
# Update Twilio webhook URL to: https://your-ngrok-url/api/v1/whatsapp/webhook

# 4. Test Voice
# Record audio file and test endpoint
curl -F "audio=@test_audio.wav" http://localhost:8000/api/v1/diagnosis/voice
```

### Paso 5.2: Crear QR para WhatsApp Demo
```python
# script to generate WhatsApp QR
import qrcode

whatsapp_url = "https://wa.me/{TWILIO_PHONE_NUMBER}?text=MR%20help"
qr = qrcode.make(whatsapp_url)
qr.save("whatsapp_demo_qr.png")
print("✅ QR code created: whatsapp_demo_qr.png")
```

---

## 📋 CHECKLIST FINAL

```
FASE 1: FRONTEND REACT
☐ ChatbotInterface.jsx creado
☐ ResultsPage.jsx creado
☐ VoiceInput.jsx creado
☐ App.jsx actualizado
☐ Styling (Chakra UI) funciona

FASE 2: WHATSAPP BOT
☐ WhatsApp Service creado
☐ Twilio API credentials configuradas
☐ Redis setup completo
☐ spaCy modelo descargado
☐ Webhook endpoint registrado

FASE 3: VOICE INPUT
☐ VoiceService backend
☐ Google Cloud Speech-to-Text configurado
☐ Google Cloud Text-to-Speech configurado
☐ Frontend audio recorder functional
☐ Test audio transcription OK

FASE 4: SMS FALLBACK
☐ SMS Service implementado
☐ Twilio SMS credentials
☐ Redis DB 2 para SMS sessions
☐ SMS webhook endpoint
☐ Test SMS flow OK

FASE 5: DEMO PREP
☐ Todas las features funcionan
☐ QR para WhatsApp generado
☐ Voice demo recording
☐ Frontend test en localhost:5173
☐ Backend test en localhost:8000
```

---

## 🎤 PITCH EN HACKATHON

```
"Mr.DoctorIA: IA que diagnostica DONDE VIVA LA GENTE

✅ WhatsApp Bot (95% de colombianos usan)
✅ Voice Input (para analfabetos y mayores)
✅ SMS Fallback (sin internet, zonas rurales)
✅ UI Simple (5 botones, entiende cualquiera)

DEMO EN VIVO:
[Escanea QR] → Envía 'Hola' a WhatsApp
[Bot responde] → Inicia diagnosis en chat

[Presiona micrófono] → Habla síntomas
[AI entiende] → Transcribe y diagnostica

IMPACTO:
10 millones colombianos sin acceso médico fácil.
Nosotros: diagnosis 24/7 donde sea, como sea."

Jurado: 🤯 AWARD MATERIAL
```

---

## ⏰ TIMELINE EXACTO

```
AHORA: Iniciar FASE 1 (Frontend)
├─ 0:00 - 2:30h: Frontend React (ChatbotInterface + Voice component)
├─ 2:30 - 4:00h: WhatsApp Bot backend (servicios + webhook)
├─ 4:00 - 5:30h: Voice + SMS (services completos)
├─ 5:30 - 6:00h: Testing + demo prep
└─ 6:00h: ✅ LISTO PARA HACKATHON
```

**¿Empezamos? 🚀**

