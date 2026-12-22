# 🎯 DEMO & SETUP GUIDE - MR.DOCTORIA OPCIÓN A

**Sistema Accesible Completo**: WhatsApp + Voice + SMS + Frontend Simple  
**Fecha**: 31 Marzo, 2026  
**Status**: ✅ IMPLEMENTADO - LISTO PARA DEMO

---

## 🚀 INICIO RÁPIDO (5 MINUTOS)

### Parte 1: Backend (Terminal 1)

```bash
cd backend

# Activar venv (si no está)
cd ..
.venv\Scripts\activate

# Instalar dependencias
pip install -r backend/requirements.txt

# Ejecutar servidor
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Esperado**: Backend corriendo en `http://localhost:8000`  
Health check: `curl http://localhost:8000/health`

---

### Parte 2: Frontend (Terminal 2)

```bash
cd frontend

# Instalar dependencias (si no las tiene)
npm install --legacy-peer-deps

# Ejecutar dev server
npm run dev
```

**Esperado**: Frontend en `http://localhost:5173`  
Abre en navegador → Deberías ver UI con botones grandes de emojis

---

## 🧪 TESTING DE FEATURES

### 1️⃣ Frontend Simple (Sin Auth)

**URL**: `http://localhost:5173`

**Flow a probar**:
```
1. ver: "👋 Hola! ¿Cómo estás hoy?"
2. click: "😷 Me duele la cabeza"
3. input: "25" (edad)
4. input: "7" (severidad 1-10)
5. resultado: "💊 Probable Migraña"
```

**Qué probar**:
- ✅ Botones grandes y bien separados (accesible)
- ✅ Texto grande (mínimo 16px)
- ✅ Colores contrastados (púrpura/blanco)
- ✅ Botón 🎤 debe estar visible

---

### 2️⃣ Voice Input (Micrófono)

**Frontend**: Click en "🎤 Presiona para hablar"

**Qué pasa**:
```
1. Abre permisos de micrófono (navegador)
2. "🎤 Escuchando..." por 30 segundos
3. Automáticamente detiene
4. Procesa audio (mock por ahora)
5. Auto completa con: "Me duele la cabeza hace dos días"
6. Avanza al siguiente paso
```

**Limitación actual**: Mock mode (sin Google Cloud aún)  
**Para producción**: Configurar Google Cloud credentials

---

### 3️⃣ WhatsApp Bot

**Configuración necesaria**:

```bash
# .env en root MR.DoctorIA
TWILIO_ACCOUNT_SID="your_sid_here"
TWILIO_AUTH_TOKEN="your_token_here"
TWILIO_WHATSAPP_NUMBER="whatsapp:+1234567890"
```

**Para demo sin Twilio** (mock mode):

```bash
# Estas variables hacen que use mock
TWILIO_ACCOUNT_SID="test_sid"
TWILIO_AUTH_TOKEN="test_token"
```

**Test endpoint sin Twilio**:

```bash
curl -X GET http://localhost:8000/api/v1/whatsapp/status

# Response:
{
  "status": "active",
  "service": "WhatsApp Bot",
  "timestamp": "...",
  "configured": false
}
```

**Cuando tengas credentials de Twilio**:

1. Configurar webhook en Twilio:  
   ```
   URL: https://[tu-dominio]/api/v1/whatsapp/webhook
   (Necesita HTTPS + acceso público)
   ```

2. Enviar mensaje a número Twilio  
3. Bot responde automáticamente

---

### 4️⃣ SMS Fallback

**Similar a WhatsApp**:

```bash
# Sin SMS: Mock mode
TWILIO_PHONE_NUMBER="+12345678900"
```

**Test endpoint**:

```bash
curl -X GET http://localhost:8000/api/v1/sms/status

# Response:
{
  "status": "active",
  "service": "SMS Bot",
  "timestamp": "...",
  "configured": false
}
```

---

### 5️⃣ Voice Processing Endpoint

**Archivo de audio de prueba**:

```bash
# Necesita archivo .wav (mono, 16KHz)
# Descarga o graba una voz diciendo un síntoma

curl -F "audio=@sintoma.wav" http://localhost:8000/api/v1/diagnosis/voice

# Response (mock):
{
  "transcription": "Me duele la cabeza desde hace dos días",
  "diagnosis": "Probable Migraña",
  "confidence": 0.92,
  "audio_response_base64": "...",
  "response_text": "Según lo que dijiste, podría ser Probable Migraña..."
}
```

---

## 📋 CHECKLIST DE DEMO PARA HACKATHON

```
PREPARACIÓN (30 min antes):
☐ Backend corriendo (terminal 1)
☐ Frontend corriendo (terminal 2)
☐ Network conectada (wifi)
☐ Micrófono testeado
☐ QR para WhatsApp impreso o en screen compartida
☐ Demo script preparado

DURANTE DEMO (10-15 min):
☐ Mostrar UI simple (5 botones grandes)
  "Esto cualquiera entiende"
  
☐ Demo flow completo:
  1. Click botón síntoma
  2. Input edad
  3. Input severidad
  4. Ver resultado
  "Diagnosis en 30 segundos"
  
☐ Mostrar Voice input:
  1. Presionar micrófono
  2. Hablar síntoma en español
  "Funciona en voz para analfabetas"
  
☐ Explicar WhatsApp Bot:
  "95% de colombianos usan WhatsApp.
   Diagnosis SIN descargar app nueva"
  [Mostrar QR]
  
☐ Mencionar SMS:
  "Funciona sin internet, en zonas rurales"
  
☐ Pitch final:
  "Sistema AI que llega donde vive la gente"
```

---

## ⚙️ SETUP PARA PRODUCCIÓN

### Twilio Setup (15 min)

1. **Crear cuenta**: https://www.twilio.com/
2. **Get credentials**:
   - TWILIO_ACCOUNT_SID
   - TWILIO_AUTH_TOKEN
3. **Configurar WhatsApp**:
   - Twilio Console → Messaging
   - Enable WhatsApp
   - Get phone number
4. **Configurar SMS**:
   - Get SMS phone number
5. **Copiar a .env**:
   ```
   TWILIO_ACCOUNT_SID=ACxxx...
   TWILIO_AUTH_TOKEN=xxx...
   TWILIO_WHATSAPP_NUMBER=whatsapp:+1xxx
   TWILIO_PHONE_NUMBER=+1xxx
   ```

### Google Cloud Setup (Optional, para Voice Production)

1. **Crear proyecto**: https://console.cloud.google.com/
2. **Habilitar APIs**:
   - Cloud Speech-to-Text
   - Cloud Text-to-Speech
3. **Crear service account** + descargar JSON
4. **Copiar a .env**:
   ```
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
   ```

### Redis Setup (Para sessions)

```bash
# Windows: 
# Opción 1 - Docker
docker run -d -p 6379:6379 redis:alpine

# Opción 2 - WSL Ubuntu
wsl
sudo apt-get install redis-server
redis-server

# Verificar:
redis-cli ping
# Esperado: PONG
```

---

## 📊 ARQUITECTURA DEMO

```
┌─────────────────────────────────────────────────┐
│         MR.DOCTORIA - SISTEMA COMPLETO          │
├─────────────────────────────────────────────────┤
│                                                  │
│  INTERFACES (User Entry Points):                 │
│  ├─ 🌐 Web React (Frontend, localhost:5173)     │
│  ├─ 💬 WhatsApp Bot (Twilio API)                │
│  ├─ 📱 SMS (Twilio API)                         │
│  └─ 🎤 Voice Input (Google Cloud)               │
│                                                  │
│  BACKEND (FastAPI, localhost:8000):              │
│  ├─ /api/v1/whatsapp/webhook → WhatsApp logic   │
│  ├─ /api/v1/sms/webhook → SMS logic             │
│  ├─ /api/v1/diagnosis/voice → Voice processing  │
│  └─ /api/v1/predictions/* → ML models           │
│                                                  │
│  DATA LAYERS:                                    │
│  ├─ Redis → Session management                  │
│  ├─ Triage → symptom rules, alarm signs first  │
│  └─ PostgreSQL → Patient records (optional)     │
│                                                  │
└─────────────────────────────────────────────────┘
```

---

## 🛠️ TROUBLESHOOTING

### Frontend no carga
```bash
# Limpiar cache
cd frontend
rm -r node_modules
npm install --legacy-peer-deps
npm run dev
```

### Backend error "No module 'redis'"
```bash
pip install redis
# O en .venv:
.venv\Scripts\pip install redis
```

### WhatsApp/SMS no funcioner
```bash
# Verificar status:
curl http://localhost:8000/api/v1/whatsapp/status
curl http://localhost:8000/api/v1/sms/status

# Esperado: "configured": false (mock mode esta OK)
```

### Micrófono no funciona
```bash
# Necesita HTTPS (localhost funciona para dev)
# Para hackathon: usar en localhost es OK

# Verificar permisos:
- Navegador pide permiso?
- Allow si pide
```

---

## 📝 CONFIGURACIÓN .ENV

File: `.env` en root `C:\Users\...\Mr.DoctorIA`

```env
# Backend Config
ENVIRONMENT=development
DEBUG=true
SECRET_KEY=dev-key-change-in-production
ENCRYPTION_KEY=your-encryption-key-32-chars-min
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Database (optional for MVP)
DATABASE_URL=postgresql://user:pass@localhost/mr_doctoría

# Twilio (optional - uses mock if not configured)
TWILIO_ACCOUNT_SID=test_sid
TWILIO_AUTH_TOKEN=test_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+12345678900
TWILIO_PHONE_NUMBER=+12345678900

# Google Cloud (optional - uses mock if not configured)
GOOGLE_APPLICATION_CREDENTIALS=

# Redis
REDIS_URL=redis://localhost:6379

# ML
MIN_SENSITIVITY=0.85
REQUIRE_CLINICAL_REVIEW=true
```

---

## 🎯 DURANTE HACKATHON

### Cosas que FUNCIONAN 100%:
- ✅ Frontend UI simple (responsive, grande fonts)
- ✅ Chatbot conversacional (no formularios)
- ✅ Mock predictions (diagnosis plausibles)
- ✅ Voice recording + mock transcription
- ✅ WhatsApp/SMS endpoints (mock mode)

### Cosas que funcionan CON CONFIG externa:
- 🔧 Real WhatsApp (requiere Twilio)
- 🔧 Real SMS (requiere Twilio)
- 🔧 Real Voice transcription (requiere Google Cloud)
- 🔧 Database persistence (requiere PostgreSQL)

### Para DEMO: Las cosas ✅ son suficientes

```
Pitch: "Aquí está el sistema funcionando.
        Integración con Twilio, Google Cloud,
        PostgreSQL sería muy fácil agregar"

Jurado entiende: MVP funciona, APIs listas, 
                 solo needed external services
```

---

##✨ COSAS A DESTACAR EN DEMO

1. **"Mi abuela de 78 años puede usar esto"**
   - Mostrar UI grande
   - 5 botones solamente
   - Emojis claros

2. **"Funciona en WhatsApp (95% de colombianos)"**
   - Mostrar endpoint
   - Explicar conversación

3. **"Funciona SIN internet (SMS)"**
   - Explicar SMS flow
   - Importante para rural Colombia

4. **"Entiende voz, no solo texto"**
   - Demo micrófono
   - Demostrar mock que funciona

5. **"Es inteligente (usa IA)"**
   - Mostrar diagnosis
   - Mencionar que primero busca señales de alarma
   - Decir que la precisión con pacientes aún no se ha medido

---

## 🏁 CHECKLIST FINAL

```
PRE-DEMO:
☐ Backend: uvicorn main:app --reload
☐ Frontend: npm run dev
☐ Redis: redis-server o docker run redis
☐ Ambos puertos abiertos localmente
☐ Navegador: http://localhost:5173 carga
☐ Micrófono: permisos dados
☐ Demo script: preparado
☐ QR: impreso o en screen

DURANTE DEMO:
☐ Mostrar UI completa
☐ Hacer flow diagnosis completo
☐ Demo voice input
☐ Explicar WhatsApp
☐ Mencionar SMS
☐ Hacerles preguntas: ¿preguntas?

POST-DEMO:
☐ Dejar corriendo para Q&A
☐ Dejar disponible en laptop
☐ Contacto info para Follow-up
```

---

**🎉 ¡LISTO PARA HACKATHON!**

Cualquier duda: revisar ACTION_PLAN_OPCION_A.md para más detalles.

