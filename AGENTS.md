# AGENTS.md

## Project overview
This project is a local Windows-compatible web app for replaying robot motion from:
- a URDF file
- an observation CSV log

The app is a **kinematic playback/debugging tool**, not a physics simulator.

The purpose is to reconstruct and visualize robot posture/motion from logged observations for research and debugging.

---

## Primary goal
Build a single-page web app that:
1. loads a URDF file
2. loads an observation CSV file
3. reconstructs robot base orientation and joint states from the CSV
4. visualizes the robot as a floating robot fixed at one point in space
5. allows frame-by-frame playback and debugging

---

## Platform requirements
- Must run on **Windows 10/11**
- Frontend only
- No backend
- Use a simple local workflow:
  - `npm install`
  - `npm run dev`
  - `npm run build`
- Avoid Linux-specific tools, shell assumptions, WSL, bash-only scripts, or platform-specific dependencies

---

## Recommended stack
- Vite
- React
- TypeScript
- Three.js
- PapaParse
- browser-compatible URDF loader/parser

Use stable, conservative library choices that run reliably in a normal Windows Node.js + npm environment.

---

## Scope
### In scope
- URDF upload
- CSV upload
- Parsing robot structure from URDF
- Extracting movable joints from URDF
- Mapping CSV `dof_pos_*` columns to URDF joints
- Frame-by-frame playback
- Play / pause
- Playback speed
- Frame slider
- Base orientation reconstruction
- Floating robot visualization
- Fallback visualization if full URDF mesh rendering fails
- Simple debug info panels

### Out of scope
- Physics simulation
- Contact simulation
- Floor / terrain
- Base translation reconstruction
- SLAM / state estimation
- Perfect yaw reconstruction
- ROS integration
- Network or backend services
- Fancy production styling

---

## Input data assumptions

### CSV columns
The CSV may contain:
- `base_ang_vel_0`, `base_ang_vel_1`, `base_ang_vel_2`
- `projected_gravity_0`, `projected_gravity_1`, `projected_gravity_2`
- `commands_0`, `commands_1`, `commands_2`
- `dof_pos_0` ... `dof_pos_9`
- `dof_vel_0` ... `dof_vel_9`
- `prev_actions_0` ... `prev_actions_9`
- `dof_torque_0` ... `dof_torque_9`

Not all columns must be required for a basic playback.

### Required for core playback
- `projected_gravity_0..2`
- `dof_pos_0..9`

### Useful for overlays
- `base_ang_vel_0..2`
- `commands_0..2`
- `dof_vel_0..9`
- `dof_torque_0..9`

### Timing
- Observation log frequency is **50 Hz**
- Default timestep is:
  - `dt = 0.02` seconds
- Use `0.02` as the default for:
  - yaw integration
  - playback timing
- Allow the user to edit `dt` manually in the UI

---

## Reconstruction rules

### Base position
- Base position is fixed at the world origin
- No translation reconstruction

### Base orientation
- `projected_gravity` is the gravity vector expressed in the robot base frame
- Use `projected_gravity` to reconstruct **roll and pitch only**
- Do **not** attempt to recover absolute yaw from `projected_gravity`

### Yaw
- `base_ang_vel_2` is **yaw angular velocity**, not yaw angle
- Approximate yaw using integration:
  - `yaw[t] = yaw[t-1] + base_ang_vel_2[t] * dt`
- This is only an approximation and may drift
- Provide a **Reset Yaw** button to set integrated yaw back to zero

### Joint states
- Joint angles come from `dof_pos_0..9`
- Do **not** assume `dof_pos_0..9` automatically match URDF joint order
- The user must be able to map each `dof_pos_i` to a URDF joint manually

---

## Joint mapping requirements
After loading the URDF:
- Extract all movable joints
- Show a mapping UI for:
  - `dof_pos_0 -> selected URDF joint`
  - ...
  - `dof_pos_9 -> selected URDF joint`

Each mapping row should support:
- joint selector dropdown
- sign flip checkbox
- angle offset numeric input

The mapping must remain editable after load.

---

## Rendering requirements
- The robot should appear floating in space
- No floor plane
- Add orbit camera controls
- Prioritize debugging usability over visual polish

### Preferred rendering path
- Load and render the URDF model directly if possible

### Fallback rendering
If URDF mesh rendering fails:
- still provide a working visualization
- use simple debug geometry such as:
  - boxes
  - lines
  - cylinders
  - axes

The app should still be usable for posture debugging even without full meshes.

---

## UI requirements
Provide at least:
- URDF upload button
- CSV upload button
- play / pause button
- playback speed control
- frame slider
- current frame / total frame display
- dt input field
- reset yaw button
- joint mapping panel
- small info panel showing current frame values for:
  - `projected_gravity`
  - `base_ang_vel`
  - `commands`

Optional but useful:
- selected joint angle/velocity/torque display
- show/hide debug axes
- loop playback toggle

---

## Behavior per frame
On each frame:
1. read current CSV row
2. read `projected_gravity`
3. compute base roll/pitch from `projected_gravity`
4. integrate `base_ang_vel_2` using `dt` to update yaw
5. set base orientation
6. apply mapped `dof_pos_*` values to URDF joints
7. render current robot posture

---

## Engineering priorities
Prioritize in this order:

1. **Correct CSV + URDF loading**
2. **Correct DOF-to-joint mapping UI**
3. **Working playback controls**
4. **Correct base orientation reconstruction**
5. **Reliable rendering**
6. **Fallback rendering when meshes fail**
7. **UI polish**

If time is limited, prefer a simpler but robust debugger over a pretty but fragile viewer.

---

## Error handling
Handle these cases clearly in the UI:
- missing URDF
- missing CSV
- missing required CSV columns
- invalid CSV format
- URDF parse failure
- no movable joints found
- incomplete joint mapping
- failed mesh loading

Errors should be visible and practical, not silent.

---

## Code organization
Prefer small, easy-to-edit modules. Suggested structure:

- `src/components/`
  - viewer
  - controls
  - mapping panel
  - info panel
- `src/lib/`
  - csv parsing
  - urdf loading
  - orientation math
  - yaw integration
  - playback state
- `src/types/`
  - CSV row types
  - joint mapping types
- `src/hooks/`
  - playback hook
  - file loading hook

Keep the math and parsing code separate from UI code.

---

## Math guidance
Keep the orientation math practical and simple.

Expected behavior:
- roll/pitch from `projected_gravity`
- yaw from integrating `base_ang_vel_2`
- no advanced filtering
- no EKF/complementary filter unless it is trivially simple and clearly beneficial

This is a viewer, not a full estimator.

---

## Deliverables
The project should include:
- working local web app
- clear Windows setup instructions
- minimal README
- code comments in key reconstruction logic
- mock data or fallback startup behavior so the UI still opens before files are uploaded

---

## README expectations
The README should include:
- what the app does
- required environment
- Windows setup steps
- run commands
- build commands
- known limitations:
  - no translation reconstruction
  - yaw is approximate
  - playback is kinematic only
  - DOF mapping may require manual setup

---

## Known limitations to preserve
Do not hide these limitations:
- yaw is approximate because it is integrated from angular velocity
- absolute heading is not directly observable from projected gravity
- no base translation
- no contact reconstruction
- no dynamics
- URDF mesh loading may depend on asset compatibility

Be explicit and honest.

---

## Development guidance
When uncertain, choose:
- simpler implementation
- clearer code
- more editable structure
- safer fallback behavior

Avoid overengineering.

---

## Definition of done
This task is considered done when:
- the app runs locally on Windows with npm
- URDF upload works
- CSV upload works
- movable joints can be mapped from `dof_pos_*`
- playback works
- frame slider works
- base roll/pitch are reconstructed from `projected_gravity`
- yaw is integrated from `base_ang_vel_2` with default `dt = 0.02`
- the robot can be visually inspected in a floating 3D view
- the app remains usable even if full URDF mesh rendering is unavailable