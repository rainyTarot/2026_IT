# Robot Motion Replay - 로컬 폴더 기반 버전

프로젝트 폴더 방식으로 변경되었습니다. 이제 URDF와 CSV를 업로드할 필요가 없습니다!

## ✅ 준비 완료

다음 폴더에 모든 파일이 준비되었습니다:

```
C:\ObserV\projects\bipedal_robot\
├── config.json              (프로젝트 설정)
├── bipedal_urdf.urdf        (로봇 모델 - 메시 경로 수정됨)
├── obs_log1.csv             (모션 데이터 - 2771 프레임)
├── README.md
└── meshes/                  (34개 STL 파일)
    ├── base_link.stl
    ├── Ankle_L_1.stl
    ├── Ankle_R_1.stl
    └── ... (31개 더)
```

## 🚀 실행

```
C:\ObserV\standalone-app\run.bat 더블클릭
```

두 가지 변동:

1. **URDF 업로드 버튼 제거됨**
   - URDF는 자동으로 로드됨
   - config.json에서 경로 읽음

2. **CSV 업로드 버튼 제거됨**
   - CSV는 자동으로 로드됨
   - config.json에서 경로 읽음

## 🎯 프로세스

```
앱 시작 (run.bat)
    ↓
config.json 읽기
    ↓
URDF 자동 로드 (bipedal_urdf.urdf)
    ↓
CSV 자동 로드 (obs_log1.csv)
    ↓
관절 매핑 자동 설정 (10개 관절)
    ↓
3D 뷰 표시
    ↓
재생 준비 완료 (▶ 버튼 클릭)
```

## 📋 좌측 패널

### 프로젝트 정보
```
프로젝트: bipedal_robot
URDF: bipedal_urdf.urdf
CSV: obs_log1.csv

관절: 10개
프레임: 2771개
```

### 관절 매핑 (자동 설정됨)
```
dof_pos_0 → pelvis_R       (자동)
dof_pos_1 → thigh_R        (자동)
dof_pos_2 → calf_R         (자동)
dof_pos_3 → ankle_R        (자동)
dof_pos_4 → foot_R         (자동)
dof_pos_5 → pelvis_L       (자동)
dof_pos_6 → thigh_L        (자동)
dof_pos_7 → calf_L         (자동)
dof_pos_8 → ankle_L        (자동)
dof_pos_9 → foot_L         (자동)
```

반전/오프셋 필요시 수동 조정 가능

## 🎮 제어

### 우측 제어 패널

```
▶ / ⏸          재생 / 일시정지
━━━━━ 슬라이더   프레임 이동 (0 ~ 2771)
프레임: N / 2771  현재/총 프레임

재생 속도       1.0x (0.1 ~ 5.0)
타임스텝        0.02초 (기본값)
Yaw 리셋        누적 오차 초기화
```

## 🔧 메시 로딩

**구조:**
- URDF의 `<mesh filename="meshes/base_link.stl">` 형식
- 앱이 자동으로 `projects/bipedal_robot/meshes/base_link.stl` 로드
- 메시가 없으면 박스로 대체 표시

**메시 파일들 (34개):**
```
Ankle_L_1.stl, Ankle_R_1.stl
base_link.stl
Batt_1.stl, Batt_Cover_1.stl
Body_Back_1.stl, Body_Bottom_1.stl, Body_Front_1.stl, Body_Top_1.stl
Calf_L_1.stl, Calf_R_1.stl
... 등 34개
```

## 📁 새 프로젝트 추가 방법

### 1단계: 프로젝트 폴더 생성

```powershell
mkdir C:\ObserV\projects\my_robot
cd C:\ObserV\projects\my_robot
```

### 2단계: config.json 생성

```json
{
  "project": "my_robot",
  "urdf_file": "my_robot.urdf",
  "csv_file": "motion.csv",
  "description": "My custom robot"
}
```

### 3단계: 파일 배치

```
C:\ObserV\projects\my_robot\
├── config.json
├── my_robot.urdf         ← URDF 파일
├── motion.csv            ← CSV 파일
└── meshes/               ← 메시 폴더 (선택)
    ├── link1.stl
    ├── link2.stl
    └── ...
```

### 4단계: 앱 수정 (한 줄만)

`C:\ObserV\standalone-app\index.html` 에서:

```javascript
// 현재:
const PROJECT_PATH = '/projects/bipedal_robot';

// 변경:
const PROJECT_PATH = '/projects/my_robot';
```

### 5단계: 실행

```
run.bat 더블클릭
→ 자동으로 새 프로젝트 로드됨
```

## 💡 팁

### CSV 교체
다른 모션 데이터로 테스트하려면:
1. `obs_log1.csv` 를 다른 CSV로 교체
2. config.json의 `csv_file` 값 변경
3. 앱 새로고침

### 메시 파일 없는 경우
- 메시 폴더를 비워도 됨
- 박스 기하학으로 대체 표시
- 관절 매핑과 재생은 정상 작동

### URDF 메시 경로 설정
```xml
<!-- 잘못된 경로 -->
<mesh filename="/home/user/robot/meshes/link.stl" />

<!-- 올바른 경로 (상대경로) -->
<mesh filename="meshes/link.stl" />
```

## ⚙️ config.json 형식

```json
{
  "project": "로봇 이름",
  "urdf_file": "URDF 파일명",
  "csv_file": "CSV 파일명",
  "description": "설명 (선택)"
}
```

## 🐛 문제 해결

### "프로젝트를 찾을 수 없습니다"
- config.json이 올바른 위치에 있는지 확인
- 파일명이 정확한지 확인

### "URDF 파일을 찾을 수 없습니다"
- config.json의 `urdf_file` 값 확인
- URDF 파일이 프로젝트 폴더에 있는지 확인

### "CSV 파일을 찾을 수 없습니다"  
- config.json의 `csv_file` 값 확인
- CSV 파일이 프로젝트 폴더에 있는지 확인

### 메시가 나타나지 않음
- meshes/ 폴더 경로 확인
- URDF의 메시 경로가 상대경로인지 확인
- 브라우저 콘솔(F12) 에서 에러 확인

## 📊 파일 크기

```
config.json:     ~0.2 KB
bipedal_urdf.urdf: ~700 KB
obs_log1.csv:    1.18 MB
meshes/:         ~180 MB (34개 STL)
─────────────────────────
합계:            ~182 MB
```

## 🎉 준비 완료!

이제 다음을 실행하세요:

```
C:\ObserV\standalone-app\run.bat
```

앱이 자동으로:
- bipedal_urdf.urdf 로드
- obs_log1.csv 로드
- 10개 관절 매핑
- 2771 프레임 준비
- 웹 브라우저 자동 열기

**하면 됩니다!** 🤖
