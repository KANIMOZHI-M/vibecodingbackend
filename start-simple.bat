@echo off

REM Software Modernization API - Simple Startup Script for Windows

echo 🚀 Software Modernization API - Simple Setup
echo ==============================================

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

echo 📥 Installing dependencies directly...

REM Install dependencies one by one to avoid conflicts
pip install fastapi==0.108.0
pip install "uvicorn[standard]==0.25.0"
pip install pydantic==2.9.2
pip install python-multipart==0.0.9
pip install python-dateutil==2.8.2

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
echo ==============================================

REM Start the server
python run.py --reload --log-level info

pause 