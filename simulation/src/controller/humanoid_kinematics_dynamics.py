"""
Humanoid Kinematics and Dynamics Implementation

This module implements the kinematic and dynamic models for the humanoid robot.
"""

import numpy as np
from typing import List, Tuple, Dict, Any
import math


class HumanoidKinematics:
    """
    Implements forward and inverse kinematics for the humanoid robot
    """
    
    def __init__(self):
        # Define joint limits (in radians)
        self.joint_limits = {
            # Legs
            'left_hip': (-1.57, 1.57),
            'left_knee': (0, 2.35),
            'left_ankle': (-0.78, 0.78),
            'right_hip': (-1.57, 1.57),
            'right_knee': (0, 2.35),
            'right_ankle': (-0.78, 0.78),
            
            # Arms
            'left_shoulder': (-1.57, 1.57),
            'left_elbow': (-2.35, 0),
            'right_shoulder': (-1.57, 1.57),
            'right_elbow': (0, 2.35),
        }
        
        # Define link lengths (in meters)
        self.link_lengths = {
            # Legs
            'thigh': 0.4,  # Length from hip to knee
            'shin': 0.4,   # Length from knee to ankle
            'foot': 0.15,  # Length of foot
            
            # Torso
            'pelvis_to_torso': 0.3,
            'torso': 0.5,  # Length from pelvis to head
            
            # Arms
            'upper_arm': 0.3,   # Length from shoulder to elbow
            'lower_arm': 0.25,  # Length from elbow to wrist
        }
    
    def forward_kinematics_leg(self, leg_joints: Dict[str, float], leg: str = "left") -> Tuple[float, float, float]:
        """
        Calculate forward kinematics for a leg (simple 2D planar model)
        
        Args:
            leg_joints: Dictionary with hip, knee, ankle angles in radians
            leg: "left" or "right"
        
        Returns:
            Tuple of (x, y, z) position of the foot relative to the hip
        """
        # Get joint angles
        hip_angle = leg_joints.get(f'{leg}_hip', 0.0)
        knee_angle = leg_joints.get(f'{leg}_knee', 0.0)
        ankle_angle = leg_joints.get(f'{leg}_ankle', 0.0)
        
        # Get link lengths
        thigh_length = self.link_lengths['thigh']
        shin_length = self.link_lengths['shin']
        
        # Calculate hip position (relative to body center)
        # For this simple model, we'll assume hip is at (0, 0, 0) in leg frame
        hip_x, hip_y, hip_z = 0.0, 0.0 if leg == "left" else -0.1, 0.0  # Left hip offset in y
        
        # Calculate knee position relative to hip
        # In a 2D planar model: x = length * cos(angle), z = length * sin(angle)
        # But we need to account for both hip and knee angles
        knee_x = thigh_length * math.cos(hip_angle)
        knee_z = -thigh_length * math.sin(hip_angle)  # Negative because z-axis typically points down in forward direction
        
        # Calculate ankle position relative to knee
        # The knee angle is relative to the thigh
        combined_angle = hip_angle + knee_angle
        ankle_x = knee_x + shin_length * math.cos(combined_angle)
        ankle_z = knee_z - shin_length * math.sin(combined_angle)
        
        # Calculate foot position relative to ankle
        # Ankle angle is relative to the shin
        combined_angle2 = hip_angle + knee_angle + ankle_angle
        foot_x = ankle_x + self.link_lengths['foot'] * math.cos(combined_angle2)
        foot_z = ankle_z - self.link_lengths['foot'] * math.sin(combined_angle2)
        
        # Calculate final position relative to hip
        final_x = hip_x + foot_x
        final_y = hip_y  # For simplicity, just the offset
        final_z = hip_z + foot_z
        
        return (final_x, final_y, final_z)
    
    def inverse_kinematics_leg(self, target_pos: Tuple[float, float, float], leg: str = "left") -> Dict[str, float]:
        """
        Calculate inverse kinematics for a leg to reach a target position
        
        Args:
            target_pos: (x, y, z) target position relative to hip
            leg: "left" or "right"
        
        Returns:
            Dictionary with required joint angles in radians
        """
        target_x, target_y, target_z = target_pos
        
        # Calculate the distance from hip to target (in x-z plane)
        # Adjust for leg offset in y direction
        leg_offset = 0.1 if leg == "left" else -0.1
        distance = math.sqrt((target_x)**2 + (target_z)**2)
        
        # Get link lengths
        thigh_length = self.link_lengths['thigh']
        shin_length = self.link_lengths['shin']
        
        # Check if target is reachable
        max_reach = thigh_length + shin_length
        if distance > max_reach:
            # Return joint angles for maximum reach in target direction
            print(f"Warning: Target out of reach for {leg} leg")
            ratio = max_reach / distance
            target_x *= ratio
            target_z *= ratio
            distance = max_reach
        
        # Calculate knee angle using law of cosines
        cos_knee_angle = (thigh_length**2 + shin_length**2 - distance**2) / (2 * thigh_length * shin_length)
        # Clamp to valid range to prevent math domain errors
        cos_knee_angle = max(-1, min(1, cos_knee_angle))
        knee_angle = math.pi - math.acos(cos_knee_angle)
        
        # Calculate hip angle
        # First get the angle to the target
        target_angle = math.atan2(-target_z, target_x)  # Negative z because we're using a different convention
        
        # Calculate the angle from hip to knee in the triangle formed
        cos_hip_internal = (thigh_length**2 + distance**2 - shin_length**2) / (2 * thigh_length * distance)
        cos_hip_internal = max(-1, min(1, cos_hip_internal))
        hip_internal = math.acos(cos_hip_internal)
        
        hip_angle = target_angle + hip_internal
        
        # Calculate ankle angle to achieve desired foot orientation
        # For simplicity, we'll maintain a neutral foot orientation
        ankle_angle = -hip_angle - knee_angle  # This counteracts the hip and knee motion
        
        # Apply joint limits
        hip_min, hip_max = self.joint_limits[f'{leg}_hip']
        knee_min, knee_max = self.joint_limits[f'{leg}_knee']
        ankle_min, ankle_max = self.joint_limits[f'{leg}_ankle']
        
        hip_angle = max(hip_min, min(hip_max, hip_angle))
        knee_angle = max(knee_min, min(knee_max, knee_angle))
        ankle_angle = max(ankle_min, min(ankle_max, ankle_angle))
        
        return {
            f'{leg}_hip': hip_angle,
            f'{leg}_knee': knee_angle,
            f'{leg}_ankle': ankle_angle
        }


class HumanoidDynamics:
    """
    Implements basic dynamics calculations for the humanoid robot
    """
    
    def __init__(self, mass_distribution: Dict[str, float] = None):
        # Default mass distribution (in kg)
        self.mass_distribution = mass_distribution or {
            'head': 2.0,
            'torso': 8.0,
            'left_thigh': 2.0,
            'left_shin': 1.5,
            'left_foot': 0.8,
            'right_thigh': 2.0,
            'right_shin': 1.5,
            'right_foot': 0.8,
            'left_upper_arm': 1.2,
            'left_lower_arm': 0.8,
            'right_upper_arm': 1.2,
            'right_lower_arm': 0.8,
            'pelvis': 10.0  # Including base/pelvis
        }
        
        # Calculate total mass
        self.total_mass = sum(self.mass_distribution.values())
    
    def calculate_center_of_mass(self, joint_positions: Dict[str, Any]) -> Tuple[float, float, float]:
        """
        Calculate the center of mass of the humanoid based on joint positions
        
        Args:
            joint_positions: Dictionary with joint positions and orientations
        
        Returns:
            (x, y, z) position of center of mass
        """
        # For simplicity, this is a placeholder implementation
        # In a real system, we would calculate the weighted average 
        # of the center of mass of each link based on its position
        return (0.0, 0.0, 0.8)  # Approximate COM position at 0.8m height
    
    def calculate_stability_margin(self, foot_positions: Dict[str, Tuple[float, float, float]]) -> float:
        """
        Calculate the stability margin based on foot positions
        
        Args:
            foot_positions: Dictionary with 'left' and 'right' foot positions
        
        Returns:
            Stability margin (distance from COM projection to edge of support polygon)
        """
        if len(foot_positions) < 2:
            # Single support phase
            if 'left' in foot_positions:
                support_polygon = [foot_positions['left']]
            elif 'right' in foot_positions:
                support_polygon = [foot_positions['right']]
            else:
                return -1.0  # No support points
        else:
            # Double support phase
            support_polygon = [foot_positions['left'], foot_positions['right']]
        
        # Calculate the center of the support polygon (for biped)
        support_center_x = sum(pos[0] for pos in support_polygon) / len(support_polygon)
        support_center_y = sum(pos[1] for pos in support_polygon) / len(support_polygon)
        
        # For now, return a simple distance measure
        # In a real implementation, we would calculate the distance to the edge
        # of the support polygon from the COM projection
        com_x, com_y, com_z = self.calculate_center_of_mass({})
        com_projection = (com_x, com_y)
        support_center = (support_center_x, support_center_y)
        
        # Euclidean distance between COM projection and support center
        distance = math.sqrt((com_x - support_center_x)**2 + (com_y - support_center_y)**2)
        
        # Return a "stability margin" (negative if outside support polygon)
        return 0.1 - distance  # Assuming a base stability margin of 0.1m


class BipedalLocomotionController:
    """
    Implements basic bipedal locomotion concepts
    """
    
    def __init__(self, kinematics: HumanoidKinematics):
        self.kinematics = kinematics
        self.step_length = 0.3  # meters
        self.step_height = 0.1  # meters
        self.step_duration = 1.0  # seconds
        self.nominal_height = 0.8  # meters (standing height)
        
        # Gait parameters
        self.stance_phase_ratio = 0.6  # 60% of step in stance phase
        self.swing_phase_ratio = 0.4   # 40% of step in swing phase
    
    def generate_walk_trajectory(self, num_steps: int, direction: str = "forward") -> List[Dict[str, float]]:
        """
        Generate a walking trajectory for the specified number of steps
        
        Args:
            num_steps: Number of steps to generate
            direction: "forward", "backward", "left", "right"
        
        Returns:
            List of joint configuration dictionaries for each step
        """
        trajectory = []
        
        # Starting position
        current_pos = [0.0, 0.0, 0.0]  # x, y, z
        
        # Define step offset based on direction
        if direction == "forward":
            step_offset = [self.step_length, 0.0, 0.0]
        elif direction == "backward":
            step_offset = [-self.step_length, 0.0, 0.0]
        elif direction == "left":
            step_offset = [0.0, self.step_length/2, 0.0]
        elif direction == "right":
            step_offset = [0.0, -self.step_length/2, 0.0]
        else:
            step_offset = [0.0, 0.0, 0.0]
        
        for step in range(num_steps):
            # Calculate target foot position for this step
            target_pos = [
                current_pos[0] + step_offset[0],
                current_pos[1] + step_offset[1],
                current_pos[2] + step_offset[2]
            ]
            
            # Generate step trajectory (simplified)
            step_trajectory = self._generate_single_step(current_pos, target_pos)
            trajectory.extend(step_trajectory)
            
            # Update current position
            current_pos = target_pos
        
        return trajectory
    
    def _generate_single_step(self, start_pos: List[float], end_pos: List[float]) -> List[Dict[str, float]]:
        """
        Generate a trajectory for a single step from start_pos to end_pos
        """
        trajectory = []
        num_points = 10  # Number of intermediate points for the step
        
        for i in range(num_points):
            # Interpolate between start and end position
            t = i / (num_points - 1)  # Normalized time (0 to 1)
            
            # Calculate intermediate position with step arc
            x = start_pos[0] + t * (end_pos[0] - start_pos[0])
            y = start_pos[1] + t * (end_pos[1] - start_pos[1])
            
            # Arc trajectory for foot lift
            z = start_pos[2] + t * (end_pos[2] - start_pos[2])
            
            # Add height to simulate foot lift during swing phase
            if self.stance_phase_ratio < t < 1.0:  # During swing phase
                # Add an arc to lift the foot
                swing_t = (t - self.stance_phase_ratio) / self.swing_phase_ratio
                foot_lift = self.step_height * math.sin(math.pi * swing_t)
                z += foot_lift
            
            # Calculate required joint angles to reach this position
            # This is a simplified calculation
            target_foot_pos = (x, y, z)
            
            # For now, return a placeholder joint configuration
            # In a real implementation, we would calculate inverse kinematics
            joint_config = self.kinematics.inverse_kinematics_leg(target_foot_pos, leg="left")
            trajectory.append(joint_config)
        
        return trajectory
    
    def generate_stand_pose(self) -> Dict[str, float]:
        """
        Generate joint angles for a standing pose
        """
        return {
            'left_hip': 0.0,
            'left_knee': 0.0,
            'left_ankle': 0.0,
            'right_hip': 0.0,
            'right_knee': 0.0,
            'right_ankle': 0.0,
            'left_shoulder': 0.0,
            'left_elbow': -1.57,  # Arms hanging down
            'right_shoulder': 0.0,
            'right_elbow': -1.57,  # Arms hanging down
        }


# Example usage
if __name__ == "__main__":
    # Create kinematics and dynamics instances
    kinematics = HumanoidKinematics()
    dynamics = HumanoidDynamics()
    locomotion = BipedalLocomotionController(kinematics)
    
    # Example: Calculate forward kinematics for a leg position
    leg_joints = {
        'left_hip': 0.1,
        'left_knee': 0.5,
        'left_ankle': -0.2
    }
    foot_pos = kinematics.forward_kinematics_leg(leg_joints, leg="left")
    print(f"Foot position: {foot_pos}")
    
    # Example: Calculate inverse kinematics
    target_pos = (0.3, 0.0, -0.7)  # Target foot position
    joint_angles = kinematics.inverse_kinematics_leg(target_pos, leg="left")
    print(f"Required joint angles: {joint_angles}")
    
    # Example: Generate a walking trajectory
    walk_traj = locomotion.generate_walk_trajectory(2, "forward")
    print(f"Generated {len(walk_traj)} trajectory points for walking")
    
    # Example: Calculate center of mass
    com = dynamics.calculate_center_of_mass({})
    print(f"Center of mass: {com}")
    
    # Example: Calculate stability margin
    foot_positions = {
        'left': (-0.1, 0.1, 0.0),
        'right': (-0.1, -0.1, 0.0)
    }
    stability = dynamics.calculate_stability_margin(foot_positions)
    print(f"Stability margin: {stability}")