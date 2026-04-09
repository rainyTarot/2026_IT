import { useEffect, useRef, useState } from 'react';
import { CSVRow, JointMapping, PlaybackState } from '../types/index';
import { computeRollPitchFromGravity, integrateYaw } from '../lib/orientationMath';
import { getCSVValue } from '../lib/csvParser';

export interface UsePlaybackReturn extends PlaybackState {
  setCurrentFrame: (frame: number) => void;
  togglePlayPause: () => void;
  setSpeed: (speed: number) => void;
  setDt: (dt: number) => void;
  resetYaw: () => void;
  getJointAngles: () => Map<string, number>;
}

export function usePlayback(
  csvData: CSVRow[] | null,
  jointMappings: JointMapping[]
): UsePlaybackReturn {
  const [currentFrame, setCurrentFrame] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [dt, setDt] = useState(0.02); // 50 Hz
  const [baseOrientation, setBaseOrientation] = useState({
    roll: 0,
    pitch: 0,
    yaw: 0
  });

  const yawRef = useRef(0);
  const frameTimerRef = useRef<number | null>(null);

  // Initialize or reset when CSV changes
  useEffect(() => {
    setCurrentFrame(0);
    setIsPlaying(false);
    yawRef.current = 0;
    setBaseOrientation({ roll: 0, pitch: 0, yaw: 0 });
  }, [csvData]);

  // Playback loop
  useEffect(() => {
    if (!isPlaying || !csvData || csvData.length === 0) {
      if (frameTimerRef.current !== null) {
        clearInterval(frameTimerRef.current);
        frameTimerRef.current = null;
      }
      return;
    }

    const frameTime = (1 / 50) * (1 / speed) * 1000; // 50 Hz is base freq, adjust by speed

    frameTimerRef.current = window.setInterval(() => {
      setCurrentFrame((prev) => {
        const nextFrame = prev + 1;
        if (nextFrame >= csvData.length) {
          setIsPlaying(false);
          return prev;
        }
        return nextFrame;
      });
    }, frameTime);

    return () => {
      if (frameTimerRef.current !== null) {
        clearInterval(frameTimerRef.current);
        frameTimerRef.current = null;
      }
    };
  }, [isPlaying, csvData, speed]);

  // Update robot state when frame changes
  useEffect(() => {
    if (!csvData || csvData.length === 0) return;

    const row = csvData[Math.min(currentFrame, csvData.length - 1)];

    // Update base orientation from gravity
    const gx = getCSVValue(row, 'projected_gravity_0');
    const gy = getCSVValue(row, 'projected_gravity_1');
    const gz = getCSVValue(row, 'projected_gravity_2');

    const { roll, pitch } = computeRollPitchFromGravity(gx, gy, gz);

    // Integrate yaw from angular velocity
    const angVelZ = getCSVValue(row, 'base_ang_vel_2');
    yawRef.current = integrateYaw(yawRef.current, angVelZ, dt);

    setBaseOrientation({ roll, pitch, yaw: yawRef.current });
  }, [currentFrame, csvData, dt]);

  const getJointAngles = (): Map<string, number> => {
    const angles = new Map<string, number>();

    if (!csvData || csvData.length === 0) return angles;

    const row = csvData[Math.min(currentFrame, csvData.length - 1)];

    jointMappings.forEach((mapping) => {
      if (!mapping.urdfJointName) return;

      // Get dof_pos value from CSV
      const columnName = `dof_pos_${mapping.dofIndex}`;
      let angle = getCSVValue(row, columnName);

      // Apply sign flip and offset
      if (mapping.signFlip) angle = -angle;
      angle += mapping.angleOffset;

      angles.set(mapping.urdfJointName, angle);
    });

    return angles;
  };

  return {
    csvData: csvData || [],
    currentFrame,
    isPlaying,
    speed,
    dt,
    baseOrientation,
    setCurrentFrame,
    togglePlayPause: () => setIsPlaying(!isPlaying),
    setSpeed,
    setDt,
    resetYaw: () => {
      yawRef.current = 0;
      setBaseOrientation((prev) => ({ ...prev, yaw: 0 }));
    },
    getJointAngles
  };
}
