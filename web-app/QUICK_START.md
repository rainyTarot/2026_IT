# Quick Start Guide (Windows)

## TL;DR

1. **Install Node.js**: Download from https://nodejs.org/ (LTS version)
2. **Open PowerShell or Command Prompt** in this directory
3. **Run setup**:
   ```
   npm install
   npm run dev
   ```
4. **Browser opens automatically** at http://localhost:5173

## Step-by-step

### Step 1: Install Node.js
- Go to https://nodejs.org/
- Download the **LTS (Long Term Support)** version
- Run the installer and follow the prompts
- Restart your computer (recommended)

### Step 2: Open Command Line
- Press `Win+R`, type `powershell`, press Enter
- Or: search for "Command Prompt" and open it

### Step 3: Navigate to Project

Download or extract this project somewhere, then navigate to it:

```powershell
cd C:\Users\YourName\Downloads\robot-motion-replay
```

(Change the path to wherever you extracted the project)

### Step 4: Install Dependencies

```powershell
npm install
```

Wait for this to finish (1-2 minutes).

### Step 5: Start the App

```powershell
npm run dev
```

Your browser should open automatically at `http://localhost:5173`

If not, manually visit: http://localhost:5173

### Step 6: Load Your Data

1. Click **📁 Load URDF** → select your `.urdf` file
2. Click **📁 Load CSV** → select your `.csv` observation log
3. The **Joint Mapping** panel appears automatically
4. Map `dof_pos_0..9` to URDF joints using the dropdowns
5. Click **▶** to play the motion

## Building for Release

To create an optimized production version:

```powershell
npm run build
```

The `dist/` folder will contain your app (can be hosted anywhere static files are served).

## Troubleshooting

### "npm is not recognized"
- Node.js was not installed correctly or not restarted after install
- Reinstall Node.js and restart your computer

### "URDF loading fails"
- Check the URDF file is valid XML
- Try a minimal test URDF first

### "CSV loading fails"
- Check CSV column names match: `projected_gravity_0`, `dof_pos_0`, etc.
- Try opening the CSV in Excel to verify format

### "App is slow / laggy"
- Reduce the number of CSV rows (split large logs)
- Lower your browser resolution or graphics settings

## For Development

Edit files in `src/` and save. The app auto-refreshes.

Key files:
- `src/App.tsx` - main layout
- `src/components/Viewer.tsx` - 3D rendering
- `src/lib/orientationMath.ts` - gravity to orientation math
- `src/lib/csvParser.ts` - CSV parsing
- `src/lib/urdfParser.ts` - URDF parsing
