export interface CSVRow {
  [key: string]: string | number;
  base_ang_vel_0?: number;
  base_ang_vel_1?: number;
  base_ang_vel_2?: number;
  projected_gravity_0?: number;
  projected_gravity_1?: number;
  projected_gravity_2?: number;
  commands_0?: number;
  commands_1?: number;
  commands_2?: number;
  dof_pos_0?: number;
  dof_pos_1?: number;
  dof_pos_2?: number;
  dof_pos_3?: number;
  dof_pos_4?: number;
  dof_pos_5?: number;
  dof_pos_6?: number;
  dof_pos_7?: number;
  dof_pos_8?: number;
  dof_pos_9?: number;
  dof_vel_0?: number;
  dof_vel_1?: number;
  dof_vel_2?: number;
  dof_vel_3?: number;
  dof_vel_4?: number;
  dof_vel_5?: number;
  dof_vel_6?: number;
  dof_vel_7?: number;
  dof_vel_8?: number;
  dof_vel_9?: number;
  dof_torque_0?: number;
  dof_torque_1?: number;
  dof_torque_2?: number;
  dof_torque_3?: number;
  dof_torque_4?: number;
  dof_torque_5?: number;
  dof_torque_6?: number;
  dof_torque_7?: number;
  dof_torque_8?: number;
  dof_torque_9?: number;
}

export interface JointMapping {
  dofIndex: number; // 0-9
  urdfJointName: string | null; // null means unmapped
  signFlip: boolean;
  angleOffset: number;
}

export interface URDFJoint {
  name: string;
  type: 'revolute' | 'prismatic' | 'fixed' | 'continuous';
  lowerLimit?: number;
  upperLimit?: number;
  axis?: [number, number, number];
}

export interface PlaybackState {
  csvData: CSVRow[];
  currentFrame: number;
  isPlaying: boolean;
  speed: number; // playback speed multiplier
  dt: number; // timestep in seconds, default 0.02
  baseOrientation: {
    roll: number;
    pitch: number;
    yaw: number; // integrated from base_ang_vel_2
  };
}
