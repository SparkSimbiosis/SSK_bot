# Script to start MVP (Backend + Frontend)
# Usage: .\start_mvp.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting MVP RackStack CRM" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "Error: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Create venv first: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Check if frontend exists
if (-not (Test-Path "frontend\package.json")) {
    Write-Host "Error: Frontend not found!" -ForegroundColor Red
    exit 1
}

# Check environment variables
if (-not $env:__app_id) {
    Write-Host "Warning: __app_id environment variable not set!" -ForegroundColor Yellow
    Write-Host "Setting default test app_id for development..." -ForegroundColor Yellow
    $env:__app_id = "test-app-dev"
}

# TEMPORARY: Enable auth bypass for development
if (-not $env:DISABLE_AUTH) {
    Write-Host "Setting DISABLE_AUTH=true for development (auth check disabled)" -ForegroundColor Yellow
    $env:DISABLE_AUTH = "true"
    $env:DEV_USER_ID = "test-user-dev"
}
Write-Host ""

# Activate venv and start Backend
Write-Host "Starting Backend (FastAPI)..." -ForegroundColor Green
$currentDir = Get-Location
$backendEnv = "`$env:DISABLE_AUTH='$env:DISABLE_AUTH'; `$env:DEV_USER_ID='$env:DEV_USER_ID'; `$env:__app_id='$env:__app_id'"
$backendJob = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir'; $backendEnv; .\venv\Scripts\Activate.ps1; Write-Host 'Backend running on http://127.0.0.1:8000 (AUTH DISABLED for dev)' -ForegroundColor Green; uvicorn app.main:app --reload" -PassThru

# Small delay before starting Frontend
Start-Sleep -Seconds 2

# Create frontend/.env if it doesn't exist
$frontendEnvPath = "$currentDir\frontend\.env"
if (-not (Test-Path $frontendEnvPath)) {
    Write-Host "Creating frontend/.env with VITE_DISABLE_AUTH=true..." -ForegroundColor Yellow
    @"
VITE_DISABLE_AUTH=true
VITE_APP_ID=test-app-dev
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
"@ | Out-File -FilePath $frontendEnvPath -Encoding UTF8
}

# Start Frontend
Write-Host "Starting Frontend (React/Vite)..." -ForegroundColor Green
$frontendJob = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$currentDir\frontend'; Write-Host 'Frontend running on http://127.0.0.1:5173 (AUTH DISABLED for dev)' -ForegroundColor Green; npm run dev" -PassThru

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Both services started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend:  http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host "Frontend: http://127.0.0.1:5173" -ForegroundColor Yellow
Write-Host ""
Write-Host "API Docs: http://127.0.0.1:8000/docs" -ForegroundColor Yellow
Write-Host ""
Write-Host "⚠️  AUTH DISABLED for development" -ForegroundColor Yellow
Write-Host "   Using test user: test-user-dev" -ForegroundColor Gray
Write-Host "   Data stored in memory (will be lost on server restart)" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop, close the opened PowerShell windows" -ForegroundColor Gray
Write-Host ""

# Save process IDs for possible stop
$backendJob.Id | Out-File -FilePath ".backend_pid.txt" -Encoding ASCII
$frontendJob.Id | Out-File -FilePath ".frontend_pid.txt" -Encoding ASCII

Write-Host "Press any key to exit (services will continue running)..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
