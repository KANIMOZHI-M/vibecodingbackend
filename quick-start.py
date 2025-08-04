#!/usr/bin/env python3
"""
Quick Start Script for Software Modernization API
Handles dependency installation and server startup
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    
    # Upgrade pip first
    run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")
    
    dependencies = [
        "fastapi==0.108.0",
        "uvicorn[standard]==0.25.0", 
        "pydantic==2.9.2",
        "python-multipart==0.0.9",
        "python-dateutil==2.8.2"
    ]
    
    for dep in dependencies:
        cmd = f"{sys.executable} -m pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org {dep}"
        if not run_command(cmd, f"Installing {dep}"):
            print(f"⚠️ Failed to install {dep}, but continuing...")
    
    print("✅ Dependency installation completed")

def main():
    """Main function"""
    print("🚀 Software Modernization API - Quick Start")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("main.py").exists():
        print("❌ Please run this script from the backend directory")
        return
    
    # Create data directory
    Path("data").mkdir(exist_ok=True)
    
    # Install dependencies
    install_dependencies()
    
    print("\n" + "=" * 50)
    print("🎉 Setup complete! Starting the server...")
    print(f"📍 Server: http://localhost:8000")
    print(f"📚 API Docs: http://localhost:8000/docs")
    print(f"📖 ReDoc: http://localhost:8000/redoc")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the server
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except ImportError:
        print("❌ uvicorn not found. Trying to start with python...")
        try:
            subprocess.run([sys.executable, "run.py", "--reload"])
        except FileNotFoundError:
            print("❌ Could not start the server. Please install dependencies manually:")
            print("pip install fastapi uvicorn pydantic python-multipart python-dateutil")
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")

if __name__ == "__main__":
    main() 