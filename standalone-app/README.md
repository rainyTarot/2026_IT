# Robot Motion Replay - Python Version (Node.js 불필요)

Node.js 없이 **Python만으로 실행** 가능한 로봇 모션 리플레이 앱입니다.

## 🚀 빠른 시작 (추천)

### 방법 1️⃣: EXE 파일 실행 (가장 간단)

```batch
1. build-exe.bat 더블클릭
   └─ 처음 1회만 실행 필요
   └─ Python이 필요함
   └─ 1-2분 소요

2. dist\Robot_Motion_Replay.exe 더블클릭
   └─ 매번 실행 가능한 독립 파일
   └─ Python 불필요
   └─ 브라우저 자동 오픈
```

### 방법 2️⃣: Python 직접 실행 (더 빠름)

```batch
1. run.bat 더블클릭
   └─ Python만 필요
   └─ 매번 빠르게 시작
   └─ 브라우저 자동 오픈
```

### 방법 3️⃣: PowerShell/Command Prompt

```cmd
python run-server.py
```

---

## 💾 필수 요구사항

### EXE 방식
- ✅ Windows 10/11
- ✅ Python 3.7 이상 (빌드 시에만 필요)
- ❌ EXE 실행 시 Python 불필요

### Python 방식
- ✅ Windows 10/11
- ✅ Python 3.7 이상
- ✅ 최신 웹 브라우저 (Chrome, Edge, Firefox)

---

## 🔧 설치 (처음 한 번만)

### Python 설치

1. https://www.python.org/downloads/ 방문
2. **Windows x86-64** 다운로드
3. 설치할 때 ✅ **"Add Python to PATH"** 체크
4. 설치 완료 후 **컴퓨터 재부팅**

### Python 버전 확인

```cmd
python --version
```

버전이 나오면 OK!

---

## 📖 사용법

### 1. 앱 시작

**EXE 버전:**
```
dist\Robot_Motion_Replay.exe 더블클릭
```

**Python 버전:**
```
run.bat 더블클릭
```

### 2. 브라우저 자동 오픈

- 자동으로 `http://localhost:8000` 열림
- 수동으로 열려면 위 주소를 브라우저에 입력

### 3. URDF 파일 로드

- **📁 URDF 로드** 클릭
- 로봇의 `.urdf` 파일 선택
- 관절 목록 자동 추출됨

### 4. CSV 파일 로드

- **📁 CSV 로드** 클릭
- 관찰 로그 `.csv` 파일 선택
- 프레임 개수 표시됨

### 5. 관절 매핑

**관절 매핑** 패널에서:
- `dof_pos_0` ~ `dof_pos_9` 를 URDF 관절에 매핑
- 각 관절마다:
  - **드롭다운**: 대응하는 관절 선택
  - **반전**: 각도 부호 반전 (필요시)
  - **오프셋**: 각도 오프셋 추가 (필요시)

### 6. 모션 리플레이

- **▶** : 재생 시작
- **⏸** : 일시 정지
- **슬라이더**: 프레임 이동
- **재생 속도**: 0.1x ~ 5x
- **타임스텝**: yaw 적분 시간 간격 (기본 0.02초)

### 7. 데이터 확인

**우측 정보 패널:**
- Projected Gravity
- 기저부 각속도 (base_ang_vel)
- 기저부 방향 (roll/pitch/yaw)
- 명령 값 (commands)

### 8. 카메라 조작

- **좌클릭 드래그**: 회전
- **마우스 휠**: 확대/축소

---

## 📁 파일 구조

```
standalone-app/
├── index.html              ← 메인 앱 (모든 로직 포함)
├── run-server.py           ← Python 웹 서버
├── run.bat                 ← Python 직접 실행 (권장)
├── build-exe.bat           ← EXE 빌드 스크립트
├── requirements.txt        ← Python 패키지 목록
└── README.md               ← 이 파일
```

---

## ⚙️ EXE 빌드 (선택사항)

### 생일 때 실행

```batch
build-exe.bat 더블클릭
```

### 자동으로 수행하는 작업

1. PyInstaller 설치
2. `run-server.py` 를 독립 EXE로 컴파일
3. `index.html` 포함시키기
4. `dist\Robot_Motion_Replay.exe` 생성

### 결과

```
dist/
└── Robot_Motion_Replay.exe    ← 배포 가능한 독립 실행 파일
```

이 EXE는:
- ✅ Python 없이 깜깜한 어디서나 실행 가능
- ✅ 단일 파일
- ✅ 배포 가능
- ✅ USB에 복사해서 사용 가능

---

## 🔍 CSV 파일 요구사항

### 필수 컬럼

```
projected_gravity_0, projected_gravity_1, projected_gravity_2
dof_pos_0, dof_pos_1, ..., dof_pos_9 (최대 10개)
base_ang_vel_0, base_ang_vel_1, base_ang_vel_2
```

### 권장 컬럼

```
dof_vel_0 ~ dof_vel_9      (관절 속도)
dof_torque_0 ~ dof_torque_9 (관절 토크)
commands_0, commands_1, commands_2
```

### 예시 CSV

```csv
projected_gravity_0,projected_gravity_1,projected_gravity_2,base_ang_vel_0,base_ang_vel_1,base_ang_vel_2,dof_pos_0,dof_pos_1,dof_pos_2,...
0.1,-0.05,-0.99,0.01,0.02,0.05,0.5,0.3,...
0.11,-0.04,-0.99,0.015,0.022,0.052,0.51,0.31,...
...
```

---

## 🐛 문제 해결

### Python not found (파이썬을 찾을 수 없음)

**해결:**
1. Python 설치: https://www.python.org/downloads/
2. 설치 시 ✅ "Add Python to PATH" 체크
3. 컴퓨터 재부팅
4. PowerShell/Command Prompt 새로 열기

### Port 8000 already in use (포트 이미 사용 중)

**해결:**
- 기존 프로세스 종료
- 또는 다른 포트로 변경 (run-server.py 수정)

### URDF 로드 실패

**확인:**
- URDF 파일이 유효한 XML인가?
- 관절 이름에 공백이나 특수문자는 없는가?
- 파일이 읽을 수 있는가?

**해결:**
- 파일을 메모장으로 열어 XML 형식 확인
- 간단한 테스트 URDF로 먼저 시도

### CSV 로드 실패

**확인:**
- CSV 컬럼 이름이 정확한가? (대소문자 구분)
- 파일이 UTF-8로 인코딩되어 있는가?
- 선행/후행 공백이 없는가?

**해결:**
- Excel에서 파일을 열어 컬럼명 확인
- Excel에서 "CSV (쉼표로 분리됨)" 형식으로 저장

### Yaw가 이상해 보임

**해결:**
1. "Yaw 리셋" 버튼 클릭
2. 타임스텝 값 확인 (기본 0.02초 = 50Hz)
3. CSV의 `base_ang_vel_2` 값 확인

---

## 📊 기술 스택

- **HTML/CSS/JavaScript** - 순수 프론트엔드
- **Three.js** - 3D 시각화 (CDN)
- **PapaParse** - CSV 파싱 (CDN)
- **Python 3** - 웹 서버
- **PyInstaller** - EXE 패키징

---

## 📝 주요 기능

✅ URDF 로드 및 관절 추출
✅ CSV 로드 및 프레임 재생
✅ 기저부 자세 복원 (roll/pitch/yaw)
✅ 관절 매핑 UI (부호/오프셋 조정)
✅ 프레임 단계별 이동
✅ 재생 속도 조절
✅ 타임스텝 조정
✅ Yaw 리셋
✅ 3D 카메라 조작 (회전/확대/축소)
✅ 프레임 데이터 실시간 표시

---

## 🎯 제한사항

- ⚠️ Yaw는 적분된 근사값 (드리프트 가능)
- ⚠️ 기저부 이동은 재현 안 함 (고정)
- ⚠️ 운동학만 재현 (역학 없음)
- ⚠️ 충돌 시뮬레이션 없음

---

## 💡 팁

1. **처음 실행**: `run.bat` 로 Python 버전으로 시작
2. **배포**: `build-exe.bat` 로 EXE 생성 후 배포
3. **개발**: `index.html` 직접 수정 가능 (자동 새로고침)
4. **디버깅**: 브라우저 개발자 도구 (F12) 로 콘솔 확인

---

## 📞 지원

문제 발생 시:
1. 브라우저 콘솔 (F12) 에서 에러 확인
2. README 에서 문제 해결 섹션 확인
3. Python 버전과 웹 브라우저 최신 여부 확인

---

**만든이**: GitHub Copilot  
**버전**: 1.0  
**라이센스**: MIT
