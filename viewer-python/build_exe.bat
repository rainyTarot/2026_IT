@echo off
setlocal

cd /d "%~dp0"
set "ROOT_DIR=%~dp0.."
set "DIST_NAME=RobotMotionReplay"

echo ===============================================
echo Building %DIST_NAME% EXE
echo ===============================================

python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not on PATH.
    exit /b 1
)

if not exist venv (
    echo [1/5] Creating virtual environment...
    python -m venv venv
)

echo [2/5] Activating environment...
call venv\Scripts\activate.bat
if errorlevel 1 exit /b 1

echo [3/5] Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1

echo [4/5] Building executable...
pyinstaller ^
  --noconfirm ^
  --clean ^
  --onedir ^
  --name "%DIST_NAME%" ^
  --collect-binaries panda3d ^
  --collect-data panda3d ^
  --exclude-module matplotlib ^
  --exclude-module PyQt5 ^
  --add-data "%ROOT_DIR%\projects\bipedal_robot;projects\bipedal_robot" ^
  viewer_panda3d.py
if errorlevel 1 exit /b 1

echo [5/5] Build complete.
echo Output: %cd%\dist\%DIST_NAME%

endlocal
