#!/bin/bash
# 🧪 MR.DOCTORIA - TESTING COMMANDS
# Copy-paste these commands to verify everything works

echo "🚀 MR.DOCTORIA - TESTING SCRIPT"
echo "================================"
echo ""

# ============================================
# 1. BACKEND HEALTH CHECKS
# ============================================
echo "1️⃣  BACKEND HEALTH CHECKS"
echo "--------------------------"
echo ""

echo "Testing backend... (assuming running on localhost:8000)"
echo ""

# Health endpoint
echo "✓ Health check:"
curl -s http://localhost:8000/health | python -m json.tool 2>/dev/null || echo "[No response - backend not running?]"
echo ""

# ============================================
# 2. WHATSAPP BOT STATUS
# ============================================
echo "2️⃣  WHATSAPP BOT STATUS"
echo "----------------------"
echo ""

echo "✓ WhatsApp bot status:"
curl -s http://localhost:8000/api/v1/whatsapp/status | python -m json.tool 2>/dev/null || echo "[No response]"
echo ""

# ============================================
# 3. SMS BOT STATUS
# ============================================
echo "3️⃣  SMS BOT STATUS"
echo "------------------"
echo ""

echo "✓ SMS bot status:"
curl -s http://localhost:8000/api/v1/sms/status | python -m json.tool 2>/dev/null || echo "[No response]"
echo ""

# ============================================
# 4. DIAGNOSIS API (EXISTING ENDPOINT)
# ============================================
echo "4️⃣  EXISTING DIAGNOSIS API"
echo "-------------------------"
echo ""

echo "✓ Testing diagnosis endpoint (existing):"
curl -s -X POST http://localhost:8000/api/v1/diagnosis/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 25,
    "severity": 7,
    "symptoms": ["pain", "headache"]
  }' | python -m json.tool 2>/dev/null || echo "[No response]"
echo ""

# ============================================
# 5. TEXT-TO-SPEECH (NEW)
# ============================================
echo "5️⃣  TEXT-TO-SPEECH ENDPOINT"
echo "----------------------------"
echo ""

echo "✓ Testing text-to-speech:"
curl -s -X POST http://localhost:8000/api/v1/diagnosis/text-to-speech \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Basado en tus síntomas, podría ser una migraña"
  }' | python -m json.tool 2>/dev/null || echo "[No response]"
echo ""

# ============================================
# 6. REDIS CHECK (if available)
# ============================================
echo "6️⃣  REDIS SESSION STORAGE"
echo "-------------------------"
echo ""

echo "✓ Checking Redis connection:"
redis-cli ping 2>/dev/null || echo "[Redis not running - that's OK for demo]"
echo ""

# ============================================
# 7. FRONTEND CHECK
# ============================================
echo "7️⃣  FRONTEND CHECK"
echo "------------------"
echo ""

echo "✓ Checking frontend URL:"
curl -s http://localhost:5173 | grep -q "DOCTYPE" && echo "Frontend is running ✓" || echo "Frontend not responding"
echo ""

# ============================================
# 8. SUMMARY
# ============================================
echo "================================"
echo "✨ TESTING COMPLETE!"
echo "================================"
echo ""
echo "What should be running:"
echo "  ✓ Backend: http://localhost:8000"
echo "  ✓ Frontend: http://localhost:5173"
echo "  ? Redis: Optional (mock mode if not present)"
echo "  ? Twilio: Optional (mock mode if not configured)"
echo ""
echo "Next steps:"
echo "  1. Open http://localhost:5173 in browser"
echo "  2. Test the chatbot flow"
echo "  3. Test voice input"
echo "  4. Check browser console for errors"
echo ""

