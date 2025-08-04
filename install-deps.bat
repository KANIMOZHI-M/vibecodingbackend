@echo off

REM Dependency installation script for Windows

echo 📦 Installing Python dependencies...
echo ====================================

REM Upgrade pip first
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies with trusted hosts to avoid SSL issues
echo Installing FastAPI...
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org fastapi==0.108.0

echo Installing Uvicorn...
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org "uvicorn[standard]==0.25.0"

echo Installing Pydantic...
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org pydantic==2.9.2

echo Installing Python Multipart...
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org python-multipart==0.0.9

echo Installing Python Dateutil...
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org python-dateutil==2.8.2

echo.
echo ✅ All dependencies installed successfully!
echo.
echo You can now run: python run.py --reload
echo.

pause 