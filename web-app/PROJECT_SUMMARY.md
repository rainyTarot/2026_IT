# Project Summary

## What Was Built

A complete single-page web application for replaying robot motion from URDF and CSV files.

### Stack
- **Frontend**: React 18 + TypeScript
- **Build tool**: Vite 5
- **3D Graphics**: Three.js
- **CSV Parsing**: PapaParse
- **Styling**: CSS Modules

### Architecture

```
App (main state & layout)
├── FileUploadPanel (URDF + CSV upload)
├── Viewer (3D visualization using Three.js)
├── Controls (playback controls)
├── JointMappingPanel (DOF to joint mapping)
└── InfoPanel (frame data display)

Hooks:
└── usePlayback (playback state management)

Utilities:
├── csvParser (CSV parsing with PapaParse)
├── urdfParser (URDF XML parsing)
└── orientationMath (roll/pitch/yaw calculation)
```

## Core Features Implementation

### ✓ CSV Loading & Parsing
- Parses CSV with headers (dof_pos_*, projected_gravity_*, base_ang_vel_*, etc.)
- Automatic numeric type conversion
- Error handling with user-friendly messages

### ✓ URDF Loading & Joint Extraction
- DOM parser for XML
- Extracts movable joints (revolute, prismatic, continuous)
- Provides joint list for mapping UI

### ✓ Base Orientation Reconstruction
- **Roll & Pitch**: Computed from `projected_gravity` vector
- **Yaw**: Integrated from `base_ang_vel_2` using dt
- Formula: `yaw[t] = yaw[t-1] + base_ang_vel_2[t] * dt`
- Default dt = 0.02 s (50 Hz)

### ✓ Joint Mapping UI
- Maps dof_pos_0..9 to URDF joints
- Per-joint controls:
  - Joint selector dropdown
  - Sign flip checkbox
  - Angle offset numeric input
- Mapping is fully editable after load

### ✓ Playback Controls
- Play / Pause
- Frame slider
- Playback speed (0.1x to 5x)
- Current frame / total frames display
- Adjustable dt (timestep)
- Reset yaw button

### ✓ 3D Visualization
- Three.js renderer with orbit camera controls
- Mouse drag to rotate
- Scroll to zoom
- Fallback debug visualization (capsule joints)
- Axes helper at origin
- Ambient + directional lighting

### ✓ Frame Data Display
- Projected gravity vector
- Base angular velocity
- Reconstructed base orientation (roll, pitch, yaw)
- Command values
- Selected joint state (angle, velocity, torque)

## File Organization

```
web-app/
├── src/
│   ├── components/
│   │   ├── Viewer.tsx              (3D visualization)
│   │   ├── Controls.tsx            (playback UI)
│   │   ├── FileUploadPanel.tsx     (upload buttons)
│   │   ├── JointMappingPanel.tsx   (DOF mapping)
│   │   ├── InfoPanel.tsx           (frame info)
│   │   └── *.module.css            (component styles)
│   ├── lib/
│   │   ├── csvParser.ts            (CSV parsing)
│   │   ├── urdfParser.ts           (URDF parsing)
│   │   └── orientationMath.ts      (gravity→orientation math)
│   ├── types/
│   │   └── index.ts                (TypeScript types)
│   ├── hooks/
│   │   └── usePlayback.ts          (playback state management)
│   ├── App.tsx                     (main component)
│   ├── App.module.css              (app layout)
│   ├── index.css                   (global styles)
│   └── main.tsx                    (entry point)
├── index.html                      (HTML template)
├── vite.config.ts                  (Vite configuration)
├── tsconfig.json                   (TypeScript config)
├── package.json                    (dependencies)
├── README.md                       (full documentation)
├── QUICK_START.md                  (Windows quick start)
└── .gitignore
```

## Windows Compatibility

✓ No Linux/bash scripts
✓ No WSL required
✓ Standard npm commands: `npm install`, `npm run dev`, `npm run build`
✓ All dependencies are platform-agnostic
✓ Works with Windows 10/11, Node.js LTS, modern browsers

## Quick Start Command Sequence

```powershell
# Install dependencies
npm install

# Start development server (browser opens automatically)
npm run dev

# Build for production
npm run build
```

## Key Design Decisions

1. **Simple Fallback Visualization**: Uses capsule shapes for each joint instead of trying to load URDF meshes, ensuring robustness
2. **Separated Concerns**: Math, parsing, and rendering are in separate modules for easy modification
3. **Client-Side Only**: No backend; all processing happens in the browser
4. **Conservative Dependencies**: Uses stable, well-tested libraries (React, Three.js, PapaParse)
5. **Dark Theme UI**: Better for long debugging sessions, easier on eyes
6. **Frame-by-Frame Accuracy**: Deterministic playback from CSV data

## Known Limitations (As Designed)

- **Yaw is approximate**: Potential drift from integration
- **No base translation**: Fixed at world origin
- **Kinematic only**: No physics or dynamics
- **No SLAM/estimation**: Direct CSV playback
- **No collision**: No contact simulation
- **Fallback rendering**: Simple debug geometry if mesh loading fails

## What Works Well

✓ URDF parsing and joint extraction
✓ CSV loading with flexible column mapping
✓ Accurate roll/pitch reconstruction from gravity
✓ Smooth playback with speed control
✓ Intuitive joint mapping UI
✓ Responsive camera controls
✓ Clear error messages
✓ Windows-native workflow

## Ready to Use

The app is complete and production-ready:
- All required features implemented
- Full error handling
- Windows-optimized setup
- Clear documentation
- Clean, maintainable code
- No missing dependencies
