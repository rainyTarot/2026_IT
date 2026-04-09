#!/usr/bin/env python3
"""
Robot Motion Replay - Python Web Server
Node.js 없이 Python만으로 실행 가능
"""

import http.server
import socketserver
import os
import webbrowser
import threading
import time

# 포트 설정
PORT = 8000

# 웹 루트: ObserV 폴더 (projects 폴더 접근 가능)
WEB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_ROOT, **kwargs)
    
    def log_message(self, format, *args):
        """요청 로깅"""
        print(f"[{self.log_date_time_string()}] {format % args}")

def open_browser():
    """2초 후 자동으로 브라우저 오픈"""
    time.sleep(2)
    webbrowser.open(f'http://localhost:{PORT}')

def main():
    """메인 서버 함수"""
    try:
        with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
            print(f"=" * 60)
            print(f"🤖 Robot Motion Replay - Python Edition")
            print(f"=" * 60)
            print(f"✓ 서버 시작: http://localhost:{PORT}")
            print(f"✓ 디렉토리: {WEB_ROOT}")
            print(f"✓ 종료하려면: Ctrl+C 입력")
            print(f"=" * 60)
            print()
            
            # 브라우저 자동 오픈 (별도 스레드)
            browser_thread = threading.Thread(target=open_browser, daemon=True)
            browser_thread.start()
            
            # 서버 실행
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n✓ 서버 종료됨")
        exit(0)
    except OSError as e:
        if e.errno == 48 or e.errno == 98:  # Address already in use
            print(f"\n✗ 에러: 포트 {PORT}이 이미 사용 중입니다")
            print(f"  다른 포트를 사용하거나 기존 프로세스를 종료하세요")
        else:
            print(f"\n✗ 에러: {e}")
        exit(1)

if __name__ == '__main__':
    main()
