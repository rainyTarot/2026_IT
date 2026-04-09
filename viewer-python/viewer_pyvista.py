#!/usr/bin/env python3
"""
Robot Motion Replay - Python Native Viewer (PyVista)
Windows compatible 3D rendering
"""

import os
import sys
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import pyvista as pv
from typing import Dict, List, Tuple, Optional
import math
import threading
import time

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

def euler_to_quaternion(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Euler angles to quaternion"""
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    cp = math.cos(pitch * 0.5)
    sp = math.sin(pitch * 0.5)
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)
    
    qw = cr * cp * cy + sr * sp * sy
    qx = sr * cp * cy - cr * sp * sy
    qy = cr * sp * cy + sr * cp * sy
    qz = cr * cp * sy - sr * sp * cy
    
    return np.array([qx, qy, qz, qw])

# ============================================================================
# Robot Viewer
# ============================================================================

class RobotViewer:
    def __init__(self, project_dir: str, config_file: str = 'config.json'):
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
        
        # PyVista
        self.plotter = pv.Plotter(window_size=(1200, 800))
        self.plotter.set_background('black')
        
        # Mesh cache
        self.mesh_cache = {}
        
        # Text actor for info
        self.info_actor = None
        
        self.setup_joint_mapping()
        self.setup_scene()
        self.setup_callbacks()
    
    def setup_joint_mapping(self):
        """Setup joint mapping"""
        movable = self.urdf.get_movable_joints()
        print(f"[Joints] {len(movable)} movable joints found")
        print(f"  Mapping: {movable[:10]}")
    
    def load_mesh(self, mesh_file: str) -> Optional[pv.PolyData]:
        """Load mesh file"""
        if mesh_file in self.mesh_cache:
            return self.mesh_cache[mesh_file]
        
        if not os.path.exists(mesh_file):
            return None
        
        try:
            mesh = pv.read(mesh_file)
            self.mesh_cache[mesh_file] = mesh
            print(f"  OK mesh: {os.path.basename(mesh_file)}")
            return mesh
        except Exception as e:
            print(f"  FAIL mesh: {os.path.basename(mesh_file)} - {str(e)[:50]}")
            return None
    
    def create_fallback_box(self) -> pv.PolyData:
        """Fallback box geometry"""
        return pv.Box(x_length=0.1, y_length=0.1, z_length=0.1)
    
    def setup_scene(self):
        """Setup scene"""
        print("[Setting up scene...]")
        
        # Store initial actor references
        self.link_actors = {}
        self.link_meshes = {}
        
        # Add axes
        self.plotter.add_axes()
        
        # Add all links
        mesh_count = 0
        for link_name, link in self.urdf.links.items():
            geom = None
            
            if link.mesh_file:
                geom = self.load_mesh(link.mesh_file)
            
            if geom is None:
                geom = self.create_fallback_box()
            
            # Translate
            geom = geom.translate(link.origin_xyz)
            
            # Store mesh
            self.link_meshes[link_name] = geom
            
            actor = self.plotter.add_mesh(geom, color='lightblue', opacity=0.8)
            self.link_actors[link_name] = actor
            mesh_count += 1
        
        print(f"  OK {mesh_count} links added")
        
        # Camera
        self.plotter.camera_position = [(1, -1, 0.8), (0, 0, 0), (0, 0, 1)]
        self.plotter.add_title("Robot Motion Replay - Frame [0/2771]", font_size=14)
    
    def render_frame(self, frame_idx: Optional[int] = None):
        """Render frame"""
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
        
        # Integrate yaw
        try:
            base_ang_vel_z = float(row.get('base_ang_vel_2', 0))
            self.yaw += base_ang_vel_z * self.dt
        except:
            pass
        
        # Update title
        if hasattr(self.plotter, 'title'):
            self.plotter.title = f"Robot Motion Replay - Frame [{self.current_frame}/{self.total_frames}]"
        
        # Console output
        print(f"[{self.current_frame:4d}/{self.total_frames}] R={math.degrees(roll):7.1f} P={math.degrees(pitch):7.1f} Y={math.degrees(self.yaw):7.1f}")
    
    def setup_callbacks(self):
        """Setup keyboard and timer callbacks"""
        # Keyboard callbacks
        self.plotter.add_key_event("space", self.on_space)
        self.plotter.add_key_event("Right", self.on_right_arrow)
        self.plotter.add_key_event("Left", self.on_left_arrow)
        self.plotter.add_key_event("Up", self.on_up_arrow)
        self.plotter.add_key_event("Down", self.on_down_arrow)
        self.plotter.add_key_event("r", self.on_reset)
    
    def on_timer(self):
        """Timer callback for playback"""
        if self.is_playing:
            self.current_frame += self.playback_speed
            if self.current_frame >= self.total_frames:
                self.current_frame = 0
            self.render_frame()
    
    def on_space(self):
        """Toggle play/pause"""
        self.is_playing = not self.is_playing
        status = "PLAY" if self.is_playing else "PAUSE"
        print(f">>> {status}")
    
    def on_right_arrow(self):
        """Next frame"""
        self.is_playing = False
        self.current_frame = min(self.current_frame + 1, self.total_frames - 1)
        self.render_frame()
    
    def on_left_arrow(self):
        """Previous frame"""
        self.is_playing = False
        self.current_frame = max(self.current_frame - 1, 0)
        self.render_frame()
    
    def on_up_arrow(self):
        """Increase speed"""
        self.playback_speed = min(self.playback_speed + 1, 10)
        print(f">>> Speed: {self.playback_speed}x")
    
    def on_down_arrow(self):
        """Decrease speed"""
        self.playback_speed = max(self.playback_speed - 1, 1)
        print(f">>> Speed: {self.playback_speed}x")
    
    def on_reset(self):
        """Reset"""
        self.current_frame = 0
        self.yaw = 0.0
        self.is_playing = False
        self.render_frame()
        print(">>> RESET")
    
    def run(self):
        """Run viewer"""
        print("\n" + "="*60)
        print("Robot Motion Replay - Python Viewer (PyVista Edition)")
        print("="*60)
        
        print(f"\n[URDF]")
        print(f"  File: {os.path.basename(self.urdf.urdf_file)}")
        print(f"  Root: {self.urdf.root_link}")
        print(f"  Links: {len(self.urdf.links)}")
        print(f"  Joints: {len(self.urdf.joints)}")
        
        print(f"\n[CSV]")
        print(f"  Frames: {self.total_frames}")
        print(f"  Duration: {self.total_frames * self.dt:.1f}s")
        
        print(f"\n[Controls]")
        print(f"  SPACE: play/pause")
        print(f"  Right arrow: next frame (+10)")
        print(f"  Left arrow: previous frame (-10)")  
        print(f"  Up/Down: speed control")
        print(f"  R: reset")
        print(f"  Mouse: rotate/pan/zoom")
        print(f"  Q: quit")
        print("="*60 + "\n")
        
        # Setup callbacks first
        self.setup_callbacks()
        
        # Render first frame
        self.render_frame(0)
        
        # Start auto-play
        self.is_playing = True
        print(">>> AUTO-PLAY starting (press SPACE to pause)")
        
        # Start background playback thread
        play_thread = threading.Thread(target=self._auto_play_thread, daemon=True)
        play_thread.start()
        
        # Main loop with periodic rendering
        try:
            while True:
                # Let PyVista process events
                self.plotter.iren.process_events()
                # Periodic render
                self.plotter.render()
                time.sleep(0.016)  # ~60 FPS render
        except KeyboardInterrupt:
            pass
    
    def _auto_play_thread(self):
        """Background thread for auto-playback"""
        while True:
            if self.is_playing:
                self.current_frame += self.playback_speed
                if self.current_frame >= self.total_frames:
                    self.current_frame = 0
                self.render_frame()
                # Don't call plotter.render() here - it causes GL context issues
                # PyVista's event loop handles rendering
            time.sleep(0.03)  # ~33ms = 30 FPS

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
