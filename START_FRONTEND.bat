@echo off
setlocal enabledelayedexpansion
set PATH=C:\Program Files\nodejs;%PATH%

REM Use pushd to handle paths with spaces
pushd "C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA\frontend"

echo.
echo ========================================
echo Starting Vite Development Server
echo ========================================
echo Frontend will be available at: http://localhost:5173
echo.

npm run dev

echo.
echo Frontend stopped.
pause
