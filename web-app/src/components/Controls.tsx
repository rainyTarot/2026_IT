import React from 'react';
import style from './Controls.module.css';

interface ControlsProps {
  isPlaying: boolean;
  onPlayPause: () => void;
  currentFrame: number;
  totalFrames: number;
  onFrameChange: (frame: number) => void;
  speed: number;
  onSpeedChange: (speed: number) => void;
  dt: number;
  onDtChange: (dt: number) => void;
  onResetYaw: () => void;
}

export const Controls: React.FC<ControlsProps> = ({
  isPlaying,
  onPlayPause,
  currentFrame,
  totalFrames,
  onFrameChange,
  speed,
  onSpeedChange,
  dt,
  onDtChange,
  onResetYaw
}) => {
  return (
    <div className={style.container}>
      <div className={style.row}>
        <button
          className={style.button}
          onClick={onPlayPause}
          title={isPlaying ? 'Pause' : 'Play'}
        >
          {isPlaying ? '⏸' : '▶'}
        </button>

        <div className={style.frameDisplay}>
          Frame: <span>{currentFrame}</span> / <span>{totalFrames}</span>
        </div>

        <input
          type="range"
          min="0"
          max={Math.max(0, totalFrames - 1)}
          value={currentFrame}
          onChange={(e) => onFrameChange(parseInt(e.target.value, 10))}
          className={style.slider}
          title="Frame slider"
        />
      </div>

      <div className={style.row}>
        <label>
          Speed:
          <input
            type="number"
            min="0.1"
            max="5"
            step="0.1"
            value={speed.toFixed(1)}
            onChange={(e) => onSpeedChange(Math.max(0.1, parseFloat(e.target.value)))}
            className={style.numberInput}
          />
          x
        </label>

        <label>
          Timestep (s):
          <input
            type="number"
            min="0.001"
            step="0.001"
            value={dt.toFixed(4)}
            onChange={(e) => onDtChange(Math.max(0.001, parseFloat(e.target.value)))}
            className={style.numberInput}
          />
        </label>

        <button className={style.button} onClick={onResetYaw} title="Reset integrated yaw to zero">
          Reset Yaw
        </button>
      </div>
    </div>
  );
};
