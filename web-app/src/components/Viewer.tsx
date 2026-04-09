import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { JointMapping, URDFJoint } from '../types/index';

interface ViewerProps {
  urdfJoints: URDFJoint[];
  jointAngles: Map<string, number>; // joint name -> angle in radians
  baseOrientation: { roll: number; pitch: number; yaw: number };
  jointMappings: JointMapping[];
}

export const Viewer: React.FC<ViewerProps> = ({
  urdfJoints,
  jointAngles,
  baseOrientation,
  jointMappings
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<THREE.Scene | null>(null);
  const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
  const rendererRef = useRef<THREE.WebGLRenderer | null>(null);
  const rootGroupRef = useRef<THREE.Group | null>(null);
  const jointGroupsRef = useRef<Map<string, THREE.Group>>(new Map());

  // Initialize Three.js scene
  useEffect(() => {
    if (!containerRef.current) return;

    // Scene setup
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1a1a1a);
    sceneRef.current = scene;

    // Camera setup
    const width = containerRef.current.clientWidth;
    const height = containerRef.current.clientHeight;
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.01, 1000);
    camera.position.set(1, 1, 1);
    camera.lookAt(0, 0, 0);
    cameraRef.current = camera;

    // Renderer setup
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);
    containerRef.current.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);

    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.6);
    directionalLight.position.set(5, 5, 5);
    scene.add(directionalLight);

    // Create root group for robot base
    const rootGroup = new THREE.Group();
    scene.add(rootGroup);
    rootGroupRef.current = rootGroup;

    // Add axis helper
    const axesHelper = new THREE.AxesHelper(0.3);
    rootGroup.add(axesHelper);

    // Create fallback visualization: simple joint hierarchy
    urdfJoints.forEach((joint, index) => {
      const group = new THREE.Group();
      rootGroup.add(group);
      jointGroupsRef.current.set(joint.name, group);

      // Create a simple cylinder to represent the joint
      const geometry = new THREE.CapsuleGeometry(0.05, 0.15, 4, 8);
      const material = new THREE.MeshStandardMaterial({
        color: 0x00aa88,
        metalness: 0.3,
        roughness: 0.7
      });
      const mesh = new THREE.Mesh(geometry, material);
      
      // Space joints along Y axis for visibility
      mesh.position.y = index * 0.2;
      group.add(mesh);

      // Add a label for the joint
      const canvas = document.createElement('canvas');
      canvas.width = 256;
      canvas.height = 64;
      const ctx = canvas.getContext('2d');
      if (ctx) {
        ctx.fillStyle = 'white';
        ctx.font = '48px Arial';
        ctx.fillText(joint.name, 10, 50);
      }
      const texture = new THREE.CanvasTexture(canvas);
      const labelGeometry = new THREE.PlaneGeometry(0.5, 0.1);
      const labelMaterial = new THREE.MeshBasicMaterial({ map: texture });
      const labelMesh = new THREE.Mesh(labelGeometry, labelMaterial);
      labelMesh.position.z = 0.2;
      group.add(labelMesh);
    });

    // OrbitControls-like manual camera control
    let isDragging = false;
    let previousMousePosition = { x: 0, y: 0 };

    renderer.domElement.addEventListener('mousedown', (e) => {
      isDragging = true;
      previousMousePosition = { x: e.clientX, y: e.clientY };
    });

    renderer.domElement.addEventListener('mousemove', (e) => {
      if (isDragging) {
        const deltaX = e.clientX - previousMousePosition.x;
        const deltaY = e.clientY - previousMousePosition.y;

        // Rotate camera around the scene
        const radius = camera.position.length();
        const theta = Math.atan2(camera.position.z, camera.position.x) + deltaX * 0.01;
        const phi = Math.acos(camera.position.y / radius) + deltaY * 0.01;

        const constrainedPhi = Math.max(0.1, Math.min(Math.PI - 0.1, phi));

        camera.position.x = radius * Math.sin(constrainedPhi) * Math.cos(theta);
        camera.position.y = radius * Math.cos(constrainedPhi);
        camera.position.z = radius * Math.sin(constrainedPhi) * Math.sin(theta);
        camera.lookAt(0, 0, 0);

        previousMousePosition = { x: e.clientX, y: e.clientY };
      }
    });

    renderer.domElement.addEventListener('mouseup', () => {
      isDragging = false;
    });

    renderer.domElement.addEventListener('wheel', (e) => {
      e.preventDefault();
      const factor = e.deltaY > 0 ? 1.1 : 0.9;
      const pos = camera.position;
      const distance = Math.sqrt(pos.x * pos.x + pos.y * pos.y + pos.z * pos.z);
      const newDistance = Math.max(0.5, Math.min(10, distance * factor));
      const scale = newDistance / distance;
      camera.position.multiplyScalar(scale);
    });

    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate);
      renderer.render(scene, camera);
    };
    animate();

    // Handle window resize
    const handleResize = () => {
      if (!containerRef.current) return;
      const w = containerRef.current.clientWidth;
      const h = containerRef.current.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      renderer.domElement.remove();
    };
  }, [urdfJoints]);

  // Update robot state (positions and orientations)
  useEffect(() => {
    if (!rootGroupRef.current) return;

    // Update base orientation
    const quat = new THREE.Quaternion();
    quat.setFromEuler(
      new THREE.Euler(baseOrientation.roll, baseOrientation.pitch, baseOrientation.yaw, 'XYZ')
    );
    rootGroupRef.current.quaternion.copy(quat);

    // Update joint angles
    jointMappings.forEach((mapping) => {
      if (!mapping.urdfJointName) return;

      const group = jointGroupsRef.current.get(mapping.urdfJointName);
      if (!group) return;

      let angle = jointAngles.get(mapping.urdfJointName) || 0;
      if (mapping.signFlip) angle = -angle;
      angle += mapping.angleOffset;

      // Get the joint axis (default to Z if not specified)
      const joint = urdfJoints.find(j => j.name === mapping.urdfJointName);
      const axis = joint?.axis || [0, 0, 1];

      // Apply rotation around joint axis
      group.quaternion.setFromAxisAngle(
        new THREE.Vector3(axis[0], axis[1], axis[2]).normalize(),
        angle
      );
    });
  }, [jointAngles, baseOrientation, jointMappings, urdfJoints]);

  return (
    <div
      ref={containerRef}
      style={{
        width: '100%',
        height: '100%',
        margin: 0,
        padding: 0,
        overflow: 'hidden'
      }}
    />
  );
};
