@echo off
REM Robot Motion Replay - Python Viewer (Matplotlib Edition)

cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not installed
    echo Visit https://www.python.org to install Python 3.8+
    pause
    exit /b 1
)

echo ===============================================
echo Robot Motion Replay - Python Viewer
echo ===============================================

REM Create venv
if not exist venv (
    echo [1/3] Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo [2/3] Activating environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo [3/3] Installing libraries...
pip install -q -r requirements.txt

REM Run Panda3D 3D viewer (GPU-accelerated, native 3D)
echo.
echo OK Viewer starting (Panda3D 3D Engine - GPU Accelerated)...
echo ===============================================
python viewer_panda3d.py

pause
