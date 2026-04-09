@echo off
REM Master Launch Script - Both Backend + Frontend

setlocal enabledelayedexpansion
set PATH=C:\Program Files\nodejs;C:\Program Files\Python313;%PATH%

echo.
echo ╔═══════════════════════════════════════════════════╗
echo ║  MR.DOCTORIA START SERVERS                        ║
echo ╚═══════════════════════════════════════════════════╝
echo.

echo [1/2] Backend Server (FastAPI on port 8000)
tasklist | findstr "python" >nul
if !errorlevel! equ 0 (
    echo ⚠ Python already running, skipping backend
) else (
    cd /d C:\Users\Usuario\OneDrive-UniversidaddeLosAndes\Escritorio\Mr.DoctorIA\backend
    start "" "C:\Program Files\Python313\pythonw.exe" -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
    timeout /t 2 >nul
)

echo [2/2] Frontend Server (Vite on port 5173)
tasklist | findstr "node" >nul  
if !errorlevel! equ 0 (
    echo ⚠ Node.js already running, skipping frontend
) else (
    cd /d C:\Users\Usuario\OneDrive-UniversidaddeLosAndes\Escritorio\Mr.DoctorIA\frontend
    start "" npm run dev
    timeout /t 3 >nul
)

echo.
echo ✓ Both servers started!
echo.
echo Access:
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo.
echo Press any key to open browser...
pause >nul

REM Open browser
start http://localhost:5173

echo Done!
