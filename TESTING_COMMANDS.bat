@echo off
REM 🧪 MR.DOCTORIA - TESTING COMMANDS FOR WINDOWS
REM Copy-paste these commands to verify everything works

echo.
echo 🚀 MR.DOCTORIA - TESTING SCRIPT (WINDOWS)
echo ====================================
echo.

REM ============================================
REM 1. BACKEND HEALTH CHECKS
REM ============================================
echo 1️⃣  BACKEND HEALTH CHECKS
echo -------------------------
echo.

echo ✓ Health check:
curl -s http://localhost:8000/health
echo.
echo.

REM ============================================
REM 2. WHATSAPP BOT STATUS
REM ============================================
echo 2️⃣  WHATSAPP BOT STATUS
echo ----------------------
echo.

echo ✓ WhatsApp bot status:
curl -s http://localhost:8000/api/v1/whatsapp/status
echo.
echo.

REM ============================================
REM 3. SMS BOT STATUS
REM ============================================
echo 3️⃣  SMS BOT STATUS
echo ------------------
echo.

echo ✓ SMS bot status:
curl -s http://localhost:8000/api/v1/sms/status
echo.
echo.

REM ============================================
REM 4. DIAGNOSIS API (EXISTING)
REM ============================================
echo 4️⃣  EXISTING DIAGNOSIS API
echo --------------------------
echo.

echo ✓ Testing diagnosis endpoint:
curl -s -X POST http://localhost:8000/api/v1/diagnosis/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"age\": 25, \"severity\": 7, \"symptoms\": [\"pain\", \"headache\"]}"
echo.
echo.

REM ============================================
REM 5. TEXT-TO-SPEECH (NEW)
REM ============================================
echo 5️⃣  TEXT-TO-SPEECH ENDPOINT
echo ---------------------------
echo.

echo ✓ Testing text-to-speech:
curl -s -X POST http://localhost:8000/api/v1/diagnosis/text-to-speech ^
  -H "Content-Type: application/json" ^
  -d "{\"text\": \"Basado en tus síntomas, podría ser una migraña\"}"
echo.
echo.

REM ============================================
REM 6. REDIS CHECK
REM ============================================
echo 6️⃣  REDIS SESSION STORAGE
echo -------------------------
echo.

echo ✓ Checking Redis connection:
redis-cli ping 2>nul || echo [Redis not running - that's OK for demo]
echo.
echo.

REM ============================================
REM 7. FRONTEND CHECK
REM ============================================
echo 7️⃣  FRONTEND CHECK
echo ------------------
echo.

echo ✓ Checking frontend URL:
curl -s http://localhost:5173 | find "DOCTYPE" >nul && (
  echo Frontend is running ✓
) || (
  echo Frontend not responding
)
echo.
echo.

REM ============================================
REM SUMMARY
REM ============================================
echo ====================================
echo ✨ TESTING COMPLETE!
echo ====================================
echo.
echo What should be running:
echo   ✓ Backend: http://localhost:8000
echo   ✓ Frontend: http://localhost:5173
echo   ? Redis: Optional (mock mode if not present)
echo   ? Twilio: Optional (mock mode if not configured)
echo.
echo Next steps:
echo   1. Open http://localhost:5173 in browser
echo   2. Test the chatbot flow
echo   3. Test voice input
echo   4. Check browser console for errors
echo.
pause

