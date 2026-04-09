@echo off
REM Robot Motion Replay - Python 서버 실행 (EXE 불필요, Python만 필요)

title Robot Motion Replay

echo.
echo ===============================================
echo Robot Motion Replay - Python 버전
echo ===============================================
echo.
echo Python 버전 확인 중...
echo.

python --version > nul 2>&1

if errorlevel 1 (
    echo 오류: Python이 설치되어 있지 않습니다!
    echo.
    echo https://www.python.org/downloads/ 에서 Python 설치 후
    echo 컴퓨터를 재부팅한 다음 다시 시도하세요.
    echo.
    pause
    exit /b 1
)

echo ✓ Python 설치됨
echo.
echo 서버 시작 중...
echo 브라우저가 자동으로 열립니다 (http://localhost:8000)
echo.
echo 종료하려면 이 창을 닫거나 Ctrl+C를 누르세요
echo.
echo ===============================================
echo.

python run-server.py

pause
