"""
Manipulation and Grasping Examples for Humanoid Robot

This module implements manipulation and grasping capabilities
for the humanoid robot's arms and hands.
"""

import numpy as np
import math
from typing import Dict, List, Tuple, Optional
from .humanoid_kinematics_dynamics import HumanoidKinematics


class GraspPlanner:
    """
    Plans grasp configurations for objects
    """
    
    def __init__(self):
        self.kinematics = HumanoidKinematics()
        
        # Define basic grasp types
        self.grasp_types = {
            'parallel': {
                'name': 'Parallel Jaw Grasp',
                'description': 'Simple pinch grasp with thumb and finger opposing'
            },
            'tripod': {
                'name': 'Tripod Grasp',
                'description': 'Grasp using thumb, index, and middle fingers'
            },
            'cylindrical': {
                'name': 'Cylindrical Grasp',
                'description': 'Wrap fingers around cylindrical objects'
            },
            'spherical': {
                'name': 'Spherical Grasp',
                'description': 'Enclose spherical objects with fingers'
            }
        }
    
    def plan_grasp(self, object_shape: str, object_size: Tuple[float, float, float], 
                   object_pose: Tuple[float, float, float, float, float, float]) -> Dict:
        """
        Plan an appropriate grasp for the given object
        
        Args:
            object_shape: Shape descriptor ('cylinder', 'box', 'sphere', etc.)
            object_size: Size in (width, height, depth) meters
            object_pose: Pose as (x, y, z, roll, pitch, yaw) in world coordinates
        
        Returns:
            Dictionary containing grasp parameters
        """
        obj_x, obj_y, obj_z, roll, pitch, yaw = object_pose
        width, height, depth = object_size
        
        # Determine best grasp type based on object properties
        grasp_type = self._select_grasp_type(object_shape, object_size)
        
        # Calculate grasp approach direction (typically perpendicular to object surface)
        approach_direction = self._calculate_approach_direction(yaw)
        
        # Calculate grasp position (typically center of object + offset for approach)
        grasp_position = (obj_x, obj_y, obj_z + height/2 + 0.05)  # 5cm above object
        
        # Calculate required hand configuration
        hand_config = self._calculate_hand_configuration(grasp_type, object_size)
        
        return {
            'grasp_type': grasp_type,
            'approach_direction': approach_direction,
            'grasp_position': grasp_position,
            'hand_configuration': hand_config,
            'pre_grasp_distance': 0.1,  # 10cm before contact
            'grasp_depth': 0.02         # How far to close fingers
        }
    
    def _select_grasp_type(self, shape: str, size: Tuple[float, float, float]) -> str:
        """
        Select appropriate grasp type based on object properties
        """
        width, height, depth = size
        
        if shape == 'cylinder' or shape == 'can':
            if height > width and height > depth:
                return 'cylindrical'
            else:
                return 'tripod'
        elif shape == 'sphere' or shape == 'ball':
            return 'spherical'
        elif shape == 'box' or shape == 'rectangular':
            if min(width, depth) < 0.03:  # Thin object
                return 'parallel'
            else:
                return 'tripod'
        else:
            # Default to tripod for unknown shapes
            return 'tripod'
    
    def _calculate_approach_direction(self, object_yaw: float) -> Tuple[float, float, float]:
        """
        Calculate the optimal approach direction for grasping
        """
        # For this example, approach from the front (positive x direction in robot frame)
        # rotated by the object's yaw angle
        approach_x = math.cos(object_yaw)
        approach_y = math.sin(object_yaw)
        approach_z = 0.0
        
        return (approach_x, approach_y, approach_z)
    
    def _calculate_hand_configuration(self, grasp_type: str, object_size: Tuple[float, float, float]) -> Dict:
        """
        Calculate hand joint configuration for the specified grasp
        """
        width, height, depth = object_size
        
        if grasp_type == 'parallel':
            # For parallel jaw grasp, calculate finger positions based on object width
            finger_opening = max(width, 0.02) + 0.01  # Add 1cm clearance
            return {
                'left_finger_pos': finger_opening / 2,
                'right_finger_pos': -finger_opening / 2,
                'thumb_pos': 0.0
            }
        elif grasp_type == 'tripod':
            # For tripod grasp - simplified model
            finger_angle = min(math.atan(width/height), math.pi/4)  # Cap at 45 degrees
            return {
                'index_finger_angle': finger_angle,
                'middle_finger_angle': finger_angle,
                'thumb_angle': finger_angle,
                'ring_finger_angle': 0.1  # Slightly closed
            }
        elif grasp_type == 'cylindrical':
            # For cylindrical grasp - wrap fingers around object
            finger_curvature = min(0.3, 1.0/max(width, depth, 0.01))  # Max curvature 10m radius
            return {
                'finger_angles': [finger_curvature] * 4,  # All four fingers
                'thumb_angle': math.pi/2  # Thumb opposing
            }
        else:  # spherical or default
            return {
                'finger_angles': [0.2, 0.2, 0.2, 0.1],  # Different angles for each finger
                'thumb_angle': math.pi/2
            }


class ArmTrajectoryPlanner:
    """
    Plans trajectories for the robot's arms to reach and manipulate objects
    """
    
    def __init__(self):
        self.kinematics = HumanoidKinematics()
        
        # Define joint limits for arm joints (in radians)
        self.arm_joint_limits = {
            'left_shoulder_pitch': (-1.57, 1.57),
            'left_shoulder_roll': (-0.78, 0.39),
            'left_shoulder_yaw': (-2.0, 2.0),
            'left_elbow': (-2.35, 0.0),  # Elbow typically flexes backward
            'left_wrist_pitch': (-1.57, 1.57),
            'left_wrist_yaw': (-1.57, 1.57),
            
            'right_shoulder_pitch': (-1.57, 1.57),
            'right_shoulder_roll': (-0.39, 0.78),  # Different from left
            'right_shoulder_yaw': (-2.0, 2.0),
            'right_elbow': (0.0, 2.35),  # Different direction from left
            'right_wrist_pitch': (-1.57, 1.57),
            'right_wrist_yaw': (-1.57, 1.57)
        }
    
    def plan_reach_trajectory(self, start_pose: Tuple[float, float, float], 
                              end_pose: Tuple[float, float, float], 
                              arm: str = 'left', steps: int = 20) -> List[Dict[str, float]]:
        """
        Plan a reaching trajectory from start to end pose
        
        Args:
            start_pose: Starting position (x, y, z) in robot coordinate frame
            end_pose: Target position (x, y, z) in robot coordinate frame
            arm: Which arm to use ('left' or 'right')
            steps: Number of intermediate steps in the trajectory
        
        Returns:
            List of joint configurations for each step of the trajectory
        """
        trajectory = []
        
        # Linear interpolation between start and end positions
        for i in range(steps + 1):
            t = i / steps  # Normalized time (0 to 1)
            
            # Interpolate position
            x = start_pose[0] + t * (end_pose[0] - start_pose[0])
            y = start_pose[1] + t * (end_pose[1] - start_pose[1])
            z = start_pose[2] + t * (end_pose[2] - start_pose[2])
            
            # Calculate inverse kinematics for this position
            # This is a simplified calculation - real implementation would be more complex
            joint_config = self._calculate_reach_joints((x, y, z), arm)
            trajectory.append(joint_config)
        
        return trajectory
    
    def _calculate_reach_joints(self, target_pos: Tuple[float, float, float], arm: str) -> Dict[str, float]:
        """
        Calculate joint angles to reach a target position with the specified arm
        """
        # This is a simplified calculation
        # Real implementation would use complex inverse kinematics
        target_x, target_y, target_z = target_pos
        
        # Calculate basic joint angles based on position
        # These are placeholder calculations
        if arm == 'left':
            shoulder_pitch = math.atan2(target_z - 0.5, math.sqrt(target_x**2 + target_y**2))  # Shoulder height ~0.5m
            shoulder_yaw = math.atan2(target_y, target_x)
            elbow_angle = -0.5  # Default elbow flex
        else:  # right arm
            shoulder_pitch = math.atan2(target_z - 0.5, math.sqrt(target_x**2 + target_y**2))
            shoulder_yaw = math.atan2(target_y, target_x)
            elbow_angle = 0.5  # Different from left arm
        
        # Create full joint configuration with reasonable values for other joints
        joint_config = {
            f'{arm}_shoulder': shoulder_pitch,
            f'{arm}_elbow': elbow_angle,
            # Set other joints to neutral positions
        }
        
        # Add remaining joints with neutral values
        other_joints = {
            f'{arm}_shoulder_pitch': shoulder_pitch,
            f'{arm}_shoulder_roll': 0.0,
            f'{arm}_shoulder_yaw': shoulder_yaw,
            f'{arm}_elbow': elbow_angle,
            f'{arm}_wrist_pitch': 0.0,
            f'{arm}_wrist_yaw': 0.0
        }
        
        joint_config.update(other_joints)
        
        return joint_config
    
    def plan_grasp_trajectory(self, object_pose: Tuple[float, float, float, float, float, float],
                              object_size: Tuple[float, float, float],
                              arm: str = 'left') -> List[Dict[str, float]]:
        """
        Plan a complete trajectory for approaching, grasping, and lifting an object
        
        Args:
            object_pose: Object pose as (x, y, z, roll, pitch, yaw)
            object_size: Object size as (width, height, depth)
            arm: Which arm to use
        
        Returns:
            List of joint configurations for the complete grasp trajectory
        """
        obj_x, obj_y, obj_z, roll, pitch, yaw = object_pose
        width, height, depth = object_size
        
        # Define key poses for the grasp: approach, pre-grasp, grasp, lift
        approach_pos = (obj_x, obj_y, obj_z + 0.2)    # Approach 20cm above object
        pre_grasp_pos = (obj_x, obj_y, obj_z + 0.05)  # 5cm above object
        grasp_pos = (obj_x, obj_y, obj_z + height/2)   # At object center height
        lift_pos = (obj_x, obj_y, obj_z + height/2 + 0.1)  # Lift 10cm
        
        # Plan trajectory to approach position
        approach_traj = self.plan_reach_trajectory((obj_x, obj_y, obj_z + 0.5), approach_pos, arm, 10)
        
        # Plan trajectory to pre-grasp position
        pre_grasp_traj = self.plan_reach_trajectory(approach_pos, pre_grasp_pos, arm, 5)
        
        # Plan trajectory to grasp position
        grasp_traj = self.plan_reach_trajectory(pre_grasp_pos, grasp_pos, arm, 5)
        
        # Plan trajectory to lift position
        lift_traj = self.plan_reach_trajectory(grasp_pos, lift_pos, arm, 10)
        
        # Combine all trajectories
        full_trajectory = approach_traj + pre_grasp_traj + grasp_traj + lift_traj
        
        return full_trajectory


class ManipulationController:
    """
    Coordinates manipulation tasks and manages the interaction between
    grasp planning, trajectory generation, and robot control
    """
    
    def __init__(self):
        self.grasp_planner = GraspPlanner()
        self.trajectory_planner = ArmTrajectoryPlanner()
        self.kinematics = HumanoidKinematics()
        
        # State variables
        self.holding_object = False
        self.current_object = None
        self.active_arm = 'left'
    
    def execute_pick_and_place(self, pickup_pose: Tuple[float, float, float, float, float, float],
                               place_pose: Tuple[float, float, float, float, float, float],
                               object_size: Tuple[float, float, float],
                               object_shape: str = 'box') -> List[Dict[str, float]]:
        """
        Execute a complete pick and place operation
        
        Args:
            pickup_pose: Pose of object to pick up (x, y, z, roll, pitch, yaw)
            place_pose: Pose of destination (x, y, z, roll, pitch, yaw)
            object_size: Size of object (width, height, depth)
            object_shape: Shape of object ('box', 'cylinder', 'sphere', etc.)
        
        Returns:
            List of joint configurations for the complete operation
        """
        trajectory = []
        
        # Plan grasp for pickup object
        pickup_grasp = self.grasp_planner.plan_grasp(object_shape, object_size, pickup_pose)
        
        # Plan trajectory to pick up object
        print("Planning pickup trajectory...")
        pickup_traj = self.trajectory_planner.plan_grasp_trajectory(pickup_pose, object_size, self.active_arm)
        
        # Plan trajectory to place object
        print("Planning place trajectory...")
        place_traj = self.trajectory_planner.plan_grasp_trajectory(place_pose, object_size, self.active_arm)
        
        # Combine trajectories
        full_trajectory = pickup_traj + place_traj
        
        # Add release at the end
        release_config = self._generate_release_config()
        full_trajectory.extend([release_config] * 5)  # Hold for a moment
        
        print(f"Generated {len(full_trajectory)} steps for pick and place operation")
        return full_trajectory
    
    def _generate_release_config(self) -> Dict[str, float]:
        """
        Generate joint configuration to release an object
        """
        # Open fingers/activate release mechanism
        return {
            'left_finger_pos': 0.05,  # Open fingers
            'right_finger_pos': -0.05,
            # Other joints remain in position
        }
    
    def execute_manipulation_task(self, task: str, params: Dict) -> List[Dict[str, float]]:
        """
        Execute various manipulation tasks
        
        Args:
            task: Task name ('reach', 'pick_up', 'place', 'handover')
            params: Task-specific parameters
        
        Returns:
            List of joint configurations for the task
        """
        if task == 'reach':
            start = params.get('start_pos', (0.3, 0.2, 0.8))
            end = params['end_pos']
            arm = params.get('arm', 'left')
            return self.trajectory_planner.plan_reach_trajectory(start, end, arm)
        
        elif task == 'pick_up':
            pickup_pose = params['pickup_pose']
            object_size = params['object_size']
            object_shape = params.get('object_shape', 'box')
            arm = params.get('arm', 'left')
            
            self.active_arm = arm
            return self.trajectory_planner.plan_grasp_trajectory(
                pickup_pose, object_size, arm
            )
        
        elif task == 'place':
            place_pose = params['place_pose']
            object_size = params['object_size']
            arm = params.get('arm', 'left')
            
            return self.trajectory_planner.plan_grasp_trajectory(
                place_pose, object_size, arm
            )
        
        elif task == 'handover':
            # Simulate handover from one hand to another
            # This would involve coordinated motion of both arms
            return self._execute_handover()
        
        else:
            raise ValueError(f"Unknown manipulation task: {task}")
    
    def _execute_handover(self) -> List[Dict[str, float]]:
        """
        Execute a handover operation between arms
        """
        # Simplified handover trajectory
        # In reality, this would require precise coordination
        trajectory = []
        
        # Move left arm to handover position
        left_positions = [
            (0.4, 0.1, 0.8),   # Start position
            (0.3, 0.0, 0.8),   # Intermediate
            (0.2, -0.1, 0.8),  # Handover position
        ]
        
        for pos in left_positions:
            joint_config = self.trajectory_planner._calculate_reach_joints(pos, 'left')
            trajectory.append(joint_config)
        
        # Move right arm to receive
        right_positions = [
            (0.4, -0.1, 0.8),   # Start position
            (0.3, -0.05, 0.8),  # Intermediate
            (0.2, -0.1, 0.8),   # Handover position
        ]
        
        for pos in right_positions:
            joint_config = self.trajectory_planner._calculate_reach_joints(pos, 'right')
            # Add left arm position too
            left_config = self.trajectory_planner._calculate_reach_joints(left_positions[-1], 'left')
            joint_config.update(left_config)
            trajectory.append(joint_config)
        
        return trajectory


# Example usage
if __name__ == "__main__":
    # Create the manipulation controller
    manipulator = ManipulationController()
    
    # Define an object to pick up
    object_pose = (0.5, 0.0, 0.1, 0.0, 0.0, 0.0)  # At (0.5, 0, 0.1) with no rotation
    object_size = (0.05, 0.1, 0.05)  # 5cm x 10cm x 5cm box
    place_pose = (0.3, 0.3, 0.1, 0.0, 0.0, 0.0)  # Place it at (0.3, 0.3, 0.1)
    
    # Execute pick and place
    print("Planning pick and place operation...")
    trajectory = manipulator.execute_pick_and_place(
        object_pose, place_pose, object_size, 'box'
    )
    
    print(f"Generated trajectory with {len(trajectory)} steps")
    
    # Execute a simple reach task
    print("\nPlanning reach task...")
    reach_trajectory = manipulator.execute_manipulation_task(
        'reach',
        {
            'start_pos': (0.3, 0.2, 0.8),
            'end_pos': (0.5, 0.0, 0.8),
            'arm': 'left'
        }
    )
    
    print(f"Generated reach trajectory with {len(reach_trajectory)} steps")