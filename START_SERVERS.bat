@echo off
setlocal enabledelayedexpansion
REM Start Frontend + Backend in separate windows

echo.
echo ======================================
echo Mr.DoctorIA - DESARROLLO COMPLETO
echo ======================================
echo.

set PATH=C:\Program Files\nodejs;%PATH%
set PROJECTS_ROOT=C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA

echo [1/2] Iniciando Backend (puerto 8000)...
cd /d "%PROJECTS_ROOT%"
start "MR.DOCTORIA - BACKEND" cmd.exe /k "cd backend && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3

echo [2/2] Iniciando Frontend (puerto 5173)...
cd /d "%PROJECTS_ROOT%\frontend"
start "MR.DOCTORIA - FRONTEND" cmd.exe /k "npm run dev"

timeout /t 2

echo.
echo ✓ AMBOS SERVIDORES INICIADOS
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Presiona cualquier tecla para cerrar esta ventana...
pause > nul
