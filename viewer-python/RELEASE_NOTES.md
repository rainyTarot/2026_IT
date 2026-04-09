# Robot Motion Replay Viewer

## Included in this build

- Panda3D-based Windows viewer packaged as `RobotMotionReplay.exe`
- Bundled default project data for `projects/bipedal_robot`
- DOF joint playback for:
  - `pelvis_L`, `pelvis_R`, `thigh_L`, `thigh_R`, `calf_L`, `calf_R`, `ankle_L`, `ankle_R`, `foot_L`, `foot_R`
- Roll/pitch reconstruction from `projected_gravity_*`
- Integrated yaw from `base_ang_vel_2`
- Improved default camera framing and brighter lighting

## Asset

- `RobotMotionReplay-win64.zip`

## Notes

- The executable is built for Windows x64.
- The packaged app expects the bundled `projects/bipedal_robot` data that ships inside the distribution folder.
