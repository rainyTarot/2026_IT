#!/usr/bin/env python3
"""
Robot Motion Replay - Python Viewer (Matplotlib Threading Edition)
Simple 3D visualization with auto-play support
"""

import os
import sys

# Must set backend before importing pyplot
import matplotlib
matplotlib.use('TkAgg')

import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection
from typing import Dict, List, Tuple, Optional
import math
import trimesh
import threading
import time
from threading import RLock
import json

# ============================================================================
# URDF Parser
# ============================================================================

class URDFLink:
    def __init__(self, name: str):
        self.name = name
        self.mesh_file = None
        self.mesh_scale = [1.0, 1.0, 1.0]
        self.origin_xyz = [0, 0, 0]
        self.origin_rpy = [0, 0, 0]

class URDFJoint:
    def __init__(self, name: str, parent: str, child: str):
        self.name = name
        self.parent = parent
        self.child = child
        self.joint_type = None
        self.origin_xyz = [0, 0, 0]
        self.origin_rpy = [0, 0, 0]
        self.axis = [0, 0, 1]
        self.lower = -math.pi
        self.upper = math.pi

class URDFParser:
    def __init__(self, urdf_file: str):
        self.urdf_file = urdf_file
        self.project_dir = os.path.dirname(urdf_file)
        self.links: Dict[str, URDFLink] = {}
        self.joints: Dict[str, URDFJoint] = {}
        self.root_link = None
        self.parse()
    
    def parse(self):
        tree = ET.parse(self.urdf_file)
        root = tree.getroot()
        
        # Parse links
        for link_elem in root.findall('link'):
            link_name = link_elem.get('name')
            link = URDFLink(link_name)
            
            visual = link_elem.find('visual')
            if visual is not None:
                origin = visual.find('origin')
                if origin is not None:
                    link.origin_xyz = [float(x) for x in origin.get('xyz', '0 0 0').split()]
                    link.origin_rpy = [float(x) for x in origin.get('rpy', '0 0 0').split()]
                
                geometry = visual.find('geometry')
                if geometry is not None:
                    mesh = geometry.find('mesh')
                    if mesh is not None:
                        mesh_filename = mesh.get('filename')
                        mesh_filename = mesh_filename.replace('package://', '')
                        mesh_path = os.path.join(self.project_dir, mesh_filename)
                        if os.path.exists(mesh_path):
                            link.mesh_file = mesh_path
                        scale_attr = mesh.get('scale', '1 1 1')
                        link.mesh_scale = [float(x) for x in scale_attr.split()]
            
            self.links[link_name] = link
        
        # Parse joints
        for joint_elem in root.findall('joint'):
            joint_name = joint_elem.get('name')
            joint_type = joint_elem.get('type')
            
            parent_elem = joint_elem.find('parent')
            child_elem = joint_elem.find('child')
            
            if parent_elem is None or child_elem is None:
                continue
            
            parent = parent_elem.get('link')
            child = child_elem.get('link')
            
            joint = URDFJoint(joint_name, parent, child)
            joint.joint_type = joint_type
            
            origin = joint_elem.find('origin')
            if origin is not None:
                joint.origin_xyz = [float(x) for x in origin.get('xyz', '0 0 0').split()]
                joint.origin_rpy = [float(x) for x in origin.get('rpy', '0 0 0').split()]
            
            axis = joint_elem.find('axis')
            if axis is not None:
                joint.axis = [float(x) for x in axis.get('xyz', '0 0 1').split()]
            
            limit = joint_elem.find('limit')
            if limit is not None:
                joint.lower = float(limit.get('lower', -math.pi))
                joint.upper = float(limit.get('upper', math.pi))
            
            self.joints[joint_name] = joint
        
        # Find root link
        child_links = set(j.child for j in self.joints.values())
        parent_links = set(j.parent for j in self.joints.values())
        root_candidates = parent_links - child_links
        if root_candidates:
            self.root_link = list(root_candidates)[0]
    
    def get_movable_joints(self) -> List[str]:
        """Return non-fixed joints"""
        movable = []
        for name, joint in self.joints.items():
            if joint.joint_type not in ['fixed', 'floating']:
                movable.append(name)
        return sorted(movable)

# ============================================================================
# Orientation Math
# ============================================================================

def compute_roll_pitch_from_gravity(gravity: np.ndarray) -> Tuple[float, float]:
    """Compute roll/pitch from gravity vector"""
    gx, gy, gz = gravity
    roll = math.atan2(gy, gz)
    pitch = math.atan2(-gx, math.sqrt(gy**2 + gz**2))
    return roll, pitch

def rotation_matrix_from_rpy(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Create 3D rotation matrix from roll, pitch, yaw"""
    # Roll (X-axis rotation)
    Rx = np.array([
        [1, 0, 0],
        [0, math.cos(roll), -math.sin(roll)],
        [0, math.sin(roll), math.cos(roll)]
    ])
    
    # Pitch (Y-axis rotation)
    Ry = np.array([
        [math.cos(pitch), 0, math.sin(pitch)],
        [0, 1, 0],
        [-math.sin(pitch), 0, math.cos(pitch)]
    ])
    
    # Yaw (Z-axis rotation)
    Rz = np.array([
        [math.cos(yaw), -math.sin(yaw), 0],
        [math.sin(yaw), math.cos(yaw), 0],
        [0, 0, 1]
    ])
    
    # Combined: Rz * Ry * Rx
    return Rz @ Ry @ Rx
# ============================================================================
# Robot Viewer (Matplotlib)
# ============================================================================

class RobotViewer:
    def __init__(self, project_dir: str, config_file: str = 'config.json'):
        self.render_lock = RLock()  # Reentrant lock for thread safety
        self.project_dir = project_dir
        self.config_file = os.path.join(project_dir, config_file)
        
        # Load config
        import json
        with open(self.config_file, 'r') as f:
            config = json.load(f)
        
        urdf_path = os.path.join(project_dir, config['urdf_file'])
        csv_path = os.path.join(project_dir, config['csv_file'])
        
        print(f"[Loading] URDF: {urdf_path}")
        self.urdf = URDFParser(urdf_path)
        
        print(f"[Loading] CSV: {csv_path}")
        self.csv_data = pd.read_csv(csv_path)
        
        # Playback state
        self.current_frame = 0
        self.total_frames = len(self.csv_data)
        self.dt = 0.02
        self.yaw = 0.0
        self.is_playing = False
        self.playback_speed = 1
        
        # Track last printed frame for efficient console output
        self._last_printed_frame = -1
        
        # Mesh cache
        self.mesh_cache = {}
        self.meshes = {}
        self.load_meshes()
        
        # Matplotlib setup
        plt.ion()  # Interactive mode
        self.fig = plt.figure(figsize=(12, 9))
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        self.setup_joint_mapping()
    
    def load_meshes(self):
        """Load all meshes"""
        print("[Loading] Meshes...")
        for link_name, link in self.urdf.links.items():
            if link.mesh_file and os.path.exists(link.mesh_file):
                try:
                    mesh = trimesh.load(link.mesh_file)
                    self.meshes[link_name] = mesh
                    print(f"  OK: {link_name}")
                except Exception as e:
                    print(f"  FAIL: {link_name} - {str(e)[:40]}")
                    # Create dummy cube
                    self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])
            else:
                # Fallback box
                self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])
    
    def setup_joint_mapping(self):
        """Setup joint mapping"""
        movable = self.urdf.get_movable_joints()
        print(f"[Joints] {len(movable)} movable joints")
    def render_frame(self, frame_idx: Optional[int] = None):
        """Render frame (must be called from main thread only)"""
        if frame_idx is not None:
            self.current_frame = frame_idx
        
        if self.current_frame >= self.total_frames:
            self.current_frame = 0
        if self.current_frame < 0:
            self.current_frame = self.total_frames - 1
        
        row = self.csv_data.iloc[self.current_frame]
        
        # Get base orientation
        try:
            gravity = np.array([
                row['projected_gravity_0'],
                row['projected_gravity_1'],
                row['projected_gravity_2']
            ])
            gravity_norm = gravity / np.linalg.norm(gravity)
        except:
            gravity_norm = np.array([0, 0, 1])
        
        # Compute roll/pitch
        roll, pitch = compute_roll_pitch_from_gravity(gravity_norm)
        
        # Integrate yaw only when rendering (not in background thread)
        try:
            base_ang_vel_z = float(row.get('base_ang_vel_2', 0))
            if not hasattr(self, '_last_yaw_frame') or self._last_yaw_frame != self.current_frame:
                self.yaw += base_ang_vel_z * self.dt
                self._last_yaw_frame = self.current_frame
        except:
            pass
        
        # Get rotation matrix
        R = rotation_matrix_from_rpy(roll, pitch, self.yaw)
        
        # Clear and redraw
        self.ax.clear()
        
        # First pass: collect all vertices to compute bounds
        all_vertices = []
        mesh_list = []
        
        for link_name, mesh in self.meshes.items():
            vertices = mesh.vertices.copy()
            faces = mesh.faces
            
            # Apply base frame rotation to vertices
            rotated_vertices = vertices @ R.T
            all_vertices.append(rotated_vertices)
            mesh_list.append((rotated_vertices, faces))
        
        # Compute bounds from all vertices
        if all_vertices:
            all_verts_concat = np.vstack(all_vertices)
            v_min = all_verts_concat.min(axis=0)
            v_max = all_verts_concat.max(axis=0)
            v_center = (v_min + v_max) / 2
            v_range = v_max - v_min
            margin = 0.2
        else:
            v_center = np.array([0, 0, 0])
            v_range = np.array([1, 1, 1])
            margin = 0.2
        
        # Draw all meshes
        for rotated_vertices, faces in mesh_list:
            # Extract edges from faces
            edges_set = set()
            for face in faces:
                for i in range(len(face)):
                    v1 = face[i]
                    v2 = face[(i + 1) % len(face)]
                    # Store edges as sorted tuples to avoid duplicates
                    edge = tuple(sorted([v1, v2]))
                    edges_set.add(edge)
            
            # Create line segments from edges
            if edges_set:
                segments = [[rotated_vertices[e[0]], rotated_vertices[e[1]]] for e in edges_set]
                line_collection = Line3DCollection(segments, colors='cyan', linewidth=0.5, alpha=0.8)
                self.ax.add_collection3d(line_collection)
        
        # Set limits based on actual mesh bounds
        x_half = (v_range[0] / 2) * (1 + margin)
        y_half = (v_range[1] / 2) * (1 + margin)
        z_half = (v_range[2] / 2) * (1 + margin)
        
        self.ax.set_xlim([v_center[0] - x_half, v_center[0] + x_half])
        self.ax.set_ylim([v_center[1] - y_half, v_center[1] + y_half])
        self.ax.set_zlim([v_center[2] - z_half, v_center[2] + z_half])
        
        self.ax.set_xlabel('X (m)', fontsize=10)
        self.ax.set_ylabel('Y (m)', fontsize=10)
        self.ax.set_zlabel('Z (m)', fontsize=10)
        
        # Grid and aspect
        self.ax.grid(True, alpha=0.3)
        self.ax.set_aspect('equal')
        
        # View angle
        self.ax.view_init(elev=20, azim=45)
        
        # Title with status
        self.fig.suptitle(
            f"Frame [{self.current_frame}/{self.total_frames}] | "
            f"R={math.degrees(roll):6.1f}° P={math.degrees(pitch):6.1f}° Y={math.degrees(self.yaw):6.1f}° | "
            f"{'PLAY' if self.is_playing else 'PAUSE'} x{self.playback_speed}",
            fontsize=11, weight='bold'
        )
        
        # Console output (every 10 frames)
        if self.current_frame - self._last_printed_frame >= 10:
            print(f"[{self.current_frame:4d}/{self.total_frames}] R={math.degrees(roll):7.1f} P={math.degrees(pitch):7.1f} Y={math.degrees(self.yaw):7.1f}", flush=True)
            self._last_printed_frame = int(self.current_frame)
        
        # Update canvas via Tkinter event loop (safe method)
        try:
            self.fig.canvas.draw_idle()
        except:
            pass
    
    def run(self):
        """Run viewer"""
        print("\n" + "="*60)
        print("Robot Motion Replay - Matplotlib Viewer")
        print("="*60)
        
        print(f"\n[URDF]")
        print(f"  Links: {len(self.urdf.links)}")
        print(f"  Joints: {len(self.urdf.joints)}")
        
        print(f"\n[CSV]")
        print(f"  Frames: {self.total_frames}")
        print(f"  Duration: {self.total_frames * self.dt:.1f}s", flush=True)
        
        print(f"\n[Controls]")
        print(f"  SPACE: play/pause")
        print(f"  Right arrow: next frame (+10)")
        print(f"  Left arrow: previous frame (-10)")
        print(f"  Up/Down: speed")
        print(f"  R: reset")
        print("="*60)
        
        # Connect keyboard events
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)
        
        # Render first frame
        self.render_frame(0)
        
        # Show window (non-blocking)
        plt.show(block=False)
        
        # Start background playback thread
        self.is_playing = True
        print(">>> AUTO-PLAY starting", flush=True)
        play_thread = threading.Thread(target=self._auto_play_thread, daemon=True)
        play_thread.start()
        
        # Simple render loop
        render_counter = 0
        while plt.get_fignums():
            try:
                render_counter += 1
                # Render every 5 frames
                if render_counter % 5 == 0:
                    with self.render_lock:
                        self.render_frame()
                
                # Draw and pause
                plt.pause(0.2)  # 200ms
                
            except KeyboardInterrupt:
                break
            except:
                break
    
    def on_key(self, event):
        """Handle keyboard input (thread-safe)"""
        with self.render_lock:
            if event.key == ' ':
                self.is_playing = not self.is_playing
                print(f">>> {'PLAY' if self.is_playing else 'PAUSE'}", flush=True)
            elif event.key == 'right':
                self.is_playing = False
                self.current_frame = min(self.current_frame + 10, self.total_frames - 1)
                self.render_frame()
            elif event.key == 'left':
                self.is_playing = False
                self.current_frame = max(self.current_frame - 10, 0)
                self.render_frame()
            elif event.key == 'up':
                self.playback_speed = min(self.playback_speed + 1, 10)
                print(f">>> Speed: {self.playback_speed}x", flush=True)
            elif event.key == 'down':
                self.playback_speed = max(self.playback_speed - 1, 1)
                print(f">>> Speed: {self.playback_speed}x", flush=True)
            elif event.key == 'r':
                self.current_frame = 0
                self.yaw = 0.0
                self.is_playing = False
                self.render_frame()
                print(">>> RESET", flush=True)
    
    def _auto_play_thread(self):
        """Background thread - only updates frame counter (NO matplotlib calls)"""
        while True:
            if self.is_playing:
                with self.render_lock:
                    self.current_frame += self.playback_speed
                    if self.current_frame >= self.total_frames:
                        self.current_frame = 0
            time.sleep(0.033)  # ~30 FPS
    
    def _render_timer_callback(self):
        """Render timer callback (runs in Tkinter main thread)"""
        try:
            with self.render_lock:
                # Render every 5 frames (coarser to reduce load)
                current_int = int(self.current_frame)
                if current_int % 5 == 0:
                    self.render_frame()
        except Exception as e:
            pass
        
        # Longer render interval for stable playback
        try:
            self.fig.canvas.get_tk_widget().after(200, self._render_timer_callback)
        except:
            pass

# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    project_dir = r"C:\ObserV\projects\bipedal_robot"
    
    if not os.path.exists(project_dir):
        print(f"ERROR: Project not found: {project_dir}")
        sys.exit(1)
    
    viewer = RobotViewer(project_dir)
    viewer.run()
