import { URDFJoint } from '../types/index';

export interface URDFModel {
  joints: URDFJoint[];
  links: { name: string }[];
}

/**
 * Parse URDF XML string and extract movable joints.
 * Returns an array of joint definitions.
 */
export function parseURDF(urdfContent: string): URDFModel {
  try {
    const parser = new DOMParser();
    const doc = parser.parseFromString(urdfContent, 'application/xml');

    if (doc.documentElement.nodeName === 'parsererror') {
      throw new Error('Invalid XML in URDF');
    }

    const joints: URDFJoint[] = [];
    const links: { name: string }[] = [];

    // Parse links
    const linkElements = doc.querySelectorAll('link');
    linkElements.forEach((linkEl) => {
      const name = linkEl.getAttribute('name');
      if (name) {
        links.push({ name });
      }
    });

    // Parse joints
    const jointElements = doc.querySelectorAll('joint');
    jointElements.forEach((jointEl) => {
      const name = jointEl.getAttribute('name');
      const type = jointEl.getAttribute('type');

      if (!name || !type) return;

      // Extract joint limits
      const limitEl = jointEl.querySelector('limit');
      const lowerLimit = limitEl ? parseFloat(limitEl.getAttribute('lower') || '0') : undefined;
      const upperLimit = limitEl ? parseFloat(limitEl.getAttribute('upper') || '0') : undefined;

      // Extract axis
      const axisEl = jointEl.querySelector('axis');
      const axisStr = axisEl ? axisEl.getAttribute('xyz') || '0 0 1' : '0 0 1';
      const axis = axisStr.split(' ').map(s => parseFloat(s)) as [number, number, number];

      // Only include movable joints (not fixed)
      if (type !== 'fixed') {
        joints.push({
          name,
          type: type as 'revolute' | 'prismatic' | 'continuous',
          lowerLimit: isFinite(lowerLimit) ? lowerLimit : undefined,
          upperLimit: isFinite(upperLimit) ? upperLimit : undefined,
          axis
        });
      }
    });

    return { joints, links };
  } catch (error) {
    throw new Error(`URDF parsing failed: ${error instanceof Error ? error.message : String(error)}`);
  }
}

/**
 * Get the list of movable joint names from the parsed URDF.
 */
export function getMovableJointNames(urdfModel: URDFModel): string[] {
  return urdfModel.joints.map(j => j.name);
}
