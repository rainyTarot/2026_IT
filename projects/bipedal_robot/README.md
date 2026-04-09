# 프로젝트 폴더 구조

## 구조

```
projects/bipedal_robot/
├── config.json              ← 프로젝트 설정
├── bipedal_urdf.urdf        ← URDF 파일
├── obs_log1.csv             ← 모션 데이터
└── meshes/                  
    ├── base_link.stl
    ├── Motor_Pelvis_R_1.stl
    ├── Pelvis_R_1.stl
    ├── Motor_Thigh_R_1.stl
    ├── Thigh_R_1.stl
    ├── ... (더 많은 메시 파일)
```

## 화면 구조

```
프로젝트 폴더 선택 (없음, 고정)
    ↓
C:\ObserV\projects\bipedal_robot\
    ↓
┌─────────────────────────────┐
│ config.json 로드            │
├─────────────────────────────┤
│ URDF 파일 경로 읽기         │
│ CSV 파일 경로 읽기          │
├─────────────────────────────┤
│ bipedal_urdf.urdf 로드      │
│ obs_log1.csv 로드           │
├─────────────────────────────┤
│ 자동 재생 준비 완료         │
└─────────────────────────────┘
```

## 파일 역할

| 파일 | 설명 |
|------|------|
| **config.json** | 프로젝트 메타데이터 (URDF, CSV 경로) |
| **bipedal_urdf.urdf** | 로봇 kinematic structure |
| **obs_log1.csv** | 로봇 모션 데이터 |
| **meshes/*.stl** | 3D 렌더링용 메시 파일 (선택사항) |

## 새 프로젝트 추가방법

### 1. 새 프로젝트 폴더 생성

```powershell
mkdir C:\ObserV\projects\my_robot
```

### 2. config.json 생성

```json
{
  "project": "my_robot",
  "urdf_file": "my_robot.urdf",
  "csv_file": "motion.csv",
  "description": "My robot description"
}
```

### 3. 파일 복사

```
C:\ObserV\projects\my_robot\
├── config.json
├── my_robot.urdf        ← URDF 파일
├── motion.csv           ← CSV 파일
└── meshes/              ← 메시 파일 (선택)
    └── link1.stl
    └── link2.stl
    ...
```

### 4. 앱에서 프로젝트 선택

앱 시작 시 프로젝트 자동 로드됨

## 주의사항

- **config.json**: 반드시 프로젝트 루트에 위치
- **URDF/CSV 경로**: config.json의 상대경로로 지정
- **메시 파일**: URDF의 `<mesh>` 태그 경로와 일치해야 함
