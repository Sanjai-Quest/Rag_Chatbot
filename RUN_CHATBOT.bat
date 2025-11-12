@echo off
echo ========================================
echo    ENTERPRISE CHATBOT STARTUP
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

echo.
echo [2/3] Starting chatbot server...
echo Server will start at: http://localhost:8000
echo.
echo INTERFACES AVAILABLE:
echo - Simple UI: http://localhost:8000/
echo - Full UI:   http://localhost:8000/static/index.html  
echo - API Docs:  http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python main.py

echo.
echo Server stopped.
pause
