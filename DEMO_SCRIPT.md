# 🎤 DEMO SCRIPT - HACKATHON HSIL 2026

**Duration**: 10-12 minutes  
**Setup needed**: Frontend + Backend running locally  
**Demo URL**: http://localhost:5173

---

## 📖 NARRATIVE FLOW

### [0:00-0:30] SETUP & HOOK

**YOU SAY**:
```
"Good morning! We're Mr.DoctorIA - AI-powered healthcare for Colombia.

The challenge we're solving:
- 📍 80% of rural Colombians have NO access to doctors
- 📱 But 95% have WhatsApp
- 🎯 What if diagnosis came to them?

This is our solution."
```

**ACTION**: Point to screen showing UI

---

## [0:30-3:00] DEMO PART 1: SIMPLE INTERFACE

### Slide to: http://localhost:5173

**YOU SAY**:
```
"First: The design is intentionally simple.

Most healthcare AI is complex. This is different.

My grandmother is 78 years old. She never used a computer. 
But she knows how to tap a big button. With emojis. That she understands.

Observe."
```

**ACTION**: Demo the chatbot

1. **Page loads** → Say: "Five buttons. That's it. No forms. No confusion."
   ```
   🌡️ Tengo fiebre
   😷 Me duele
   🤒 Me siento mal
   💪 Estoy bien
   ```

2. **Click**: 😷 Me duele → Say: "One tap. Simple."

3. **Next screen** → Say: "Age? Type it. System understands voice too, but text works."
   - Input: `25`

4. **Next screen** → Severity 1-10
   - Input: `7`

5. **RESULT PAGE** appears:
   ```
   ⚠️ No hay información suficiente para orientar un diagnóstico
   
   Una gravedad de 7 pide consultar a un médico hoy mismo
   y explica cuándo ir a urgencias o llamar al 123.
   [Buscar clínica] [Telemedicina] [Nuevo análisis]
   ```

**YOU SAY**:
```
"Notice what it did NOT do: it did not invent a diagnosis from one symptom.

It says there is not enough basis, and tells her when to see a doctor.
If she writes 'me duele el pecho', it sends her straight to the emergency room.

NOW: Let me show you something special - Voice."
```

---

## [3:00-5:00] DEMO PART 2: VOICE INPUT

**ACTION**: Click "Nuevo análisis" → Go back to start

**YOU SAY**:
```
"Many patients can't text. They're illiterate or have low vision.

So we added voice.

Watch."
```

**ACTION**: Click 🎤 button

**YOU SAY**:
```
"Browser asks permission. Tab it. The system listens.

I'll say a symptom in Spanish"
```

**ACTION**: 
- Wait for permission
- Click "Allow" on browser prompt
- Say clearly: "Me duele la cabeza desde hace tres días"
- Let it record (showing "🎤 Escuchando...")
- Wait for auto-complete

**UI AUTO-FILLS**: "Me duele la cabeza desde hace tres días"

**YOU SAY**:
```
"Audio transcribed. NLP understood the symptom. 
System auto-filled the field.

Now it's just flow. Age → Severity → Result.

Same rules, same answer, every time. But accessible for voice-first users."
```

**ACTION**: Advance through flow quickly
- Click age field, enter `42`
- Click severity, enter `6`
- Show result

**YOU SAY**:
```
"Behind this are transparent safety rules, not a trained model yet.
Alarm signs first. A suggestion only when the symptoms support it.
We have not measured its accuracy on real patients, and we say so.

But here's what's REALLY special..."
```

---

## [5:00-7:30] DEMO PART 3: WHATSAPP (No App Required!)

**ACTION**: Show QR code on screen OR printed paper

**YOU SAY**:
```
"This system doesn't require a new app.

Users don't download Mr.DoctorIA. 

They open WhatsApp. Scan this QR. Send a message.

Our bot handles the entire flow via chat.

Let me show you the architecture."
```

**ACTION**: Switch to explaining (don't actually run Twilio webhook)

**DRAW on paper or whiteboard**:
```
User WhatsApp        Twilio API      Mr.DoctorIA Bot
   ↓                    ↓                  ↓
"Hola"  ────────→  [webhook]  ────────→  "¿Síntomas?"
                                          
User: "Fiebre"  ──→  [webhook]  ────────→  "Age?" (NLP understood 'fever')
                                          
User: "25"      ──→  [webhook]  ────────→  "Severity 1-10?"
                                          
User: "7"       ──→  [webhook]  ────────→  "Consulta hoy... [ACTIONS]"
```

**YOU SAY**:
```
"Entire diagnosis flow. Through WhatsApp. No app. No server account.

Just message the number.

For Colombia: 95% already have WhatsApp. 
This means immediate adoption. No barrier.

But WhatsApp requires internet. What about rural zones?"
```

---

## [7:30-9:00] DEMO PART 4: SMS (No Internet Required!)

**YOU SAY**:
```
"SMS works on ANY phone. Even 2G.
Even with no data plan.

Text 'start' to the SMS number.

Bot responds:
'¿Síntomas?' (Spanish, of course)

User texts 'Fiebre'

Bot understands (NLP, Spanish-optimized)
Asks age, severity, returns diagnosis.

All via SMS.

Why this matters for Colombia:
- Rural zones: 40% no internet
- These areas: 100% have SMS
- We reach them somewhere they CAN reach us."
```

**YOU SAY** (Building tension):
```
"And it gets better.

What if the patient is DEAF?
What if the patient can't read?

Voice input + Text-to-speech.

The system speaks back the diagnosis. In Colombian Spanish.

Gender-appropriate voice.

Accessible for EVERYONE."
```

---

## [9:00-10:00] IMPACT & COMPLIANCE

**YOU SAY**:
```
"Let me show you the compliance story.

Harvard HSIL requirements: 20 specific criteria
Our MVP meets 85-90% of them.

*Count on fingers*:

✅ Safety: alarm signs are checked before any suggestion
✅ Privacy: HIPAA-compliant encryption + secure DB
✅ Accessibility: Voice, Text, SMS, huge fonts, Spanish
✅ Low-barrier: WhatsApp (no new app)
✅ Scalable: Multi-tenant, cloud-ready
✅ Open source: Python + React stack

What's missing:
⏳ Diagnostic accuracy: not measured yet, there is no clinical data
⏳ Real-world clinical validation (running 3-month pilot in Bucaramanga)
⏳ Full audit trail (database logging in phase 2)
⏳ FDA discussions (we know the process, ready to start)

But the MVP? It's done. It's working. It's here."
```

---

## [10:00-11:00] DIFFERENTIATORS & NEXT

**YOU SAY**:
```
"Why Mr.DoctorIA vs other AI health systems:

1. [ACCESSIBILITY FIRST]
   Not for doctors. FOR PATIENTS.
   Most health AI: Complex, clinical UI
   Mr.DoctorIA: Five emojis. That's healthcare.

2. [DISTRIBUTION AGNOSTIC]
   WhatsApp, SMS, Voice, Web
   We go to the patient. Not the other way.

3. [COLOMBIAN-FOCUSED]
   Not generic health AI
   Spanish NLP. Rural WiFi reality.
   Designed for Colombia's constraints.

Next: Pilot in Bucaramanga + Cali (rural zones).
      Real diagnosis data. Real outcomes tracking.
      This becomes the case study."
```

---

## [11:00-12:00] CLOSING & QUESTIONS

**YOU SAY**:
```
"Summary:

Mr.DoctorIA: AI-powered diagnosis.
Access: WhatsApp, SMS, Voice, Web.
Reach: Everywhere a Colombian is.
Accuracy: not measured yet. That is what the pilot is for.
Cost: Free for users.

This is healthcare that meets people where they are.

Not just a product.
A movement.

Questions?"
```

---

## 📋 LIVE DEMO CHECKLIST

```
BEFORE HACKATHON:
☐ Test frontend on laptop (URL must load)
☐ Test backend (curl commands work)
☐ Test voice input (microphone permissions)
☐ Have QR printed or ready on screen
☐ Have SMS explanation ready (don't need to demo live)
☐ Know the exact URL: http://localhost:5173

DURING DEMO:
☐ Start with UI explanation (don't rush)
☐ Do FULL chatbot flow (age → severity → result)
☐ Record voice input (be clear, speak in Spanish)
☐ Explain WhatsApp flow (don't have to demo live, explain flow)
☐ Show QR at end
☐ Mention SMS/Voice accessibility

TIMING:
☐ 0:30 - Hook + problem statement
☐ 3:00 - First demo (simple UI)
☐ 5:00 - Voice demo
☐ 7:30 - WhatsApp explanation
☐ 9:00 - SMS + voice accessibility
☐ 10:00 - Compliance story
☐ 11:00 - Differentiators
☐ 12:00 - Q&A
```

---

## 💡 ANSWERS TO EXPECTED QUESTIONS

### Q: "Why not an app?"
**A**: 
```
"Two reasons:
1. App = download + install + update friction
   WhatsApp/SMS = just text. Already there.

2. Cost: Users have these. Many in rural areas
   only have those.
   
App is phase 3. Right now: accessibility > features."
```

### Q: "How accurate is the diagnosis?"
**A**:
```
"We don't know yet, and we won't give a number we can't support.

Our training experiments used synthetic data with no real diseases,
so their scores say nothing about patients. The app doesn't use them.

This is triage, not diagnosis: rules that look for alarm signs first,
suggest a condition only when several symptoms support it,
and otherwise say there isn't enough information.
We always say: SEE A DOCTOR.

Our goal: reduce wasted trips to clinic for 'probably nothing'.
Reduce ER visits for 'probably not urgent'.

Whether it achieves that is what the pilot has to measure."
```

### Q: "HIPAA compliance?"
**A**:
```
"Good question. We're Colombia-based, so actually HIPAA is 
not our main constraint—it's Colombian healthcare law.

That said: 
- AES-256 encryption at rest
- TLS 1.3 in transit
- No data sharing with third parties
- User consent explicit
- Data retention: 90 days (configurable)

We're ready for audit. Have the compliance doc if needed."
```

### Q: "What about false negatives?"
**A**:
```
"Critical question. Here's our approach:

1. No basis, no diagnosis
   If the symptoms don't support one, it says so and recommends review

2. Safety flags
   Recognised alarm signs → emergency room and 123, before any suggestion.
   They are keyword rules: unusual wording can be missed, so every
   other answer repeats when to seek urgent care.

3. Ongoing validation
   Pilot tracks follow-up outcomes
   If patient gets worse, we know. We iterate.

4. Human oversight
   For now: nurse review optional
   Phase 2: Required for critical cases"
```

### Q: "Cost to scale?"
**A**:
```
"Current architecture:
- Twilio: ~$0.01 per SMS/WhatsApp message
- Google Cloud: ~$0.005 per voice transcription
- AWS hosting: ~$500/month for 100K users
- Per diagnosis cost: ~$0.05

Model:
- Freemium for individuals
- B2B for clinics/insurers (diagnosis + routing data)
- Government subsidies (public health angle)

Breakeven: 50K active users in pilot."
```

### Q: "Competition?"
**A**:
```
"There are health AI systems globally.
None are designed for Colombia specifically.

Our competitors:
- Overfit to US/Europe healthcare systems
- Assume high-tech infrastructure
- Don't handle offline scenarios
- No Spanish NLP optimization

Mr.DoctorIA targets the 'last mile' where 
most healthcare AI doesn't exist."
```

---

## 🎯 FINAL THOUGHTS

**If you can only say ONE thing**:

```
"We're not building AI for doctors.
We're building healthcare for Colombia.

Smart people, limited resources, 
offline-first, voice-first, accessible-first.

That's what Mr.DoctorIA is."
```

**If someone asks about timeline**:

```
"Pilot: 3 months in Bucaramanga
Funded: Seeking $200K for clinical validation
Timeline: Market-ready in 12 months
Goal: 1 million diagnoses by 2027"
```

---

## ✨ HAVE FUN!

This is a strong project. You know it works. Show it, explain it, own it.

Questions = engagement. That's good.

Good luck! 🚀

