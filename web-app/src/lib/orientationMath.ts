/**
 * Compute base roll and pitch from projected gravity vector.
 * 
 * projected_gravity is the gravity vector expressed in the robot base frame.
 * We use it to recover roll and pitch angles using standard atan2 calculations.
 * 
 * Assumes typical gravity magnitude of ~9.81 m/s^2 (normalized to 1.0 in this context).
 */
export function computeRollPitchFromGravity(
  gravityX: number,
  gravityY: number,
  gravityZ: number
): { roll: number; pitch: number } {
  // Normalize the gravity vector for numerical stability
  const magnitude = Math.sqrt(gravityX * gravityX + gravityY * gravityY + gravityZ * gravityZ);
  const gx = magnitude > 1e-6 ? gravityX / magnitude : 0;
  const gy = magnitude > 1e-6 ? gravityY / magnitude : 0;
  const gz = magnitude > 1e-6 ? gravityZ / magnitude : 1;

  // Roll: rotation around X-axis
  // From g_y and g_z: roll = atan2(g_y, g_z)
  const roll = Math.atan2(gy, gz);

  // Pitch: rotation around Y-axis
  // From g_x (after removing effect of roll): pitch = -atan2(g_x, sqrt(g_y^2 + g_z^2))
  const pitch = -Math.atan2(gx, Math.sqrt(gy * gy + gz * gz));

  return { roll, pitch };
}

/**
 * Integrate yaw angular velocity to update yaw angle.
 * 
 * This is a simple integration: yaw[t] = yaw[t-1] + ang_vel_z * dt
 * Note: This yaw is approximate and may drift over time.
 */
export function integrateYaw(
  prevYaw: number,
  angularVelocityZ: number,
  dt: number
): number {
  return prevYaw + angularVelocityZ * dt;
}

/**
 * Convert roll, pitch, yaw (Euler angles) to a THREE.js Quaternion representation.
 * Uses ZYX (yaw-pitch-roll) Euler order.
 */
export function eulerToQuaternion(roll: number, pitch: number, yaw: number) {
  // Using ZYX order (yaw around Z, pitch around Y, roll around X)
  const cy = Math.cos(yaw * 0.5);
  const sy = Math.sin(yaw * 0.5);
  const cp = Math.cos(pitch * 0.5);
  const sp = Math.sin(pitch * 0.5);
  const cr = Math.cos(roll * 0.5);
  const sr = Math.sin(roll * 0.5);

  const qw = cr * cp * cy + sr * sp * sy;
  const qx = sr * cp * cy - cr * sp * sy;
  const qy = cr * sp * cy + sr * cp * sy;
  const qz = cr * cp * sy - sr * sp * cy;

  return { x: qx, y: qy, z: qz, w: qw };
}
