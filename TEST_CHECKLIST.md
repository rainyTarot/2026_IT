# 🚀 최종 테스트 체크리스트

## ✅ 준비 상태

### 프로젝트 폴더 구조
```
C:\ObserV\projects\bipedal_robot\
├── config.json ...................... [준비됨]
├── bipedal_urdf.urdf ................ [준비됨] (경로 수정: meshes/)
├── obs_log1.csv ..................... [준비됨] (2771 프레임)
├── README.md ........................ [준비됨]
└── meshes/ ......................... [준비됨] (34개 STL)
```

### 웹 앱
```
C:\ObserV\standalone-app\
├── index.html ...................... [수정됨] 로컬 폴더 기반
├── run-server.py ................... [준비됨]
├── run.bat ......................... [준비됨]
└── build-exe.bat ................... [준비됨]
```

## 🎯 실행 단계

### 1️⃣ 웹 서버 시작

```
C:\ObserV\standalone-app\run.bat 더블클릭
```

예상 결과:
```
===============================================
Robot Motion Replay - Python Edition
===============================================
✓ 서버 시작: http://localhost:8000
✓ 디렉토리: C:\ObserV\standalone-app
✓ 종료하려면: Ctrl+C 입력
===============================================

[시간] GET /projects/bipedal_robot/config.json 200
[시간] GET /projects/bipedal_robot/bipedal_urdf.urdf 200
[시간] GET /projects/bipedal_robot/obs_log1.csv 200
```

### 2️⃣ 브라우저 자동 오픈

- 자동으로 http://localhost:8000 열림
- 또는 수동: 주소창에 `http://localhost:8000` 입력

### 3️⃣ 로딩 확인

**헤더:**
```
🤖 Robot Motion Replay
프로젝트: bipedal_robot
```

**좌측 패널:**
```
프로젝트 정보:
  프로젝트: bipedal_robot
  URDF: bipedal_urdf.urdf
  CSV: obs_log1.csv
  
  관절: 10개
  프레임: 2771개
```

**우측 패널:**
```
▶  
프레임: 0 / 2771
━━━━━ (슬라이더)
재생 속도: 1.0x
타임스텝: 0.02초
Yaw 리셋
```

### 4️⃣ 3D 뷰 확인

**중앙 뷰:**
- 녹색 박스들이 보이나? (각 관절 표시)
- 또는 메시가 로드되나?

### 5️⃣ 재생 테스트

```
▶ 버튼 클릭
  → ⏸로 변경
  → 프레임번호 증가

⏸ 버튼 클릭
  → ▶로 변경
  → 프레임 정지

슬라이더 드래그
  → 1000 프레임으로 이동
  → "프레임: 1000 / 2771" 표시

속도 조절
  → 0.5x 로 입력
  → 느리게 재생

Yaw 리셋
  → Base Orientation의 Yaw = 0
```

## 📋 상세 체크

### 브라우저 콘솔 (F12 → Console)

```
=== Robot Motion Replay Loaded ===
프로젝트 경로: /projects/bipedal_robot

프로젝트 로드: bipedal_robot
URDF 로드됨: bipedal_urdf.urdf

Total joints in URDF: 35
Skipping fixed joint: joint3
Added joint: pelvis_R type: revolute axis: [기타 정보]
...
Total movable joints: 10
URDF loaded successfully

CSV 로드됨: obs_log1.csv
✓ 프로젝트 로드 완료: 2771 프레임
```

### 네트워크 탭 (F12 → Network)

```
config.json         200 OK
bipedal_urdf.urdf  200 OK
obs_log1.csv       200 OK
meshes/*.stl       200 OK (여러 메시)
```

## 🎯 성공 기준

✅ **다음 모두 확인되면 성공:**

```
[ ] 웹 브라우저 자동 열림
[ ] 프로젝트명 표시됨 (bipedal_robot)
[ ] URDF 파일명 표시됨
[ ] CSV 파일명 표시됨
[ ] "관절: 10개" 표시됨
[ ] "프레임: 2771개" 표시됨
[ ] 3D 뷰에 관절이 보임 (박스 또는 메시)
[ ] ▶ 버튼으로 재생 시작
[ ] 프레임 번호 증가 (0 → 1 → 2 ...)
[ ] 슬라이더로 프레임 이동
[ ] 우측 정보 패널에 Gravity/Velocity/Orientation 표시
[ ] Yaw 리셋 버튼 작동
[ ] 카메라 조작 가능 (좌클릭 회전, 휠 확대/축소)
[ ] 에러 메시지 없음
```

## 🔧 트러블슈팅

### 문제: 프로젝트 로드 실패
```
오류: config.json을 찾을 수 없습니다
```
**확인:**
- config.json이 C:\ObserV\projects\bipedal_robot\ 에 있는가?
- 파일 확장자가 .json인가?

### 문제: URDF 로드 실패
```
오류: URDF 파일 "bipedal_urdf.urdf"을 찾을 수 없습니다
```
**확인:**
- bipedal_urdf.urdf이 프로젝트 폴더에 있는가?
- config.json의 urdf_file 값이 정확한가?

### 문제: CSV 로드 실패
```
오류: CSV 파일 "obs_log1.csv"을 찾을 수 없습니다
```
**확인:**
- obs_log1.csv이 프로젝트 폴더에 있는가?
- config.json의 csv_file 값이 정확한가?

### 문제: 메시가 나타나지 않음
```
박스 기하학만 표시됨
```
**확인:**
- meshes/ 폴더가 있는가?
- URDF에서 메시 경로가 `meshes/filename.stl` 형식인가?
- 브라우저 콘솔에서 404 에러 확인

### 문제: 재생이 안 됨
```
▶ 버튼 클릭해도 반응 없음
```
**확인:**
- CSV가 제대로 로드되었는가? (우측 "프레임: 0 / 2771")
- 관절 매핑이 완료되었는가?
- 브라우저 콘솔 에러 확인

## 📝 실행 기록

### 1차 테스트 (현재)

**테스트 일시:** ________
**테스트자:** ________
**환경:** Windows 10/11, Python 3.x, Chrome/Edge

**결과:**
- [ ] 통과
- [ ] 실패 (사유: _________)

**메모:**
_________________________________________

## 📞 다음 단계

### Phase 1: 기본 기능 테스트 ✅ (현재)
- [x] 프로젝트 폴더 구조
- [x] config.json
- [x] URDF 로드
- [x] CSV 로드
- [ ] 메시 로드 (테스트 필요)

### Phase 2: 상호작용 테스트 (다음)
- [ ] 재생/일시정지
- [ ] 프레임 슬라이더
- [ ] 속도 조절
- [ ] 타임스텝 조절
- [ ] Yaw 리셋

### Phase 3: 고급 기능 (이후)
- [ ] 충돌 감지
- [ ] 관절 각도 표시
- [ ] 움직임 기록
- [ ] 데이터 내보내기

## 🎉 준비 완료!

위의 체크사항을 확인하고 테스트를 진행하세요.

문제 발생 시:
1. 브라우저 콘솔(F12) 에러 메시지 읽기
2. 파일 경로 확인
3. SETUP_GUIDE.md 참조

**지금 시작하세요!**

```
C:\ObserV\standalone-app\run.bat
```

🤖
