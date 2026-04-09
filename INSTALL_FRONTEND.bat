@echo off
setlocal enabledelayedexpansion

cd /d "C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA"

REM Check if npm_wrapper.bat exists, if not create it
if not exist npm_wrapper.bat (
    echo Creating npm wrapper...
    (
        echo REM Simple npm wrapper with PATH guarantee
        echo @echo off
        echo set PATH=C:\Program Files\nodejs;%%PATH%%
        echo call npm.cmd %%*
    ) > npm_wrapper.bat
)

cd /d "C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA\frontend"

echo Installing npm dependencies...
call ..\npm_wrapper.bat install --legacy-peer-deps

if %errorlevel% equ 0 (
    echo ✓ npm install completed successfully
    echo.
    echo Starting Vite dev server on http://localhost:5173...
    echo.
    call ..\npm_wrapper.bat run dev
) else (
    echo ✗ npm install failed with error code %errorlevel%
)

pause
