"""
Bipedal Locomotion Concepts Implementation

This module implements various bipedal locomotion concepts including
walking, standing, and balance control for the humanoid robot.
"""

import numpy as np
import math
from typing import Dict, List, Tuple
from .humanoid_kinematics_dynamics import HumanoidKinematics, BipedalLocomotionController


class WalkingPatternGenerator:
    """
    Generates walking patterns for bipedal locomotion
    """
    
    def __init__(self, step_length: float = 0.3, step_height: float = 0.1, step_duration: float = 1.0):
        self.step_length = step_length
        self.step_height = step_height
        self.step_duration = step_duration
        self.kinematics = HumanoidKinematics()
        
        # Zero-moment point (ZMP) related parameters
        self.nominal_zmp_x = 0.0
        self.nominal_zmp_y = 0.0
    
    def generate_walk_pattern(self, num_steps: int, walking_speed: float = 1.0) -> List[Dict]:
        """
        Generate a complete walking pattern for the specified number of steps
        
        Args:
            num_steps: Number of steps to generate
            walking_speed: Relative speed factor (1.0 = normal speed)
        
        Returns:
            List of dictionaries containing joint configurations and timing info for each step
        """
        pattern = []
        
        # Adjust timing based on speed
        adjusted_duration = self.step_duration / walking_speed
        
        for step in range(num_steps):
            # Generate the step pattern
            step_pattern = self._generate_single_step_pattern(adjusted_duration)
            pattern.extend(step_pattern)
        
        return pattern
    
    def _generate_single_step_pattern(self, duration: float) -> List[Dict]:
        """
        Generate a single step pattern with proper timing
        """
        # For this implementation, we'll create a simplified pattern
        # In a real implementation, this would involve more complex ZMP-based control
        
        # Break the step into phases: loading, push-off, swing, heel-strike, recovery
        phases = [
            ("loading", 0.1),      # 10% of step time
            ("push_off", 0.2),     # 20% of step time
            ("swing", 0.4),        # 40% of step time
            ("heel_strike", 0.2),  # 20% of step time
            ("recovery", 0.1)      # 10% of step time
        ]
        
        pattern = []
        time_accumulated = 0.0
        
        for phase_name, phase_duration_ratio in phases:
            phase_duration = duration * phase_duration_ratio
            
            # Generate key poses for this phase
            pose = self._generate_phase_pose(phase_name)
            pattern.append({
                "time": time_accumulated,
                "duration": phase_duration,
                "phase": phase_name,
                "joint_angles": pose,
                "zmp_target": self._calculate_zmp_target(phase_name)
            })
            
            time_accumulated += phase_duration
        
        return pattern
    
    def _generate_phase_pose(self, phase: str) -> Dict[str, float]:
        """
        Generate target joint angles for a specific walking phase
        """
        # This is a simplified implementation
        # In a real system, these would be computed based on dynamics
        if phase == "loading":
            return {
                'left_hip': 0.05,
                'left_knee': 0.1,
                'left_ankle': -0.05,
                'right_hip': -0.05,
                'right_knee': -0.1,
                'right_ankle': 0.05,
                'left_shoulder': 0.0,
                'left_elbow': -1.0,
                'right_shoulder': 0.0,
                'right_elbow': -1.0
            }
        elif phase == "push_off":
            return {
                'left_hip': 0.1,
                'left_knee': 0.15,
                'left_ankle': -0.1,
                'right_hip': -0.15,
                'right_knee': -0.2,
                'right_ankle': 0.15,
                'left_shoulder': 0.02,
                'left_elbow': -1.1,
                'right_shoulder': -0.02,
                'right_elbow': -0.9
            }
        elif phase == "swing":
            return {
                'left_hip': 0.2,
                'left_knee': 0.3,
                'left_ankle': -0.2,
                'right_hip': -0.1,
                'right_knee': 0.05,
                'right_ankle': -0.05,
                'left_shoulder': 0.05,
                'left_elbow': -1.2,
                'right_shoulder': -0.05,
                'right_elbow': -0.8
            }
        elif phase == "heel_strike":
            return {
                'left_hip': 0.1,
                'left_knee': 0.2,
                'left_ankle': -0.15,
                'right_hip': 0.0,
                'right_knee': 0.0,
                'right_ankle': 0.0,
                'left_shoulder': 0.03,
                'left_elbow': -1.15,
                'right_shoulder': -0.03,
                'right_elbow': -0.85
            }
        elif phase == "recovery":
            return {
                'left_hip': 0.0,
                'left_knee': 0.0,
                'left_ankle': 0.0,
                'right_hip': 0.0,
                'right_knee': 0.0,
                'right_ankle': 0.0,
                'left_shoulder': 0.0,
                'left_elbow': -1.1,
                'right_shoulder': 0.0,
                'right_elbow': -1.1
            }
        else:
            return self.kinematics.generate_stand_pose()


class BalanceController:
    """
    Implements balance control algorithms for the humanoid robot
    """
    
    def __init__(self, robot_height: float = 0.8):
        self.robot_height = robot_height
        self.com_height = robot_height * 0.55  # COM at approximately 55% of height
        self.g = 9.81  # Gravity constant
        
        # Control parameters
        self.zmp_tolerance = 0.05  # 5cm tolerance
        self.com_tolerance = 0.03  # 3cm tolerance
    
    def calculate_capture_point(self, com_pos: Tuple[float, float, float], 
                                com_vel: Tuple[float, float, float]) -> Tuple[float, float]:
        """
        Calculate the capture point for balance control
        
        Args:
            com_pos: Center of mass position (x, y, z)
            com_vel: Center of mass velocity (vx, vy, vz)
        
        Returns:
            Capture point (x, y) where the robot should step to capture balance
        """
        com_x, com_y, com_z = com_pos
        vx, vy, vz = com_vel
        
        # Calculate the time constant for inverted pendulum
        omega = math.sqrt(self.g / self.com_height)
        
        # Calculate capture point
        capture_x = com_x + vx / omega
        capture_y = com_y + vy / omega
        
        return (capture_x, capture_y)
    
    def generate_balance_correction(self, measured_zmp: Tuple[float, float], 
                                    desired_zmp: Tuple[float, float]) -> Dict[str, float]:
        """
        Generate balance correction joint angles based on ZMP error
        
        Args:
            measured_zmp: Actual Zero Moment Point (x, y) from sensors
            desired_zmp: Desired Zero Moment Point (x, y)
        
        Returns:
            Joint angle modifications to correct balance
        """
        zmp_error_x = desired_zmp[0] - measured_zmp[0]
        zmp_error_y = desired_zmp[1] - measured_zmp[1]
        
        # Simple PD controller for balance correction
        kp = 0.8  # Proportional gain
        kd = 0.2  # Derivative gain (would need velocity in real implementation)
        
        # Generate corrective joint angles based on ZMP error
        correction = {
            'left_hip': kp * zmp_error_x * 0.3,
            'right_hip': -kp * zmp_error_x * 0.3,
            'left_ankle': kp * zmp_error_y * 0.5,
            'right_ankle': -kp * zmp_error_y * 0.5,
            'left_knee': kp * zmp_error_x * 0.1,
            'right_knee': -kp * zmp_error_x * 0.1
        }
        
        return correction
    
    def _calculate_zmp_target(self, phase: str) -> Tuple[float, float]:
        """
        Calculate the target ZMP for a given walking phase
        """
        if phase in ["loading", "push_off"]:
            # Support foot is the stance foot
            return (-0.05, 0.0)  # Slightly in front of ankle
        elif phase in ["swing", "heel_strike", "recovery"]:
            # When the new foot contacts, ZMP shifts
            return (0.05, 0.0)   # Slightly in front of new stance foot
        else:
            return (0.0, 0.0)    # Center of feet for standing


class GaitScheduler:
    """
    Schedules and coordinates gait patterns for the humanoid
    """
    
    def __init__(self):
        self.walking_generator = WalkingPatternGenerator()
        self.balance_controller = BalanceController()
        self.kinematics = HumanoidKinematics()
        
        # State variables
        self.is_walking = False
        self.current_gait_phase = "standing"
        self.step_count = 0
    
    def start_walking(self, step_count: int = 10, speed: float = 1.0):
        """
        Start the walking gait with specified parameters
        """
        self.gait_pattern = self.walking_generator.generate_walk_pattern(step_count, speed)
        self.is_walking = True
        self.current_gait_phase = "loading"
        self.step_count = 0
        print(f"Started walking gait: {step_count} steps at {speed}x speed")
    
    def get_next_step(self, current_state: Dict[str, float], 
                      sensor_feedback: Dict[str, any] = None) -> Dict[str, float]:
        """
        Calculate the next step in the gait based on current state and feedback
        
        Args:
            current_state: Current joint positions and velocities
            sensor_feedback: Optional sensor feedback for adaptive control
        
        Returns:
            Dictionary of target joint angles for next control cycle
        """
        if not self.is_walking or not self.gait_pattern:
            return self.kinematics.generate_stand_pose()
        
        # Get the next pattern from the precomputed gait
        next_pattern_idx = self.step_count % len(self.gait_pattern)
        next_pattern = self.gait_pattern[next_pattern_idx]
        
        # Apply balance corrections if sensor feedback is available
        target_joints = next_pattern["joint_angles"].copy()
        
        if sensor_feedback:
            # Extract ZMP and COM data from sensors
            measured_zmp = sensor_feedback.get("zmp", (0.0, 0.0))
            desired_zmp = next_pattern["zmp_target"]
            
            # Calculate balance correction
            balance_correction = self.balance_controller.generate_balance_correction(
                measured_zmp, desired_zmp
            )
            
            # Apply corrections to target joints
            for joint, correction in balance_correction.items():
                if joint in target_joints:
                    target_joints[joint] += correction
        
        # Check if it's time to advance to next step
        # (this would be based on timing in a real implementation)
        if self._is_step_complete():
            self.step_count += 1
            if self.step_count >= len(self.gait_pattern):
                self.is_walking = False
                print("Finished walking gait")
        
        return target_joints
    
    def _is_step_complete(self) -> bool:
        """
        Check if the current step is complete (simplified for this example)
        """
        # In a real implementation, this would check timing or sensors
        # For now, we'll just return False to continue the pattern
        return False
    
    def stop_walking(self):
        """
        Stop the current walking gait and return to standing pose
        """
        self.is_walking = False
        self.current_gait_phase = "standing"
        print("Stopped walking gait, returning to standing pose")


# Example usage
if __name__ == "__main__":
    # Create the gait scheduler
    scheduler = GaitScheduler()
    
    # Start walking
    scheduler.start_walking(step_count=5, speed=1.0)
    
    # Simulate a few control cycles
    current_state = scheduler.kinematics.generate_stand_pose()
    
    for cycle in range(10):
        # In a real implementation, we would get sensor feedback from the robot
        sensor_feedback = {
            "zmp": (np.random.uniform(-0.02, 0.02), np.random.uniform(-0.01, 0.01)),
            "com": (0.0, 0.0, 0.8)
        }
        
        next_step = scheduler.get_next_step(current_state, sensor_feedback)
        print(f"Control cycle {cycle}: Generated {len(next_step)} joint commands")
        
        # Update current state in simulation
        current_state = next_step
    
    # Stop walking
    scheduler.stop_walking()