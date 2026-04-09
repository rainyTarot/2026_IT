# 🤖 Robot Motion Replay - Python Native Viewer

Python 네이티브 3D 뷰어 (브라우저, Node.js 불필요)

## 특징

- ✅ **브라우저 불필요** - Python만으로 완전 독립 실행
- ✅ **Open3D 기반** - 강력한 3D 렌더링
- ✅ **URDF 파싱** - 자동 조인트/메시 로드
- ✅ **CSV 플레이백** - 프레임 단위 재생
- ✅ **기본 방향 재구성** - 중력 벡터 → Roll/Pitch, 각속도 적분 → Yaw
- ✅ **리얼타임 렌더링** - 부드러운 모션 시각화

## 필수 사항

- Windows 10/11
- Python 3.8+ (https://www.python.org)

## 빠른 시작

### 1단계: 폴더 준비
```
c:\ObserV\projects\bipedal_robot\
├── config.json
├── bipedal_urdf.urdf
├── obs_log1.csv
└── meshes/
    ├── mesh_0.stl
    ├── mesh_1.stl
    └── ...
```

### 2단계: 실행
```powershell
cd c:\ObserV\viewer-python
.\run.bat
```

첫 실행 때 라이브러리 설치 후 뷰어가 자동으로 시작됩니다.

## 조작

| 키 | 기능 |
|---|---|
| `SPACE` | 재생/정지 |
| `←` / `→` | 이전/다음 프레임 |
| `↑` / `↓` | 재생 속도 증가/감소 |
| `R` | 리셋 (프레임=0, yaw=0) |
| `마우스 드래그` | 뷰 회전 |
| `마우스 휠` | 줌 인/아웃 |
| `Q` | 종료 |

## 프로젝트 추가

새 로봇 모델을 추가하려면:

```
c:\ObserV\projects\my_robot\
├── config.json
├── my_robot.urdf
├── obs_log.csv
└── meshes/
```

`config.json` 형식:
```json
{
  "urdf_file": "my_robot.urdf",
  "csv_file": "obs_log.csv",
  "description": "My robot motion"
}
```

그 후 `viewer.py`에서 `project_dir` 수정:
```python
project_dir = r"C:\ObserV\projects\my_robot"
```

## CSV 컬럼 요구사항

필수:
- `projected_gravity_0`, `projected_gravity_1`, `projected_gravity_2` (중력 벡터)
- `dof_pos_0` ~ `dof_pos_9` (조인트 각도)

선택:
- `base_ang_vel_2` (Yaw 각속도)
- `base_ang_vel_0`, `base_ang_vel_1` (Roll/Pitch 각속도)
- `commands_0` ~ `commands_2` (명령값)

## 기본 방향 재구성

### Roll / Pitch
중력 벡터에서 계산:
```
roll  = atan2(gy, gz)
pitch = atan2(-gx, sqrt(gy² + gz²))
```

### Yaw
각속도 적분 (50Hz 기준):
```
yaw[t] = yaw[t-1] + base_ang_vel_2[t] * dt
```

기본값: `dt = 0.02s`

### 제한사항
- ⚠️ Yaw는 적분 때문에 드리프트 가능
- ⚠️ 기본 위치는 원점 고정 (평행이동 재구성 없음)
- ⚠️ 순수 운동학 시뮬레이션 (물리 시뮬레이션 아님)

## 트러블슈팅

### "모듈을 찾을 수 없음" 에러
```powershell
cd c:\ObserV\viewer-python
venv\Scripts\activate
pip install open3d pandas numpy
```

### 메시가 로드되지 않음
1. `config.json`에서 URDF/CSV 경로 확인
2. STL 파일이 `meshes/` 폴더에 있는지 확인
3. URDF의 메시 경로가 상대경로인지 확인:
   ```xml
   <mesh filename="meshes/link_0.stl" />
   ```

### 느린 렌더링
- 복잡한 메시를 단순한 박스로 대체
- Open3D 설정 조정:
  ```python
  opt.point_size = 1
  opt.line_width = 1
  ```

## 라이선스

MIT

## 제작자

Robot Motion Replay Team
