import React from 'react';
import { JointMapping, URDFJoint } from '../types/index';
import style from './JointMappingPanel.module.css';

interface JointMappingPanelProps {
  urdfJoints: URDFJoint[];
  mappings: JointMapping[];
  onMappingChange: (dofIndex: number, mapping: JointMapping) => void;
}

export const JointMappingPanel: React.FC<JointMappingPanelProps> = ({
  urdfJoints,
  mappings,
  onMappingChange
}) => {
  const handleJointSelect = (dofIndex: number, jointName: string | null) => {
    const mapping = { ...mappings[dofIndex] };
    mapping.urdfJointName = jointName;
    onMappingChange(dofIndex, mapping);
  };

  const handleSignFlip = (dofIndex: number) => {
    const mapping = { ...mappings[dofIndex] };
    mapping.signFlip = !mapping.signFlip;
    onMappingChange(dofIndex, mapping);
  };

  const handleOffsetChange = (dofIndex: number, offset: number) => {
    const mapping = { ...mappings[dofIndex] };
    mapping.angleOffset = offset;
    onMappingChange(dofIndex, mapping);
  };

  return (
    <div className={style.container}>
      <h3>Joint Mapping (dof_pos_* → URDF joints)</h3>
      <div className={style.scrollable}>
        {mappings.map((mapping, dofIndex) => (
          <div key={dofIndex} className={style.row}>
            <div className={style.label}>dof_pos_{dofIndex}:</div>

            <select
              value={mapping.urdfJointName || ''}
              onChange={(e) => handleJointSelect(dofIndex, e.target.value || null)}
              className={style.select}
            >
              <option value="">-- Unmapped --</option>
              {urdfJoints.map((joint) => (
                <option key={joint.name} value={joint.name}>
                  {joint.name}
                </option>
              ))}
            </select>

            <label className={style.checkboxLabel}>
              <input
                type="checkbox"
                checked={mapping.signFlip}
                onChange={() => handleSignFlip(dofIndex)}
              />
              Flip sign
            </label>

            <label className={style.offsetLabel}>
              Offset:
              <input
                type="number"
                min="-3.14159"
                max="3.14159"
                step="0.01"
                value={mapping.angleOffset.toFixed(2)}
                onChange={(e) => handleOffsetChange(dofIndex, parseFloat(e.target.value))}
                className={style.numberInput}
              />
            </label>
          </div>
        ))}
      </div>
    </div>
  );
};
