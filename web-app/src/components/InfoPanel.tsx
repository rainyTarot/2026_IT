import React from 'react';
import { CSVRow } from '../types/index';
import style from './InfoPanel.module.css';

interface InfoPanelProps {
  currentRow: CSVRow | null;
  baseOrientation: { roll: number; pitch: number; yaw: number };
  selectedJointName: string | null;
  jointAngles: Map<string, number>;
  jointVelocities: Map<string, number>;
  jointTorques: Map<string, number>;
}

export const InfoPanel: React.FC<InfoPanelProps> = ({
  currentRow,
  baseOrientation,
  selectedJointName,
  jointAngles,
  jointVelocities,
  jointTorques
}) => {
  const formatNumber = (n: number, decimals: number = 4) => n.toFixed(decimals);

  return (
    <div className={style.container}>
      <h3>Current Frame Data</h3>

      {currentRow && (
        <>
          <div className={style.section}>
            <h4>Projected Gravity</h4>
            <div className={style.row}>
              <span>X:</span>
              <span>{formatNumber(currentRow.projected_gravity_0 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>Y:</span>
              <span>{formatNumber(currentRow.projected_gravity_1 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>Z:</span>
              <span>{formatNumber(currentRow.projected_gravity_2 || 0)}</span>
            </div>
          </div>

          <div className={style.section}>
            <h4>Base Angular Velocity</h4>
            <div className={style.row}>
              <span>X:</span>
              <span>{formatNumber(currentRow.base_ang_vel_0 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>Y:</span>
              <span>{formatNumber(currentRow.base_ang_vel_1 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>Z:</span>
              <span>{formatNumber(currentRow.base_ang_vel_2 || 0)}</span>
            </div>
          </div>

          <div className={style.section}>
            <h4>Base Orientation (reconstructed)</h4>
            <div className={style.row}>
              <span>Roll:</span>
              <span>{formatNumber(baseOrientation.roll)} rad</span>
            </div>
            <div className={style.row}>
              <span>Pitch:</span>
              <span>{formatNumber(baseOrientation.pitch)} rad</span>
            </div>
            <div className={style.row}>
              <span>Yaw:</span>
              <span>{formatNumber(baseOrientation.yaw)} rad</span>
            </div>
          </div>

          <div className={style.section}>
            <h4>Commands</h4>
            <div className={style.row}>
              <span>0:</span>
              <span>{formatNumber(currentRow.commands_0 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>1:</span>
              <span>{formatNumber(currentRow.commands_1 || 0)}</span>
            </div>
            <div className={style.row}>
              <span>2:</span>
              <span>{formatNumber(currentRow.commands_2 || 0)}</span>
            </div>
          </div>

          {selectedJointName && (
            <div className={style.section}>
              <h4>Selected Joint: {selectedJointName}</h4>
              <div className={style.row}>
                <span>Angle:</span>
                <span>
                  {formatNumber(jointAngles.get(selectedJointName) || 0)} rad
                </span>
              </div>
              <div className={style.row}>
                <span>Velocity:</span>
                <span>
                  {formatNumber(jointVelocities.get(selectedJointName) || 0)} rad/s
                </span>
              </div>
              <div className={style.row}>
                <span>Torque:</span>
                <span>
                  {formatNumber(jointTorques.get(selectedJointName) || 0)} Nm
                </span>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
};
