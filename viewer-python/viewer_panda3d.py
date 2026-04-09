#!/usr/bin/env python3
"""
Robot Motion Replay - Panda3D 3D Viewer (GPU-accelerated, high performance)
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

from panda3d.core import Point3, Vec3, Mat4, PandaNode
from direct.showbase.ShowBase import ShowBase
from direct.task import Task

# ============================================================================
# URDF Parser (same as before)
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
        movable = []
        for name, joint in self.joints.items():
            if joint.joint_type not in ['fixed', 'floating']:
                movable.append(name)
        return movable


DEFAULT_DOF_JOINT_ORDER = [
    'pelvis_L',
    'pelvis_R',
    'thigh_L',
    'thigh_R',
    'calf_L',
    'calf_R',
    'ankle_L',
    'ankle_R',
    'foot_L',
    'foot_R',
]


def compute_roll_pitch_from_gravity(gravity: np.ndarray) -> Tuple[float, float]:
    """Compute roll/pitch from a body-frame gravity vector.

    The logs store gravity pointing downward in the robot base frame, so
    `[0, 0, -1]` should correspond to an upright robot with zero roll/pitch.
    """
    gx, gy, gz = gravity
    roll = math.atan2(-gy, -gz)
    pitch = math.atan2(gx, math.sqrt(gy**2 + gz**2))
    return roll, pitch


def translation_matrix(xyz: List[float]) -> np.ndarray:
    matrix = np.eye(4, dtype=float)
    matrix[:3, 3] = np.asarray(xyz, dtype=float)
    return matrix


def scale_matrix(scale: List[float]) -> np.ndarray:
    sx, sy, sz = [float(v) for v in scale]
    return np.array([
        [sx, 0.0, 0.0, 0.0],
        [0.0, sy, 0.0, 0.0],
        [0.0, 0.0, sz, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ], dtype=float)


def rotation_matrix_from_rpy(roll: float, pitch: float, yaw: float) -> np.ndarray:
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)

    rx = np.array([
        [1.0, 0.0, 0.0],
        [0.0, cr, -sr],
        [0.0, sr, cr],
    ], dtype=float)
    ry = np.array([
        [cp, 0.0, sp],
        [0.0, 1.0, 0.0],
        [-sp, 0.0, cp],
    ], dtype=float)
    rz = np.array([
        [cy, -sy, 0.0],
        [sy, cy, 0.0],
        [0.0, 0.0, 1.0],
    ], dtype=float)
    return rz @ ry @ rx


def transform_from_xyz_rpy(xyz: List[float], rpy: List[float]) -> np.ndarray:
    matrix = np.eye(4, dtype=float)
    matrix[:3, :3] = rotation_matrix_from_rpy(rpy[0], rpy[1], rpy[2])
    matrix[:3, 3] = np.asarray(xyz, dtype=float)
    return matrix


def axis_angle_matrix(axis: List[float], angle: float) -> np.ndarray:
    axis_vec = np.asarray(axis, dtype=float)
    norm = np.linalg.norm(axis_vec)
    if norm < 1e-8 or abs(angle) < 1e-10:
        return np.eye(4, dtype=float)

    x, y, z = axis_vec / norm
    c = math.cos(angle)
    s = math.sin(angle)
    t = 1.0 - c

    rotation = np.array([
        [t * x * x + c, t * x * y - s * z, t * x * z + s * y],
        [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
        [t * x * z - s * y, t * y * z + s * x, t * z * z + c],
    ], dtype=float)

    matrix = np.eye(4, dtype=float)
    matrix[:3, :3] = rotation
    return matrix


def numpy_to_mat4(matrix: np.ndarray) -> Mat4:
    """Convert a standard column-vector transform matrix to Panda's Mat4."""
    return Mat4(*matrix.T.reshape(-1).tolist())


def get_app_base_dir() -> str:
    """Return the directory that should be used as the app root."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resolve_default_project_dir() -> str:
    """Resolve the bundled/default robot project directory."""
    candidates = [
        os.path.join(get_app_base_dir(), 'projects', 'bipedal_robot'),
        os.path.join(os.path.dirname(get_app_base_dir()), 'projects', 'bipedal_robot'),
        r"C:\ObserV\projects\bipedal_robot",
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    return candidates[0]


# ============================================================================
# Panda3D Robot Viewer
# ============================================================================

class Panda3DRobotViewer(ShowBase):
    def __init__(self, project_dir: str):
        ShowBase.__init__(self)
        
        self.project_dir = project_dir
        config_file = os.path.join(project_dir, 'config.json')
        
        print(f"[Loading] URDF: {config_file}")
        
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        urdf_path = os.path.join(project_dir, config['urdf_file'])
        csv_path = os.path.join(project_dir, config['csv_file'])
        
        self.urdf = URDFParser(urdf_path)
        print(f"[Loading] CSV: {csv_path}")
        self.csv_data = pd.read_csv(csv_path)
        
        #Playback state
        self.current_frame = 0
        self.total_frames = len(self.csv_data)
        self.dt = 0.02
        self.yaw = 0.0
        self.is_playing = False
        self.playback_speed = 1
        self._last_printed_frame = -1
        
        # Load meshes
        self.meshes = {}
        self.scene_center = np.array([0.0, 0.0, 0.3], dtype=float)
        self.scene_size = np.array([1.0, 1.0, 1.0], dtype=float)
        self.camera_target = Point3(0, 0, 0.3)
        self.camera_distance = 3.0
        self.link_nodes: Dict[str, object] = {}
        self.joint_motion_nodes: Dict[str, object] = {}
        self.movable_joints = self.urdf.get_movable_joints()
        self.dof_columns = [f'dof_pos_{i}' for i in range(10) if f'dof_pos_{i}' in self.csv_data.columns]
        requested_joint_order = [
            joint_name for joint_name in DEFAULT_DOF_JOINT_ORDER
            if joint_name in self.urdf.joints
        ]
        missing_joint_names = [
            joint_name for joint_name in DEFAULT_DOF_JOINT_ORDER
            if joint_name not in self.urdf.joints
        ]
        if missing_joint_names:
            print(f"[Warning] Missing joints for requested mapping: {missing_joint_names}")

        self.dof_joint_map = {
            column: requested_joint_order[index]
            for index, column in enumerate(self.dof_columns[:len(requested_joint_order)])
        }
        self.load_meshes()
        
        print(f"[Joints] {len(self.movable_joints)} movable joints")
        for column, joint_name in self.dof_joint_map.items():
            print(f"  {column} -> {joint_name}")
        print("")
        
        # Setup Panda3D scene
        self.setup_scene()
        self.bind_controls()
        
        # Start playback thread
        self.is_playing = True
        print(">>> AUTO-PLAY starting\n", flush=True)
        play_thread = threading.Thread(target=self._auto_play_thread, daemon=True)
        play_thread.start()
        
        # Add task for rendering
        self.taskMgr.add(self.update_frame, "update_frame")
    
    def load_meshes(self):
        """Load mesh files"""
        print("[Loading] Meshes...")
        scene_mins = []
        scene_maxs = []
        for link_name, link in self.urdf.links.items():
            if link.mesh_file and os.path.exists(link.mesh_file):
                try:
                    mesh = trimesh.load(link.mesh_file, force='mesh')
                    self.meshes[link_name] = mesh
                    scaled_bounds_min = mesh.bounds[0] * np.asarray(link.mesh_scale, dtype=float) + np.asarray(link.origin_xyz, dtype=float)
                    scaled_bounds_max = mesh.bounds[1] * np.asarray(link.mesh_scale, dtype=float) + np.asarray(link.origin_xyz, dtype=float)
                    scene_mins.append(np.minimum(scaled_bounds_min, scaled_bounds_max))
                    scene_maxs.append(np.maximum(scaled_bounds_min, scaled_bounds_max))
                    print(f"  OK: {link_name}")
                except Exception as e:
                    print(f"  FAIL: {link_name} ({e})")
                    self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])
            else:
                self.meshes[link_name] = trimesh.primitives.Box(extents=[0.1, 0.1, 0.1])

        if scene_mins and scene_maxs:
            bounds_min = np.vstack(scene_mins).min(axis=0)
            bounds_max = np.vstack(scene_maxs).max(axis=0)
            self.scene_center = (bounds_min + bounds_max) * 0.5
            self.scene_size = np.maximum(bounds_max - bounds_min, 1.0)
            print(
                f"[Scene] center={self.scene_center.round(2).tolist()} "
                f"size={self.scene_size.round(2).tolist()}"
            )
    
    def setup_scene(self):
        """Setup Panda3D scene"""
        self.disableMouse()
        self.setBackgroundColor(0.08, 0.08, 0.1, 1.0)

        # Camera
        self.setup_camera()
        
        # Lighting
        self.setup_lights()
        
        # Create link hierarchy and visual nodes in scene
        self.create_robot_nodes()

    def setup_camera(self):
        """Place the camera far enough back to frame the full robot."""
        max_extent = float(np.max(self.scene_size))
        self.camera_distance = max(max_extent * 2.2, 3.0)
        self.camera_target = Point3(
            float(self.scene_center[0]),
            float(self.scene_center[1]),
            float(self.scene_center[2])
        )
        self.apply_camera_position(max_extent)

    def apply_camera_position(self, max_extent: Optional[float] = None):
        """Update camera transform from the current target and distance."""
        if max_extent is None:
            max_extent = float(np.max(self.scene_size))

        cam_height = float(self.camera_target.z + max_extent * 0.7)

        self.camLens.setNearFar(0.1, max(self.camera_distance * 10.0, 1000.0))
        self.camera.setPos(
            float(self.camera_target.x),
            float(self.camera_target.y - self.camera_distance),
            cam_height
        )
        self.camera.lookAt(self.camera_target)

        print(
            f"[Camera] pos=({self.camera.getX():.2f}, "
            f"{self.camera.getY():.2f}, {self.camera.getZ():.2f}) "
            f"target=({self.camera_target.x:.2f}, {self.camera_target.y:.2f}, {self.camera_target.z:.2f})"
        )

    def bind_controls(self):
        """Bind keyboard controls."""
        self.accept('space', self.handle_key, [' '])
        self.accept('arrow_right', self.handle_key, ['arrow_right'])
        self.accept('arrow_left', self.handle_key, ['arrow_left'])
        self.accept('arrow_up', self.handle_key, ['arrow_up'])
        self.accept('arrow_down', self.handle_key, ['arrow_down'])
        self.accept('r', self.handle_key, ['r'])
        self.accept('z', self.handle_key, ['z'])
        self.accept('x', self.handle_key, ['x'])
        self.accept('escape', sys.exit)
    
    def setup_lights(self):
        """Add a brighter light rig so the robot stays readable."""
        from panda3d.core import AmbientLight, DirectionalLight, Vec3

        self.render.setShaderAuto()

        ambient = AmbientLight("ambient_light")
        ambient.setColor((0.65, 0.65, 0.7, 1.0))
        ambient_np = self.render.attachNewNode(ambient)
        self.render.setLight(ambient_np)

        key_light = DirectionalLight("key_light")
        key_light.setColor((0.95, 0.95, 0.9, 1.0))
        key_light.setDirection(Vec3(-1.0, 2.0, -2.5).normalized())
        key_np = self.render.attachNewNode(key_light)
        self.render.setLight(key_np)

        fill_light = DirectionalLight("fill_light")
        fill_light.setColor((0.55, 0.6, 0.75, 1.0))
        fill_light.setDirection(Vec3(1.5, -1.0, -1.0).normalized())
        fill_np = self.render.attachNewNode(fill_light)
        self.render.setLight(fill_np)
    
    def create_robot_nodes(self):
        """Create the URDF link/joint hierarchy in Panda3D."""
        self.robot_root = self.render.attachNewNode("robot_root")

        for link_name in self.urdf.links:
            self.link_nodes[link_name] = self.robot_root.attachNewNode(PandaNode(f"link_{link_name}"))

        for joint in self.urdf.joints.values():
            parent_node = self.link_nodes[joint.parent]
            origin_node = parent_node.attachNewNode(PandaNode(f"joint_origin_{joint.name}"))
            origin_node.setMat(numpy_to_mat4(transform_from_xyz_rpy(joint.origin_xyz, joint.origin_rpy)))

            motion_node = origin_node.attachNewNode(PandaNode(f"joint_motion_{joint.name}"))
            self.joint_motion_nodes[joint.name] = motion_node
            self.link_nodes[joint.child].reparentTo(motion_node)

        root_link = self.urdf.root_link or 'base_link'
        self.link_nodes[root_link].reparentTo(self.robot_root)

        for link_name, mesh in self.meshes.items():
            from panda3d.core import GeomNode, Geom, GeomVertexData, GeomVertexFormat
            from panda3d.core import GeomTriangles, GeomVertexWriter
            
            vformat = GeomVertexFormat.getV3n3()
            vdata = GeomVertexData("mesh_data", vformat, Geom.UHStatic)
            
            vertex_writer = GeomVertexWriter(vdata, "vertex")
            normal_writer = GeomVertexWriter(vdata, "normal")
            
            vertices = mesh.vertices
            for v in vertices:
                vertex_writer.addData3(v[0], v[1], v[2])
                normal_writer.addData3(0, 0, 1)  # Default normal
            
            prim = GeomTriangles(Geom.UHStatic)
            for face in mesh.faces:
                for v_idx in face:
                    prim.addVertex(int(v_idx))
            prim.closePrimitive()
            
            geom = Geom(vdata)
            geom.addPrimitive(prim)
            
            geom_node = GeomNode("geom")
            geom_node.addGeom(geom)
            
            visual_node = self.link_nodes[link_name].attachNewNode(geom_node)
            visual_transform = transform_from_xyz_rpy(
                self.urdf.links[link_name].origin_xyz,
                self.urdf.links[link_name].origin_rpy
            ) @ scale_matrix(self.urdf.links[link_name].mesh_scale)
            visual_node.setMat(numpy_to_mat4(visual_transform))
            visual_node.setColor(0.55, 0.85, 1.0, 1.0)
            visual_node.setTwoSided(True)
    
    def update_frame(self, task):
        """Update frame - called every frame by Panda3D"""
        if self.total_frames == 0:
            return Task.cont

        current_int = min(int(self.current_frame), self.total_frames - 1)
        
        # Render every frame
        row = self.csv_data.iloc[current_int]
        
        # Get base orientation
        try:
            gravity = np.array([
                row['projected_gravity_0'],
                row['projected_gravity_1'],
                row['projected_gravity_2']
            ], dtype=float)
            gravity_norm = gravity / max(np.linalg.norm(gravity), 1e-8)
        except:
            gravity_norm = np.array([0.0, 0.0, -1.0], dtype=float)
        
        # Compute roll/pitch
        roll, pitch = compute_roll_pitch_from_gravity(gravity_norm)
        
        # Integrate yaw
        try:
            base_ang_vel_z = float(row.get('base_ang_vel_2', 0))
            if not hasattr(self, '_last_yaw_frame') or self._last_yaw_frame != current_int:
                self.yaw += base_ang_vel_z * self.dt
                self._last_yaw_frame = current_int
        except:
            pass
        
        # Apply base orientation. Base translation stays fixed at the origin.
        base_transform = transform_from_xyz_rpy([0.0, 0.0, 0.0], [roll, pitch, self.yaw])
        self.robot_root.setMat(numpy_to_mat4(base_transform))

        # Apply default dof_pos_* -> movable joint mapping in URDF order.
        joint_angles = {joint_name: 0.0 for joint_name in self.movable_joints}
        for column, joint_name in self.dof_joint_map.items():
            try:
                joint_angles[joint_name] = float(row.get(column, 0.0))
            except:
                joint_angles[joint_name] = 0.0

        for joint_name, joint in self.urdf.joints.items():
            motion_node = self.joint_motion_nodes[joint_name]
            if joint.joint_type in ['revolute', 'continuous']:
                motion_matrix = axis_angle_matrix(joint.axis, joint_angles.get(joint_name, 0.0))
            else:
                motion_matrix = np.eye(4, dtype=float)
            motion_node.setMat(numpy_to_mat4(motion_matrix))
        
        # Print progress
        if current_int - self._last_printed_frame >= 50:
            first_joint = self.dof_joint_map.get('dof_pos_0', 'n/a')
            first_joint_angle = math.degrees(joint_angles.get(first_joint, 0.0)) if first_joint != 'n/a' else 0.0
            try:
                print(
                    f"[{current_int:4d}/{self.total_frames}] "
                    f"R={math.degrees(roll):6.1f} "
                    f"P={math.degrees(pitch):6.1f} "
                    f"Y={math.degrees(self.yaw):6.1f} "
                    f"{first_joint}={first_joint_angle:6.1f}deg",
                    flush=True
                )
            except OSError:
                pass
            self._last_printed_frame = current_int
        
        return Task.cont
    
    def _auto_play_thread(self):
        """Background thread for frame advancement"""
        while True:
            if self.is_playing:
                self.current_frame += self.playback_speed
                if self.current_frame >= self.total_frames:
                    self.current_frame = 0
            time.sleep(0.02)  # 50 Hz
    
    def handle_key(self, key):
        """Handle keyboard input"""
        if key == ' ':
            self.is_playing = not self.is_playing
            print(f">>> {'PLAY' if self.is_playing else 'PAUSE'}", flush=True)
        elif key == 'arrow_right':
            self.current_frame = min(self.current_frame + 10, self.total_frames - 1)
        elif key == 'arrow_left':
            self.current_frame = max(self.current_frame - 10, 0)
        elif key == 'arrow_up':
            self.playback_speed = min(self.playback_speed + 1, 10)
            print(f">>> Speed: {self.playback_speed}x", flush=True)
        elif key == 'arrow_down':
            self.playback_speed = max(self.playback_speed - 1, 1)
            print(f">>> Speed: {self.playback_speed}x", flush=True)
        elif key == 'r':
            self.current_frame = 0
            self.yaw = 0.0
            self.is_playing = False
            print(">>> RESET", flush=True)
        elif key == 'z':
            self.camera_distance *= 1.25
            self.apply_camera_position()
            print(f">>> Zoom out: {self.camera_distance:.1f}", flush=True)
        elif key == 'x':
            self.camera_distance = max(self.camera_distance / 1.25, 1.0)
            self.apply_camera_position()
            print(f">>> Zoom in: {self.camera_distance:.1f}", flush=True)


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Robot Motion Replay - Panda3D 3D Viewer")
    print("="*60 + "\n")
    
    project_dir = sys.argv[1] if len(sys.argv) > 1 else resolve_default_project_dir()
    
    if not os.path.exists(project_dir):
        print(f"ERROR: Project not found: {project_dir}")
        sys.exit(1)
    
    try:
        viewer = Panda3DRobotViewer(project_dir)
        
        print(f"\n[URDF]")
        print(f"  Links: {len(viewer.urdf.links)}")
        print(f"  Joints: {len(viewer.urdf.joints)}")
        
        print(f"\n[CSV]")
        print(f"  Frames: {viewer.total_frames}")
        print(f"  Duration: {viewer.total_frames * viewer.dt:.1f}s")
        
        print(f"\n[Controls]")
        print(f"  SPACE: play/pause")
        print(f"  Arrow keys: navigate/speed")
        print(f"  R: reset")
        print(f"  Z/X: zoom out/in")
        print(f"  Close window: exit")
        print("="*60 + "\n")
        
        viewer.run()
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
