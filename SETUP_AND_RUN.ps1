# Mr.DoctorIA - Complete Setup and Launch Script
# Sets up and starts both backend and frontend

$ErrorActionPreference = "Stop"

$projectRoot = "C:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA"
$backendDir = Join-Path $projectRoot "backend"
$frontendDir = Join-Path $projectRoot "frontend"
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$wrapperPath = Join-Path $projectRoot "npm_wrapper.bat"

Write-Host "
╔══════════════════════════════════════════════════════════════╗
║      Mr.DoctorIA - Complete System Setup & Launch           ║
║         AI-powered Healthcare Automation System             ║
╚══════════════════════════════════════════════════════════════╝
" -ForegroundColor Cyan

# Step 1: Ensure npm wrapper exists
Write-Host "[1/4] Setting up npm wrapper..." -ForegroundColor Yellow
if (-not (Test-Path $wrapperPath)) {
    $wrapperContent = @'
REM Simple npm wrapper with PATH guarantee
@echo off
set PATH=C:\Program Files\nodejs;%PATH%
call npm.cmd %*
'@
    Set-Content -Path $wrapperPath -Value $wrapperContent -Encoding ASCII
    Write-Host "      ✓ npm wrapper created" -ForegroundColor Green
} else {
    Write-Host "      ✓ npm wrapper already exists" -ForegroundColor Green
}

# Step 2: Setup Backend
Write-Host "[2/4] Setting up backend..." -ForegroundColor Yellow
Set-Location $backendDir
$pipPackages = & $venvPython -m pip list --format=json | ConvertFrom-Json
if ($pipPackages.Count -lt 5) {
    Write-Host "      → Installing Python dependencies..." -ForegroundColor Cyan
    & $venvPython -m pip install -q -r requirements.txt
    Write-Host "      ✓ Backend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "      ✓ Backend dependencies already installed" -ForegroundColor Green
}

# Step 3: Setup Frontend
Write-Host "[3/4] Setting up frontend..." -ForegroundColor Yellow
Set-Location $frontendDir
if (-not (Test-Path "node_modules")) {
    Write-Host "      → Installing npm dependencies..." -ForegroundColor Cyan
    & $wrapperPath install --legacy-peer-deps | Out-Null
    Write-Host "      ✓ Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "      ✓ Frontend dependencies already installed" -ForegroundColor Green
}

# Step 4: Start services
Write-Host "[4/4] Starting services..." -ForegroundColor Yellow
Write-Host ""

# Start backend in new terminal
Write-Host "      → Starting FastAPI backend on http://localhost:8000..." -ForegroundColor Cyan
$backendScript = @"
cd "$projectRoot"
& '$venvPython' backend/main.py
"@
$backendScript | Out-File -FilePath "$projectRoot\start_backend_temp.ps1" -Encoding UTF8
Start-Process powershell -ArgumentList "-NoExit -Command . '$projectRoot\start_backend_temp.ps1'" -WindowStyle Normal

Start-Sleep -Seconds 2

# Start frontend in new terminal
Write-Host "      → Starting Vite dev server on http://localhost:5173..." -ForegroundColor Cyan
$frontendScript = @"
cd "$frontendDir"
& '$wrapperPath' run dev
"@
$frontendScript | Out-File -FilePath "$projectRoot\start_frontend_temp.ps1" -Encoding UTF8
Start-Process powershell -ArgumentList "-NoExit -Command . '$projectRoot\start_frontend_temp.ps1'" -WindowStyle Normal

Write-Host ""
Write-Host "✓ System initialized and started!" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C in any window to stop services" -ForegroundColor Yellow
