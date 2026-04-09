# Frontend installation and startup script for Mr.DoctorIA
# Works with PowerShell on Windows

$projectRoot = "c:\Users\Usuario\OneDrive - Universidad de los Andes\Escritorio\Mr.DoctorIA"
$frontendDir = Join-Path $projectRoot "frontend"
$wrapperPath = Join-Path $projectRoot "npm_wrapper.bat"

# Ensure wrapper exists
if (-not (Test-Path $wrapperPath)) {
    Write-Host "Creating npm wrapper..." -ForegroundColor Yellow
    $wrapperContent = @'
REM Simple npm wrapper with PATH guarantee
@echo off
set PATH=C:\Program Files\nodejs;%PATH%
call npm.cmd %*
'@
    Set-Content -Path $wrapperPath -Value $wrapperContent -Encoding ASCII
}

# Install dependencies
Set-Location $frontendDir
Write-Host "Installing npm dependencies..." -ForegroundColor Cyan
& $wrapperPath install --legacy-peer-deps

if ($LASTEXITCODE -eq 0) {
    Write-Host ✓ npm install completed successfully" -ForegroundColor Green
    Write-Host ""
    Write-Host "Starting Vite dev server on http://localhost:5173..." -ForegroundColor Cyan
    Write-Host ""
    & $wrapperPath run dev
} else {
    Write-Host "✗ npm install failed with error code $LASTEXITCODE" -ForegroundColor Red
    exit 1
}
