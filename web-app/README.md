# Robot Motion Replay

A local web app for replaying and visualizing robot motion from URDF files and observation CSV logs.

## What it does

- Loads a robot URDF file to define the kinematic structure
- Loads an observation CSV log recorded at 50 Hz containing joint and base orientation data
- Reconstructs robot base roll/pitch from `projected_gravity` vector
- Integrates base yaw from `base_ang_vel_2` angular velocity (approximate, subject to drift)
- Maps CSV `dof_pos_*` columns to URDF joints with optional sign flips and offsets
- Displays frame-by-frame playback of robot motion in 3D
- Provides interactive controls for playback speed, frame stepping, and dt adjustment

## Key features

- **URDF + CSV upload**: Load your robot model and observation log
- **Joint mapping UI**: Map `dof_pos_0..9` to URDF joints with sign/offset control
- **Frame playback**: Play, pause, step through frames
- **Playback speed**: Adjust playback speed independently from dt
- **Base orientation reconstruction**: Roll/pitch from gravity, yaw from integrated angular velocity
- **Reset yaw**: Reset integrated yaw to zero when needed
- **Info panel**: View current frame data: projected gravity, base angular velocity, commands, joint state
- **3D viewer**: Interactive camera with orbit and zoom controls (mouse drag to rotate, scroll to zoom)
- **Fallback visualization**: Simple debug geometry if full mesh rendering fails

## Known limitations

- **Yaw is approximate**: Yaw is integrated from angular velocity and may drift over time
- **No base translation**: Robot base position is fixed at world origin
- **Kinematic only**: No physics simulation, contact simulation, or dynamics
- **URDF mesh loading**: May depend on asset compatibility; fallback geometry is used if meshes fail to load
- **No terrain/floor**: Robot floats in space
- **No SLAM/state estimation**: Playback is deterministic from the CSV data

## System requirements

- Windows 10 or 11
- Node.js (v14 or newer) and npm
- A modern web browser (Chrome, Edge, Firefox)
- No WSL, bash, or Linux-specific tools required

## Setup and run on Windows

### 1. Install Node.js

Download and install Node.js from https://nodejs.org/ (use LTS version).

Verify installation by opening **PowerShell** or **Command Prompt** and running:
```
node --version
npm --version
```

### 2. Navigate to the project directory

Open **PowerShell** or **Command Prompt** and navigate to the project folder:
```
cd C:\path\to\robot-motion-replay
```

### 3. Install dependencies

```
npm install
```

This will install React, Three.js, Vite, TypeScript, and other required packages.

### 4. Start the development server

```
npm run dev
```

The app will automatically open in your default browser at `http://localhost:5173`.

If it doesn't open automatically, manually visit: `http://localhost:5173`

### 5. Build for production

To create an optimized production build:

```
npm run build
```

The built files will be in the `dist/` folder and can be deployed to any static hosting service.

## Usage

### 1. Load URDF

Click **📁 Load URDF** and select your robot's URDF file (`.urdf` or `.xacro`).

The app will extract all movable joints from the URDF.

### 2. Load CSV observation log

Click **📁 Load CSV** and select your observation log (`.csv`).

Required CSV columns:
- `projected_gravity_0`, `projected_gravity_1`, `projected_gravity_2`
- `dof_pos_0` through `dof_pos_9` (or as many as your robot has DOFs)
- `base_ang_vel_0`, `base_ang_vel_1`, `base_ang_vel_2` (for base orientation)

### 3. Map joints

In the **Joint Mapping** panel on the left, map each `dof_pos_i` to a URDF joint:
- Select the corresponding joint from the dropdown
- Check **Flip sign** if the sign is inverted in your data
- Set an **Offset** if needed to align the home position

### 4. Play back the motion

- Click **▶** to play, **⏸** to pause
- Use the **Frame slider** to step through frames
- Adjust **Speed** for fast-forward or slow-mo playback
- Adjust **Timestep (dt)** if the yaw integration looks wrong (default 0.02 s for 50 Hz)

### 5. Inspect frame data

The **Current Frame Data** panel shows:
- Projected gravity vector
- Base angular velocity
- Base orientation (roll, pitch, yaw)
- Command values
- Selected joint angle, velocity, torque

### 6. Camera controls

- **Left-click drag**: Rotate camera around the robot
- **Scroll wheel**: Zoom in/out

## File structure

```
robot-motion-replay/
├── src/
│   ├── components/          # React components
│   │   ├── Viewer.tsx       # 3D visualization
│   │   ├── Controls.tsx     # Playback controls
│   │   ├── FileUploadPanel.tsx
│   │   ├── JointMappingPanel.tsx
│   │   ├── InfoPanel.tsx
│   │   └── *.module.css     # Component styles
│   ├── lib/                 # Utilities
│   │   ├── csvParser.ts
│   │   ├── urdfParser.ts
│   │   └── orientationMath.ts
│   ├── types/
│   │   └── index.ts         # TypeScript type definitions
│   ├── hooks/
│   │   └── usePlayback.ts   # Playback state hook
│   ├── App.tsx              # Main app component
│   ├── App.module.css
│   ├── index.css            # Global styles
│   └── main.tsx             # Entry point
├── index.html
├── vite.config.ts
├── tsconfig.json
├── package.json
├── package-lock.json
└── README.md
```

## Math reference

### Base orientation reconstruction

**Roll and Pitch from projected gravity:**
```
projected_gravity is the gravity vector in the robot base frame.
roll = atan2(g_y, g_z)
pitch = -atan2(g_x, sqrt(g_y² + g_z²))
```

**Yaw integration:**
```
yaw[t] = yaw[t-1] + base_ang_vel_2[t] * dt
```

Default **dt = 0.02 seconds** (50 Hz sampling).

### Joint mapping

```
mapped_angle = sign_flip ? -dof_pos_i : dof_pos_i
mapped_angle += angle_offset
```

## Troubleshooting

### App doesn't load

- Ensure Node.js and npm are installed correctly
- Try `npm install` again
- Clear your browser cache (Ctrl+Shift+Delete)

### URDF fails to load

- Check that the URDF file is valid XML
- Ensure all joint types (revolute, prismatic, continuous, fixed) are present
- Check browser console for parse errors

### CSV fails to load

- Check that CSV headers match expected column names (e.g., `projected_gravity_0`)
- Ensure CSV is properly formatted (commas, quoted fields if needed)
- No leading/trailing spaces in column names

### Yaw doesn't look right

- Verify `base_ang_vel_2` is in radians per second
- Adjust the **Timestep** value if sampling rate is different from 50 Hz
- Use **Reset Yaw** button to set yaw back to zero if it drifts too much

### Robot doesn't appear in viewer

- Ensure URDF is loaded first
- Check that at least one CSV frame exists
- If no mesh is visible, the fallback visualization (simple capsule shapes) should still show
- Check browser console for WebGL or rendering errors

### Camera is hard to control

- Left-click and drag to rotate view
- Scroll to zoom
- Motion is laggy if too many frames; consider using a smaller CSV

## Development

To modify and rebuild the app:

1. Edit source files in `src/`
2. The dev server auto-refreshes on save
3. For production, run `npm run build`

## License

This project is provided as-is for research and debugging purposes.

## Support

For issues or questions, check the source code comments, especially in:
- `src/lib/orientationMath.ts` for base orientation logic
- `src/lib/csvParser.ts` for CSV parsing
- `src/lib/urdfParser.ts` for URDF parsing
