# Getting Started - Next Steps

## 1. Verify Installation

Before running the app, ensure you have Node.js installed:

**From Command Prompt or PowerShell:**
```
node --version
npm --version
```

You should see version numbers (e.g., v18.x.x, 9.x.x).

If not, download Node.js from: https://nodejs.org/

## 2. Install and Run

Navigate to the web-app directory and run:

```powershell
cd C:\path\to\web-app

npm install
npm run dev
```

The app will open in your browser at `http://localhost:5173`.

## 3. Prepare Your Data

You'll need:
- **URDF file**: Your robot's kinematic description (`.urdf` or `.xacro`)
- **CSV file**: Observation log with columns like:
  - `projected_gravity_0`, `projected_gravity_1`, `projected_gravity_2`
  - `dof_pos_0`, `dof_pos_1`, ... (up to 10 DOFs)
  - `base_ang_vel_0`, `base_ang_vel_1`, `base_ang_vel_2`
  - Optional: `dof_vel_*`, `dof_torque_*`, `commands_*`

## 4. Load and Configure

1. Click **📁 Load URDF** → select your URDF file
2. Click **📁 Load CSV** → select your CSV file
3. In the **Joint Mapping** panel, map each `dof_pos_i` to the correct URDF joint
4. For each joint:
   - Select the joint from the dropdown
   - Check "Flip sign" if needed
   - Adjust "Offset" if home position doesn't match

## 5. Replay Motion

- Click **▶** to play, **⏸** to pause
- Use the **Frame slider** to jump to any frame
- Adjust **Speed** for slow-mo or fast-forward
- Adjust **Timestep (dt)** if yaw integration looks wrong
- Use **Reset Yaw** if yaw drifts too much

## 6. Inspect Frame Data

The right panel shows:
- Projected gravity
- Base angular velocity
- Reconstructed base orientation
- Commands
- Detailed joint state if a joint is selected

## 7. Export (Production Use)

To create an optimized version for deployment:

```powershell
npm run build
```

The `dist/` folder contains your production app.

## 8. Modify and Extend

The code is organized and easy to modify:

- **UI changes**: Edit files in `src/components/`
- **Logic changes**: Edit files in `src/lib/` or `src/hooks/`
- **Styling**: Edit `.module.css` files
- **Math changes**: Primary file is `src/lib/orientationMath.ts`

Save any file and the dev server will auto-refresh.

## Common Tasks

### Change default playback speed
File: `src/hooks/usePlayback.ts`
```typescript
const [speed, setSpeed] = useState(1); // Change to 2, 0.5, etc.
```

### Adjust default dt (timestep)
File: `src/hooks/usePlayback.ts`
```typescript
const [dt, setDt] = useState(0.02); // Change as needed
```

### Change camera initial position
File: `src/components/Viewer.tsx`
```typescript
camera.position.set(1, 1, 1); // Adjust x, y, z
```

### Modify joint visualization
File: `src/components/Viewer.tsx` - search for `CapsuleGeometry` and adjust parameters

## Troubleshooting

### URDF won't load
- Verify it's valid XML (try opening in notepad and checking for errors)
- Ensure joint names don't have spaces or special characters
- Try with a simpler test URDF first

### CSV won't load
- Check column names: exact match required (case-sensitive)
- No extra spaces in headers
- Try saving CSV from Excel as `.csv` (not `.xls`)

### Robot doesn't look right
- Check joint mapping - ensure each dof_pos maps to correct joint
- Toggle "Flip sign" if angles are inverted
- Verify CSV data makes sense (e.g., joint angles in reasonable range)

### Slow or laggy
- Reduce CSV size (split large logs)
- Lower browser zoom (Ctrl+-)
- Disable browser extensions
- Use latest Chrome or Edge

### Camera controls not working
- Left-click and drag to rotate (not right-click)
- Use scroll wheel to zoom
- Try in a different browser if Firefox doesn't work well

## File Locations

The workspace includes sample data:
```
C:\ObserV\
├── web-app\              ← Your app (this location)
├── obs_log1.csv          ← Sample CSV logs
├── obs_log2.csv
├── obs_log3.csv
├── obs_log4.csv
├── obs_log5.csv
├── AGENTS.md             ← Requirements spec
├── urdf\
│   └── bipedal_urdf.urdf ← Sample URDF
└── meshes\               ← Robot mesh files (optional)
```

## Support & Documentation

- **QUICK_START.md** - Windows setup guide
- **README.md** - Full feature documentation
- **PROJECT_SUMMARY.md** - Architecture overview
- **IMPLEMENTATION_CHECKLIST.md** - Detailed feature list

## Tips for Success

1. **Start small**: Test with a minimal URDF and CSV before using large logs
2. **Verify your CSV**: Open in Excel to check column names and data
3. **Check your URDF**: Use an online URDF validator if unsure
4. **Adjust dt**: If yaw looks off, the timestep might be wrong
5. **Use Reset Yaw**: If yaw drifts too much during playback
6. **Save your mappings**: Write down your joint mappings for reuse

## Next Features (Future Work)

If you want to extend this app:
- Export joint angles as CSV
- URDF mesh loading with proper hierarchy
- Multi-speed playback (e.g., rewind)
- Frame export as images/animation
- Search/filter specific frames
- Comparison of two logs
- Real-time data streaming

## Success Criteria

You'll know it's working when:
- [x] App opens in browser without errors
- [x] URDF loads and shows joint list
- [x] CSV loads and shows frame count
- [x] You can map dof_pos to joints
- [x] Robot appears in 3D view as joint capsules
- [x] Play button advances frames
- [x] Frame slider works
- [x] Camera orbit/zoom works
- [x] Info panel shows frame data

## Get Help

If you encounter issues:
1. Check browser console (F12 → Console tab) for errors
2. Try with sample data first (provided URDF and CSV)
3. Read README.md and QUICK_START.md
4. Check common questions in Troubleshooting section above

**You're ready to go!** 🚀

```powershell
npm run dev
```

Enjoy your robot debugging!
