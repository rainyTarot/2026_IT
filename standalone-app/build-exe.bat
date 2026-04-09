@echo off
REM Robot Motion Replay - EXE 빌드 스크립트

echo.
echo ===============================================
echo Robot Motion Replay - EXE 빌드
echo ===============================================
echo.
echo 1. PyInstaller 설치 확인...

python -m pip install -q pyinstaller

if errorlevel 1 (
    echo.
    echo 오류: PyInstaller 설치 실패
    echo Python이 설치되어 있는지 확인하세요
    pause
    exit /b 1
)

echo   ✓ PyInstaller 준비 완료
echo.
echo 2. EXE 생성 중...
echo   (이 과정은 1-2분 소요될 수 있습니다)
echo.

REM PyInstaller 실행
pyinstaller ^
    --onefile ^
    --windowed ^
    --name "Robot_Motion_Replay" ^
    --icon NONE ^
    --add-data "index.html;." ^
    run-server.py

if errorlevel 1 (
    echo.
    echo 오류: EXE 생성 실패
    pause
    exit /b 1
)

echo.
echo ===============================================
echo ✓ EXE 빌드 완료!
echo ===============================================
echo.
echo 생성 위치:
echo   dist\Robot_Motion_Replay.exe
echo.
echo 실행 방법:
echo   dist\Robot_Motion_Replay.exe
echo.
echo.
pause
