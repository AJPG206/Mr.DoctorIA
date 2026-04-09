# 📱 QR GENERATOR PARA WHATSAPP DEMO

** Importante para hackathon**: Necesitas un QR para que jurados o demo pueblque prueben WhatsApp en vivo

---

## 🎯 Opción 1: Generar QR Rápido (5 min)

### Usando Python

```python
# Instalar:
pip install qrcode[pil] pillow

# Run script:
# Crea file: qr_generator.py en root del proyecto

import qrcode

# Este es el WhatsApp de "Mr.DoctorIA Demo Bot"
# Reemplaza con tu número Twilio cuando tengas
WHATSAPP_DEMO_NUMBER = "+1234567890"  # Tu número Twilio

# Generar QR
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_L,
    box_size=10,
    border=2,
)

# Format: https://wa.me/{NUMBER}
# Cuando escanean → abre WhatsApp con tu número
wa_url = f"https://wa.me/{WHATSAPP_DEMO_NUMBER.replace('+', '')}"
qr.add_data(wa_url)
qr.make(fit=True)
img = qr.make_image(fill_color="black", back_color="white")
img.save("whatsapp_qr.png")

print(f"✓ QR generado: whatsapp_qr.png")
print(f"Link: {wa_url}")
```

**Ejecutar**:
```bash
python qr_generator.py
# Genera: whatsapp_qr.png
```

---

## 🎯 Opción 2: Generar QR Online (2 min)

1. Ir a: https://www.qr-code-generator.com/
2. Code type: URL
3. Content: 
   ```
   https://wa.me/1234567890
   ```
   (reemplaza con tu número Twilio)
4. Design: Keep simple (blanco/negro)
5. Download PNG
6. Rename: `whatsapp_qr.png`

---

## 🎯 Opción 3: Usar Twilio QR (Si tienes cuenta)

Si ya tienes Twilio configurado:

```
1. Twilio Console → Messaging → WhatsApp
2. Manage templates
3. Find "Display QR Code" option
4. Descargar imagen
5. Print o mostrar en screen
```

---

## 📋 CÓMO USAR EN DEMO

### Setup 1: Imprimir QR

```
1. Tener whatsapp_qr.png
2. PrintEr a 4x4 inches (standard)
3. Llevar printed copy a hackathon
4. Mostrar al jurado durante demo:
   "Scan this. Message us. Get diagnosis."
```

### Setup 2: QR en Pantalla

```
1. Abrir whatsapp_qr.png en folder
2. Durante demo: 
   - Mostrar laptop mi pantalla
   - "Este es el QR"
   - Explicar: "En producción, esto estaría en clínica, farmacia, poster"
3. Jurado escanea con celular
4. Abre WhatsApp → Envía "start"
5. Recibe: "¿Síntomas?" (aunque sea mock)
```

### Setup 3: Screen Demo

```
1. Mostrar QR en PowerPoint slide
2. Decir: "Este QR es acceso a WhatsApp bot"
3. Explicar flow: Scan → Message → Diagnosis
4. No necesita en vivo (mock es OK)
```

---

## 🔑 PARÁMETROS DEL QR

**Standard WhatsApp QR format**:
```
https://wa.me/{COUNTRY_CODE}{NUMBER}
```

**Ejemplos**:
```
Colombia: https://wa.me/573001234567
USA: https://wa.me/12015551234
España: https://wa.me/34612345678
```

**Nuestro ejemplo para demo**:
```
https://wa.me/1234567890
```

---

## ✨ CUANDO TENGAS TWILIO

1. **Get Your Number**:
   - Twilio Console → Phone Numbers → Active Numbers
   - Copy number (format: +1-206-555-0100)

2. **Generate QR with actual number**:
   ```python
   # Actualizar script:
   WHATSAPP_DEMO_NUMBER = "+12065550100"  # Tu número real
   # Run: python qr_generator.py
   ```

3. **Configure Webhook**:
   - Twilio Console → WhatsApp
   - Set webhook URL: `https://[tu-dominio]/api/v1/whatsapp/webhook`
   - On message: Send to your app

4. **Test in production**:
   - Scan QR
   - Send "start"
   - Recibe response desde Mr.DoctorIA backend

---

## 🎯 DEMO SCRIPT CON QR

**Durante hackathon**:

```
[Hold up printed QR or show on screen]

"This QR connects to our WhatsApp bot.

Real patient uses WhatsApp (already open on their phone).
Scans this. 
Messages 'start'.
Gets diagnosis.

No app. No new account. Just SMS-like messaging.

Let me show you the conversation flow..."

[Explicar flow sin hacer live request]

"When Twilio is configured, this is fully automated.
For now: We're in development. But the mechanic is solid."
```

---

## 📸 FINAL TIPS

1. **Print quality**: Use 300+ DPI printer
2. **Size**: Minimum 2x2 inches (smartphone can scan from 3 feet away)
3. **Color**: Black on white (highest contrast for QR readers)
4. **Test**: Scan with your OWN phone BEFORE demo
5. **Backup**: Have QR on both printed paper AND on screen

---

## 🛠️ TROUBLESHOOTING

### QR won't scan
```
✗ Reason: Too small or low contrast
✓ Fix: Print larger, ensure pure black/white
```

### Links to wrong number
```
✗ Reason: Copied wrong number
✓ Fix: Double-check format: +[country][number]
       Example: +12065550100 (no spaces, no dashes)
```

### Can't generate QR (Python error)
```
✗ Error: ModuleNotFoundError
✓ Fix: pip install qrcode[pil] pillow
```

---

## 📝 SCRIPT PARA JURADOS

**Show QR and say**:

```
"This is a WhatsApp bot. 

When you scan and message:
- It understands Spanish
- Asks your age and symptoms  
- Returns diagnosis
- Links to nearest clinic

For Colombia's healthcare:
- No app required (WhatsApp already exists)
- Offline-first SMS option available
- Voice input for low-literacy users

This is the future of healthcare access in emergent markets."
```

---

✨ **You're ready! Let's print that QR and go win!** 🏆

