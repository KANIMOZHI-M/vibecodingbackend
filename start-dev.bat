@echo off

REM Software Modernization API - Development Startup Script for Windows

echo 🚀 Software Modernization API - Development Mode
echo =================================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if we're in the backend directory
if not exist "main.py" (
    echo ❌ Please run this script from the backend directory
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo 📥 Installing dependencies...
pip install -r requirements.txt

REM Create data directory if it doesn't exist
if not exist "data" mkdir data

echo.
echo ✅ Setup complete! Starting the development server...
echo.
echo 📍 Server: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo 📖 ReDoc: http://localhost:8000/redoc
echo.
echo Press Ctrl+C to stop the server
echo =================================================

REM Start the server with reload for development
python run.py --reload --log-level info

pause 