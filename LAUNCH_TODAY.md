# 🚀 LAUNCH TODAY - SIMPLE STEPS

**Objetivo**: Tener el sistema corriendo y probado en 15 minutos  
**Resultado**: Listo para demo en hackathon

---

## ⏱️ TIMELINE: 15 MINUTOS

```
0:00  - 2:00  Instalar dependencias backend
2:00  - 4:00  Instalar dependencias frontend
4:00  - 8:00  Ejecutar ambos servidores
8:00  - 12:00 Probar sistema (flow completo)
12:00 - 15:00 Generar QR + Verificar todo
```

---

## 🔧 PASO 1: BACKEND (2 MINUTOS)

**Terminal 1 - Abre PowerShell en Tu Carpeta del Proyecto**

```powershell
# Activar venv
.venv\Scripts\Activate
# Resultado: (.venv) al inicio de línea

# Ir a backend
cd backend

# Instalar dependencias NUEVAS
pip install -r requirements.txt

# Espera a que termine... ☕
```

**Resultado esperado**:
```
Successfully installed twilio-8.10.0 redis-5.0.0 ...
```

---

## 🔧 PASO 2: FRONTEND (2 MINUTOS)

**Terminal 2 - Abre OTRA PowerShell en tu proyecto**

```powershell
# NO actives venv aquí (node usa npm, no python)
# Solo vete a frontend

cd frontend

# Instalar con legacy flag
npm install --legacy-peer-deps

# Espera a que termine...
```

**Resultado esperado**:
```
added XX packages
```

---

## 🚀 PASO 3: EJECUTAR BACKEND (30 SEGUNDOS)

**Terminal 1** (donde instalaste backend):

```powershell
# Ya estás en C:\...\backend con .venv activado

# Iniciar servidor
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Resultado esperado** (verás esto en terminal):
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

✅ **BACKEND CORRIENDO**

---

## 🚀 PASO 4: EJECUTAR FRONTEND (30 SEGUNDOS)

**Terminal 2** (donde instalaste frontend):

```powershell
# Ya estás en C:\...\frontend

# Iniciar dev server
npm run dev
```

**Resultado esperado** (verás):
```
  VITE v5.0.x  ready in 500 ms

  ➜  Local:   http://localhost:5173/
```

✅ **FRONTEND CORRIENDO**

---

## 🧪 PASO 5: PROBAR SISTEMA (4 MINUTOS)

### 5A: Abre Navegador

```
URL: http://localhost:5173
```

### 5B: Haz Flow Completo

```
1. Pantalla inicial aparece con 4 botones de emoji
   → "¿Cómo estás hoy?" debería decir

2. Click en: 😷 Me duele
   → Página 2: "¿Cuántos años tienes?"
   
3. Type: 25
   → Página 3: "¿Qué tan severo? (1-10)"
   
4. Type: 7
   → RESULTADO PAGE:
      💊 Probable Migraña
      [Explicación] [Acciones] [Advertencias] [Botones]
      
5. Click: "Nuevo análisis"
   → Vuelve a inicio
```

**Si todo funciona**: ✅ Sistema OK

**Si hay error**: Mira la consola del navegador (F12)

---

## 🎤 PASO 6: PROBAR VOZ (1 MINUTO)

**Vuelta a http://localhost:5173**:

```
1. Click en: 😷 Me duele
2. Click en: 🎤 Presiona para hablar
3. Navegador pide permiso → Click "Allow"
4. Dice en la terminal: "🎤 Escuchando..."
5. Di algo: "Me duele la cabeza"
6. Automático detiene a 30 segundos
7. Campo se auto-completa: "Me duele la cabeza hace dos días"
8. Continúa flow normal
```

**Si funciona**: ✅ Voice OK (mock mode)

---

## 📱 PASO 7: GENERAR QR (2 MINUTOS)

**Create file**: `qr_test.py` en root de tu proyecto

```python
import qrcode

# Aquí irá tu número Twilio cuando lo tengas
# Por ahora: número de demostración
WHATSAPP_NUMBER = "1234567890"  # Sin +, sin espacios

# Generar QR
qr = qrcode.QRCode(version=1, box_size=10, border=2)
qr.add_data(f"https://wa.me/{WHATSAPP_NUMBER}")
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("whatsapp_qr_demo.png")

print("✓ QR generado: whatsapp_qr_demo.png")
```

**Ejecutar**:
```powershell
python qr_test.py
# Genera: whatsapp_qr_demo.png en tu carpeta root
```

✅ **QR LISTO PARA IMPRIMIR**

---

## ✅ CHECKLIST FINAL

```
☑ Backend corriendo (terminal 1)
☑ Frontend corriendo (terminal 2)
☑ UI carga en http://localhost:5173
☑ Flow completo funciona (chatbot)
☑ Voice input funciona (micrófono)
☑ QR generado (whatsapp_qr_demo.png)
☑ Sin errores en consola del navegador
☑ Sin errores en terminal backend
```

**Si todos checkmarks están ✅**: 

# ¡ESTÁS LISTO PARA EL HACKATHON! 🎉

---

## 📋 QUICK REFERENCE PARA DEMO

**Si algo falla durante demo**:

```
✗ Frontend won't load:
  → Abre http://localhost:5173 en navegador limpio
  → Ctrl+Shift+Del → Clear cache + cookies
  → Reload

✗ Voice no graба:
  → Click "Allow" si pide permisos
  → Check que speakers.estén mutedos
  → Demo con mock transcription (ya funciona)

✗ Backend error:
  → Check terminal 1, verifica error message
  → Si es puerto ocupado: netstat -ano | findstr 8000
  → Mata proceso: taskkill /PID xxxxx /F
  → Reinicia con: uvicorn main:app --port 9000

✗ Micrófono no funciona:
  → OK para demo (mock funciona igual)
  → Explica: "Voice processing está programado, 
     en demo usamos mock para garantizar que funciona"
```

---

## 🎯 MOMENTO DE DEMOSTRACIÓN

**Cuando hagas la demo**:

1. **Abre los dos terminales** (deja visible para jurados)
2. **Abre navegador** a http://localhost:5173
3. **Haz el flow** lentamente (30 segundos)
4. **Explica mientras lo haces**:
   - "Five buttons, simple UI"
   - "Age, severity, returns diagnosis in 30 seconds"
   - "Try voice"
   - "Click microphone, say a symptom"
5. **Muestra el QR**: "Scan this for WhatsApp bot"
6. **Explica el resto**: SMS, HIPAA, etc.

---

## 📱 DURANTE HACKATHON

### USB backup:
```
Copia TODO el Mr.DoctorIA folder a USB:
- backend/
- frontend/
- documentation files
- qr_generator.py
- requirements backups

Si tu laptop falla, puedes usar laptop de colega
```

### Tiempos de carga:
```
Backend: ~3 segundos para startup
Frontend: ~2 segundos para cargar
Diagnosis: ~0.5 segundos
```

### Botones para recordar
```
🎤 = Voice input
😷 = Start diagnosis
💊 = Result diagnosis
[Nuevo análisis] = Reset chat
```

---

## 🆘 CONTACTO

Si algo no funciona:
1. Check DEMO_SETUP.md (troubleshooting section)
2. Check READY_FOR_HACKATHON.md (qa section)
3. Review error messages en terminal

---

## 🎉 TIMELINE FINAL

```
AHORA  → 15 min: Instala + prueba + QR
ANTES DE DEMO (1 hora):
  └─ Abre sistema de nuevo
  └─ Corre TESTING_COMMANDS.bat
  └─ Verifica que todo funcione
  └─ Lee DEMO_SCRIPT.md una última vez
  
DEMO  → Sigue script, sé confiado, ¡gana!
```

---

## ✨ FINAL

**You have the system. You have the script. You have the QR.**

**Go launch it. Go win.** 🚀

---

**Questions?** Revisa:
- `DEMO_SETUP.md` - Setup guide
- `DEMO_SCRIPT.md` - Presentation script  
- `READY_FOR_HACKATHON.md` - Complete checklist

**Video help?** Todos los pasos están en este archivo.

**Time check**: 15 minutos desde ahora, estarás listo.

Go! 💪

