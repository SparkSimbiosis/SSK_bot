@echo off
REM Скрипт для запуску MVP (Backend + Frontend)
REM Використання: start_mvp.bat

echo ========================================
echo   Запуск MVP RackStack CRM
echo ========================================
echo.

REM Перевірка наявності venv
if not exist "venv\Scripts\activate.bat" (
    echo Помилка: Віртуальне середовище не знайдено!
    echo Створіть venv спочатку: python -m venv venv
    pause
    exit /b 1
)

REM Перевірка наявності frontend
if not exist "frontend\package.json" (
    echo Помилка: Frontend не знайдено!
    pause
    exit /b 1
)

REM TEMPORARY: Enable auth bypass for development
if "%DISABLE_AUTH%"=="" (
    set DISABLE_AUTH=true
    set DEV_USER_ID=test-user-dev
)
if "%__app_id%"=="" (
    set __app_id=test-app-dev
)

echo Запуск Backend (FastAPI)...
start "Backend - FastAPI" cmd /k "set DISABLE_AUTH=%DISABLE_AUTH% && set DEV_USER_ID=%DEV_USER_ID% && set __app_id=%__app_id% && venv\Scripts\activate.bat && echo Backend запущено на http://127.0.0.1:8000 (AUTH DISABLED for dev) && uvicorn app.main:app --reload"

REM Невелика затримка перед запуском Frontend
timeout /t 2 /nobreak >nul

echo Запуск Frontend (React/Vite)...
start "Frontend - React" cmd /k "cd frontend && echo Frontend запущено на http://127.0.0.1:5173 && npm run dev"

echo.
echo ========================================
echo   Обидва сервіси запущені!
echo ========================================
echo.
echo Backend:  http://127.0.0.1:8000
echo Frontend: http://127.0.0.1:5173
echo.
echo API Docs: http://127.0.0.1:8000/docs
echo.
echo Для зупинки закрийте відкриті вікна CMD
echo.
pause

