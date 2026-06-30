@echo off
title Offline AI Assistant Launcher
echo =========================================
echo Starting Offline AI Assistant...
echo =========================================

echo.
echo [1/4] Cleaning up any old ghost processes...
for /f "tokens=5" %%a in ('netstat -aon ^| find "8000" ^| find "LISTENING"') do taskkill /F /PID %%a >nul 2>&1

echo.
echo [2/4] Starting FastAPI Backend on Port 8000...
start "Backend API" cmd /k "cd /d c:\Users\LENOVO\OneDrive\Desktop\data\tour\offline_ai_assistant && .\venv\Scripts\activate.bat && uvicorn app.main:app --host 0.0.0.0 --port 8000"

echo.
echo [3/4] Starting React Frontend on Port 5173...
start "Frontend UI" cmd /k "cd /d c:\Users\LENOVO\OneDrive\Desktop\data\tour\offline_ai_assistant\frontend && npm run dev"

echo.
echo [4/4] Waiting 8 seconds for AI engine to boot up...
timeout /t 8 /nobreak > nul

echo.
echo Launching your browser...
start http://localhost:5173

echo.
echo All done! You can close this small window.
