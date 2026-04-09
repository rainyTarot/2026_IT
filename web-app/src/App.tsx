import React, { useState, useEffect } from 'react';
import { FileUploadPanel } from './components/FileUploadPanel';
import { Viewer } from './components/Viewer';
import { Controls } from './components/Controls';
import { JointMappingPanel } from './components/JointMappingPanel';
import { InfoPanel } from './components/InfoPanel';
import { parseCSV, getCSVValue } from './lib/csvParser';
import { parseURDF, getMovableJointNames } from './lib/urdfParser';
import { usePlayback } from './hooks/usePlayback';
import { CSVRow, JointMapping, URDFJoint } from './types/index';
import style from './App.module.css';

export const App: React.FC = () => {
  const [urdfModel, setURDFModel] = useState<{ joints: URDFJoint[] } | null>(null);
  const [csvData, setCSVData] = useState<CSVRow[] | null>(null);
  const [jointMappings, setJointMappings] = useState<JointMapping[]>([]);
  const [error, setError] = useState<string>('');
  const [urdfFilename, setURDFFilename] = useState<string>('');
  const [csvFilename, setCSVFilename] = useState<string>('');
  const [selectedJointName, setSelectedJointName] = useState<string | null>(null);

  const playback = usePlayback(csvData, jointMappings);
  const jointAngles = playback.getJointAngles();

  // Extract velocity and torque for selected joint
  const getJointVelocities = (): Map<string, number> => {
    const velocities = new Map<string, number>();
    if (!csvData || csvData.length === 0) return velocities;

    const row = csvData[Math.min(playback.currentFrame, csvData.length - 1)];
    for (let i = 0; i < 10; i++) {
      velocities.set(`dof_${i}`, getCSVValue(row, `dof_vel_${i}`));
    }
    return velocities;
  };

  const getJointTorques = (): Map<string, number> => {
    const torques = new Map<string, number>();
    if (!csvData || csvData.length === 0) return torques;

    const row = csvData[Math.min(playback.currentFrame, csvData.length - 1)];
    for (let i = 0; i < 10; i++) {
      torques.set(`dof_${i}`, getCSVValue(row, `dof_torque_${i}`));
    }
    return torques;
  };

  const handleURDFLoaded = async (content: string, filename: string) => {
    try {
      setError('');
      const parsed = parseURDF(content);
      setURDFModel(parsed);
      setURDFFilename(filename);

      // Initialize joint mappings (10 dof_pos slots)
      const newMappings: JointMapping[] = [];
      for (let i = 0; i < 10; i++) {
        newMappings.push({
          dofIndex: i,
          urdfJointName: i < parsed.joints.length ? parsed.joints[i].name : null,
          signFlip: false,
          angleOffset: 0
        });
      }
      setJointMappings(newMappings);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setError(`URDF Load Error: ${msg}`);
      setURDFModel(null);
    }
  };

  const handleCSVLoaded = async (content: string, filename: string) => {
    try {
      setError('');
      const data = await parseCSV(content);
      if (data.length === 0) {
        throw new Error('CSV file is empty');
      }
      setCSVData(data);
      setCSVFilename(filename);
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      setError(`CSV Load Error: ${msg}`);
      setCSVData(null);
    }
  };

  const handleMappingChange = (dofIndex: number, mapping: JointMapping) => {
    const newMappings = [...jointMappings];
    newMappings[dofIndex] = mapping;
    setJointMappings(newMappings);
  };

  const currentRow =
    csvData && csvData.length > 0
      ? csvData[Math.min(playback.currentFrame, csvData.length - 1)]
      : null;

  return (
    <div className={style.container}>
      <header className={style.header}>
        <h1>🤖 Robot Motion Replay</h1>
        <p>Load a URDF and observation CSV to replay robot motion</p>
      </header>

      <div className={style.mainLayout}>
        <div className={style.leftPanel}>
          <FileUploadPanel
            onURDFLoaded={handleURDFLoaded}
            onCSVLoaded={handleCSVLoaded}
            urdfFilename={urdfFilename}
            csvFilename={csvFilename}
            error={error}
          />

          {urdfModel && (
            <JointMappingPanel
              urdfJoints={urdfModel.joints}
              mappings={jointMappings}
              onMappingChange={handleMappingChange}
            />
          )}

          <InfoPanel
            currentRow={currentRow}
            baseOrientation={playback.baseOrientation}
            selectedJointName={selectedJointName}
            jointAngles={jointAngles}
            jointVelocities={getJointVelocities()}
            jointTorques={getJointTorques()}
          />
        </div>

        <div className={style.centerPanel}>
          {urdfModel ? (
            <Viewer
              urdfJoints={urdfModel.joints}
              jointAngles={jointAngles}
              baseOrientation={playback.baseOrientation}
              jointMappings={jointMappings}
            />
          ) : (
            <div className={style.placeholder}>
              <p>Load a URDF file to start</p>
            </div>
          )}
        </div>

        <div className={style.rightPanel}>
          <Controls
            isPlaying={playback.isPlaying}
            onPlayPause={playback.togglePlayPause}
            currentFrame={playback.currentFrame}
            totalFrames={playback.csvData.length}
            onFrameChange={playback.setCurrentFrame}
            speed={playback.speed}
            onSpeedChange={playback.setSpeed}
            dt={playback.dt}
            onDtChange={playback.setDt}
            onResetYaw={playback.resetYaw}
          />
        </div>
      </div>
    </div>
  );
};
