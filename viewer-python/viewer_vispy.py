#!/usr/bin/env python3
"""
Robot Motion Replay - Vispy 3D Viewer (GPU-based, high performance)
"""

import os
import sys
import json
import math
import numpy as np
import pandas as pd
import trimesh
import threading
import time
from typing import Dict, List, Tuple, Optional
import xml.etree.ElementTree as ET

# Try importing vispy
try:
    # Use Pyglet backend (lightweight & fast, no heavy dependencies)
    import os
    os.environ['VISPY_GL_LIB'] = 'gl'  # Use OpenGL
    
    from vispy import app
    # Set backend to Pyglet before creating app
    app.use_app('pyglet')
    
    from vispy import scene
    from vispy.scene import visuals
    VISPY_AVAILABLE = True
except ImportError as e:
    VISPY_AVAILABLE = False
    print(f"WARNING: Vispy setup failed: {e}")
    print("Install: pip install vispy pyglet")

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
            if visual:
                origin = visual.find('origin')
                if origin:
                    link.origin_xyz = [float(x) for x in origin.get('xyz', '0 0 0').split()]
                    link.origin_rpy = [float(x) for x in origin.get('rpy', '0 0 0').split()]

                geometry = visual.find('geometry')
                if geometry:
                    mesh = geometry.find('mesh')
                    if mesh:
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
            if origin:
                joint.origin_xyz = [float(x) for x in origin.get('xyz', '0 0 0').split()]
                joint.origin_rpy = [float(x) for x in origin.get('rpy', '0 0 0').split()]

            axis = joint_elem.find('axis')
            if axis:
                joint.axis = [float(x) for x in axis.get('xyz', '0 0 1').split()]

            limit = joint_elem.find('limit')
            if limit:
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
        movable = []
        for name, joint in self.joints.items():
            if joint.joint_type not in ['fixed', 'floating']:
                movable.append(name)
        return movable


def compute_roll_pitch_from_gravity(gravity: np.ndarray) -> Tuple[float, float]:
    """Compute roll and pitch from gravity vector"""
    gx, gy, gz = gravity
    roll = math.atan2(gy, gz)
    pitch = math.atan2(-gx, math.sqrt(gy**2 + gz**2))
    return roll, pitch


def rotation_matrix_from_rpy(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Create 3D rotation matrix from roll, pitch, yaw"""
    Rx = np.array([
        [1, 0, 0],
        [0, math.cos(roll), -math.sin(roll)],
        [0, math.sin(roll), math.cos(roll)]
    ])
    Ry = np.array([
        [math.cos(pitch), 0, math.sin(pitch)],
        [0, 1, 0],
        [-math.sin(pitch), 0, math.cos(pitch)]
    ])
    Rz = np.array([
        [math.cos(yaw), -math.sin(yaw), 0],
        [math.sin(yaw), math.cos(yaw), 0],
        [0, 0, 1]
    ])
    return Rz @ Ry @ Rx


# ============================================================================
# Vispy Robot Viewer
# ============================================================================

class VispyRobotViewer:
    def __init__(self, project_dir: str, config_file: str = 'config.json'):
        self.project_dir = project_dir
        self.config_file = os.path.join(project_dir, config_file)

        print(f"[Loading] URDF: {os.path.join(project_dir, config_file)}")

        with open(self.config_file, 'r') as f:
            config = json.load(f)

        urdf_path = os.path.join(project_dir, config['urdf_file'])
        csv_path = os.path.join(project_dir, config['csv_file'])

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
        self._last_printed_frame = -1

        # Load meshes
        self.meshes = {}
        self.load_meshes()

        # UI state
        movable = self.urdf.get_movable_joints()
        print(f"[Joints] {len(movable)} movable joints\n")

        # Vispy canvas
        self.canvas = scene.SceneCanvas(keys='interactive')
        self.view = self.canvas.central_widget.add_view()
        self.view.camera = 'turntable'
        
        # Edge collection for wireframe rendering
        self.edge_lines = []

    def load_meshes(self):
        """Load mesh files"""
        print("[Loading] Meshes...")
        for link_name, link in self.urdf.links.items():
            if link.mesh_file and os.path.exists(link.mesh_file):
                try:
                    mesh = trimesh.load(link.mesh_file)
                    self.meshes[link_name] = mesh
                    print(f"  OK: {link_name}")
                except Exception as e:
                    print(f"  FAIL: {link_name} ({e})")
                    self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])
            else:
                self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])

    def render_frame(self):
        """Render current frame"""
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

        # Integrate yaw
        try:
            base_ang_vel_z = float(row.get('base_ang_vel_2', 0))
            if not hasattr(self, '_last_yaw_frame') or self._last_yaw_frame != self.current_frame:
                self.yaw += base_ang_vel_z * self.dt
                self._last_yaw_frame = self.current_frame
        except:
            pass

        # Get rotation matrix
        R = rotation_matrix_from_rpy(roll, pitch, self.yaw)

        # Clear previous rendering
        self.view.camera.center = (0, 0, 0)
        for line in self.edge_lines:
            line.parent = None
        self.edge_lines = []

        # Render wireframes for all meshes
        for link_name, mesh in self.meshes.items():
            vertices = mesh.vertices.copy()
            faces = mesh.faces

            # Apply rotation
            rotated_vertices = vertices @ R.T

            # Extract unique edges
            edges_set = set()
            for face in faces:
                for i in range(len(face)):
                    v1 = face[i]
                    v2 = face[(i + 1) % len(face)]
                    edge = tuple(sorted([v1, v2]))
                    edges_set.add(edge)

            # Create line segments
            if edges_set:
                segments = np.array([[rotated_vertices[e[0]], rotated_vertices[e[1]]] for e in edges_set])
                
                # Use Line collection
                lines = visuals.Line(segments.reshape(-1, 2, 3), color=(0, 1, 1, 1), width=1)
                lines.parent = self.view.scene
                self.edge_lines.append(lines)

        # Update camera bounds
        all_vertices = []
        for mesh in self.meshes.values():
            vertices = mesh.vertices.copy()
            rotated = vertices @ R.T
            all_vertices.append(rotated)
        
        if all_vertices:
            all_verts = np.vstack(all_vertices)
            v_min = all_verts.min(axis=0)
            v_max = all_verts.max(axis=0)
            v_center = (v_min + v_max) / 2
            v_range = np.linalg.norm(v_max - v_min)
            
            self.view.camera.center = v_center
            self.view.camera.distance = v_range * 1.5

        # Print progress
        if self.current_frame - self._last_printed_frame >= 50:
            print(f"[{self.current_frame:4d}/{self.total_frames}] R={math.degrees(roll):7.1f} P={math.degrees(pitch):7.1f} Y={math.degrees(self.yaw):7.1f}", flush=True)
            self._last_printed_frame = int(self.current_frame)

    def _auto_play_thread(self):
        """Background thread - only updates frame counter"""
        while True:
            if self.is_playing:
                self.current_frame += self.playback_speed
                if self.current_frame >= self.total_frames:
                    self.current_frame = 0
            time.sleep(0.02)  # 50 Hz update

    def run(self):
        """Run viewer"""
        print("\n" + "="*60)
        print("Robot Motion Replay - Vispy Viewer (GPU-Accelerated)")
        print("="*60)
        
        print(f"\n[URDF]")
        print(f"  Links: {len(self.urdf.links)}")
        print(f"  Joints: {len(self.urdf.joints)}")
        
        print(f"\n[CSV]")
        print(f"  Frames: {self.total_frames}")
        print(f"  Duration: {self.total_frames * self.dt:.1f}s")
        
        print(f"\n[Controls]")
        print(f"  SPACE: play/pause")
        print(f"  Arrow keys: navigate")
        print(f"  +/-: speed")
        print(f"  R: reset")
        print("="*60)
        
        # Start background playback thread
        self.is_playing = True
        print(">>> AUTO-PLAY starting\n", flush=True)
        play_thread = threading.Thread(target=self._auto_play_thread, daemon=True)
        play_thread.start()
        
        # Render loop
        @self.canvas.events.timer.connect
        def on_timer(event):
            self.render_frame()
        
        timer = app.Timer(interval=0.02)  # 50 FPS
        timer.connect(on_timer)
        timer.start()
        
        # Keyboard handler
        @self.canvas.events.key_press.connect
        def on_key_press(event):
            if event.key == ' ':
                self.is_playing = not self.is_playing
                print(f">>> {'PLAY' if self.is_playing else 'PAUSE'}", flush=True)
            elif event.key == 'Right':
                self.current_frame = min(self.current_frame + 10, self.total_frames - 1)
                self.render_frame()
            elif event.key == 'Left':
                self.current_frame = max(self.current_frame - 10, 0)
                self.render_frame()
            elif event.key == '+' or event.key == '=':
                self.playback_speed = min(self.playback_speed + 1, 10)
                print(f">>> Speed: {self.playback_speed}x", flush=True)
            elif event.key == '-':
                self.playback_speed = max(self.playback_speed - 1, 1)
                print(f">>> Speed: {self.playback_speed}x", flush=True)
            elif event.key == 'r':
                self.current_frame = 0
                self.yaw = 0.0
                self.is_playing = False
                self.render_frame()
                print(">>> RESET", flush=True)
        
        # Render first frame
        self.render_frame()
        
        # Show window
        self.canvas.show()
        app.run()


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    if not VISPY_AVAILABLE:
        print("Installing vispy...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "vispy"])
        print("Please run the script again.")
        sys.exit(0)
    
    project_dir = r"C:\ObserV\projects\bipedal_robot"
    
    if not os.path.exists(project_dir):
        print(f"ERROR: Project not found: {project_dir}")
        sys.exit(1)
    
    viewer = VispyRobotViewer(project_dir)
    viewer.run()
