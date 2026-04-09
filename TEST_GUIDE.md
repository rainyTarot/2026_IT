# 테스트 가이드

## 준비물

### 파일 위치
- **URDF**: `C:\ObserV\urdf\bipedal_urdf.urdf`
- **CSV**: `C:\ObserV\test_motion.csv` (새로 생성됨)

## 단계별 테스트

### 1️⃣ 앱 시작

```
C:\ObserV\standalone-app\run.bat 더블클릭
또는
python run-server.py
```

→ http://localhost:8000 자동 오픈

### 2️⃣ URDF 로드

```
좌상단 "📁 URDF 로드" 클릭
→ C:\ObserV\urdf\bipedal_urdf.urdf 선택
```

**예상 결과:**
```
✓ urdf 파일명 표시됨
✓ 좌측에 "관절 매핑" 패널 나타남
✓ 중앙 3D 뷰에 녹색 박스들 표시됨 (각 관절)
```

**콘솔 출력 (F12 → Console):**
```
Total joints in URDF: 35
Skipping fixed joint: joint3
Added joint: pelvis_R type: revolute
Added joint: thigh_R type: revolute
Added joint: calf_R type: revolute
Added joint: ankle_R type: revolute
Added joint: foot_R type: revolute
Added joint: pelvis_L type: revolute
Added joint: thigh_L type: revolute
Added joint: calf_L type: revolute
Added joint: ankle_L type: revolute
Added joint: foot_L type: revolute
Total movable joints: 10
URDF loaded successfully
```

### 3️⃣ CSV 로드

```
좌상단 "📁 CSV 로드" 클릭
→ C:\ObserV\test_motion.csv 선택
```

**예상 결과:**
```
✓ csv 파일명 표시됨
✓ 우측 "프레임: 0 / 21" 표시됨 (총 21프레임)
✓ 우측 타임스텝이 0.02로 설정됨
```

### 4️⃣ 관절 매핑 설정

**좌측 "관절 매핑" 패널:**

```
dof_pos_0 ──► 드롭다운: pelvis_R 선택
dof_pos_1 ──► 드롭다운: thigh_R 선택
dof_pos_2 ──► 드롭다운: calf_R 선택
dof_pos_3 ──► 드롭다운: ankle_R 선택
dof_pos_4 ──► 드롭다운: foot_R 선택
dof_pos_5 ──► 드롭다운: pelvis_L 선택
dof_pos_6 ──► 드롭다운: thigh_L 선택
dof_pos_7 ──► 드롭다운: calf_L 선택
dof_pos_8 ──► 드롭다운: ankle_L 선택
dof_pos_9 ──► 드롭다운: foot_L 선택
```

**주의**: 각 slicing에 "미매핑"이 아닌 관절명이 나타나야 함!

### 5️⃣ 재생 테스트

**Step 1: ▶ 버튼 클릭**
```
→ "⏸" 로 변경됨 (재생 중)
→ 프레임 번호가 증가함
```

**Step 2: 슬라이더로 프레임 이동**
```
슬라이더를 드래그해서 프레임 10으로 이동
→ "프레임: 10 / 21" 표시
```

**Step 3: 정보 패널 확인**
```
우측 정보 패널:
- Projected Gravity (부링 벡터)
- Base Angular Velocity (각속도)
- Base Orientation (계산된 롤/피치/야)
- Commands (명령값)
```

**Step 4: Yaw 리셋**
```
"Yaw 리셋" 버튼 클릭
→ Base Orientation의 Yaw가 0으로 초기화됨
```

### 6️⃣ 카메라 테스트

```
좌클릭 + 드래그: 카메라 회전
마우스 휠 올림: 확대
마우스 휠 내림: 축소
```

## 🎯 성공 기준

✅ **다음 모두 작동하면 성공:**

```
✓ URDF 로드됨 (녹색 박스 표시)
✓ CSV 로드됨 (프레임 카운트 표시)
✓ 관절 매핑 패널의 드롭다운에서 관절명 선택 가능
✓ ▶ 버튼으로 재생 시작
✓ 프레임 슬라이더로 이동 가능
✓ 우측 정보 패널에 데이터 표시
✓ Yaw 리셋 버튼 작동
✓ 카메라 조작 가능
```

## 🐛 문제 발생 시 확인 사항

### 문제: 3D 뷰가 비어있음

```
1. F12 눌러서 Console 확인
2. "URDF loaded successfully" 메시지 확인
3. 네트워크 문제일 수 있음 (Three.js CDN 확인)
4. 브라우저 개발자 도구 Network 탭에서 에러 확인
```

### 문제: 관절 매핑이 비어있음

```
1. URDF가 제대로 로드되었는지 확인
2. Console에서 "Total movable joints: 10" 출력 확인
3. 독립된 드롭다운을 클릭해서 옵션이 나타나는지 확인
```

### 문제: CSV 로드 실패

```
1. CSV 파일이 올바른 형식인지 확인
2. 컬럼명이 정확한지 확인:
   - projected_gravity_0, 1, 2
   - base_ang_vel_0, 1, 2
   - dof_pos_0 ~ 9
   - commands_0, 1, 2
```

### 문제: 프레임이 진행되지 않음

```
1. ▶ 버튼이 ⏸ 로 변경되었는지 확인
2. CSV가 로드되었는지 확인
3. 관절 매핑이 설정되었는지 확인
```

## 💡 추가 테스트

### 부호 반전 테스트

```
1. dof_pos_1 (thigh_R) 매핑
2. "반전" 체크박스 클릭
3. 관절이 반대 방향으로 회전하는지 확인
```

### 오프셋 테스트

```
1. dof_pos_0 (pelvis_R) 매핑
2. "오프셋" 입력: 1.5
3. 관절이 1.5 라디안만큼 시프트되는지 확인
```

### 타임스텝 테스트

```
1. "타임스텝" 입력: 0.01 (100 Hz용)
2. CSV 재생했을 때 Yaw가 2배 빠르게 증가하는지 확인
```

## 📝 테스트 결과 기록

```
테스트 일시: 2026-04-09
테스트자: [이름]
URDF 파일: bipedal_urdf.urdf
CSV 파일: test_motion.csv

✓ URDF 로드: ___
✓ CSV 로드: ___
✓ 관절 매핑: ___
✓ 재생 기능: ___
✓ 카메라 조작: ___
✓ 정보 패널: ___

추가 메모:
_______________
_______________
```

## 🎉 완료!

모든 테스트가 pass되면 앱이 정상 작동합니다.
이제 실제 데이터로 테스트하면 됩니다!
