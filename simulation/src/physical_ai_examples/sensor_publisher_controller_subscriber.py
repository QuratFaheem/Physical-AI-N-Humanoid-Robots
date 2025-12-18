# ROS 2 Publisher/Subscriber Example for Physical AI
# This example demonstrates the basic publisher/subscriber pattern in ROS 2
# using the rclpy library for Python.

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float64MultiArray
from sensor_msgs.msg import JointState
import time
import random


class PhysicalAISensorPublisher(Node):
    """
    A ROS 2 node that simulates sensor data publishing for a humanoid robot.
    """
    def __init__(self):
        super().__init__('physical_ai_sensor_publisher')
        
        # Create publishers for different sensor types
        self.joint_state_publisher = self.create_publisher(
            JointState, 
            'humanoid/joint_states', 
            10
        )
        
        self.imu_data_publisher = self.create_publisher(
            Float64MultiArray, 
            'humanoid/imu_data', 
            10
        )
        
        self.camera_data_publisher = self.create_publisher(
            String, 
            'humanoid/camera_data', 
            10
        )
        
        # Create a timer to publish data at 50 Hz
        timer_period = 0.02  # seconds
        self.timer = self.create_timer(timer_period, self.publish_sensor_data)
        
        # Initialize joint names for a simple humanoid model
        self.joint_names = [
            'left_hip', 'left_knee', 'left_ankle',
            'right_hip', 'right_knee', 'right_ankle',
            'left_shoulder', 'left_elbow',
            'right_shoulder', 'right_elbow'
        ]
        
        self.get_logger().info('Physical AI Sensor Publisher Node Started')

    def publish_sensor_data(self):
        """
        Publish simulated sensor data for the humanoid robot.
        """
        # Publish joint states
        joint_msg = JointState()
        joint_msg.name = self.joint_names
        joint_msg.position = [random.uniform(-1.5, 1.5) for _ in self.joint_names]
        joint_msg.velocity = [random.uniform(-2.0, 2.0) for _ in self.joint_names]
        joint_msg.effort = [random.uniform(-10.0, 10.0) for _ in self.joint_names]
        joint_msg.header.stamp = self.get_clock().now().to_msg()
        joint_msg.header.frame_id = 'base_link'
        
        self.joint_state_publisher.publish(joint_msg)
        
        # Publish IMU data
        imu_msg = Float64MultiArray()
        imu_msg.data = [
            random.uniform(-9.81, 9.81),  # Accel X
            random.uniform(-1.0, 1.0),   # Accel Y
            random.uniform(-1.0, 1.0),   # Accel Z
            random.uniform(-0.1, 0.1),   # Gyro X
            random.uniform(-0.1, 0.1),   # Gyro Y
            random.uniform(-0.1, 0.1),   # Gyro Z
        ]
        self.imu_data_publisher.publish(imu_msg)
        
        # Publish camera data (simulated as string representation)
        camera_msg = String()
        camera_msg.data = f"Frame_{int(time.time() * 1000)}: Simulated camera data"
        self.camera_data_publisher.publish(camera_msg)


class PhysicalAIControllerSubscriber(Node):
    """
    A ROS 2 node that subscribes to sensor data and publishes control commands.
    This demonstrates the perception-action loop in Physical AI.
    """
    def __init__(self):
        super().__init__('physical_ai_controller_subscriber')
        
        # Create subscribers for sensor data
        self.joint_state_subscription = self.create_subscription(
            JointState,
            'humanoid/joint_states',
            self.joint_state_callback,
            10
        )
        
        self.imu_data_subscription = self.create_subscription(
            Float64MultiArray,
            'humanoid/imu_data',
            self.imu_data_callback,
            10
        )
        
        self.camera_data_subscription = self.create_subscription(
            String,
            'humanoid/camera_data',
            self.camera_data_callback,
            10
        )
        
        # Create publisher for joint commands
        self.joint_command_publisher = self.create_publisher(
            JointState,
            'humanoid/joint_commands',
            10
        )
        
        self.get_logger().info('Physical AI Controller Subscriber Node Started')
        
        # Store state for control decisions
        self.current_joint_positions = {}
        self.imu_data = None
        self.camera_data = None

    def joint_state_callback(self, msg):
        """
        Process joint state messages from the sensor publisher.
        """
        self.get_logger().info(f'Received joint states for {len(msg.name)} joints')
        
        # Store current joint positions for control decisions
        for i, name in enumerate(msg.name):
            if i < len(msg.position):
                self.current_joint_positions[name] = msg.position[i]
        
        # Example control decision: send commands to maintain neutral position
        self.publish_joint_commands()

    def imu_data_callback(self, msg):
        """
        Process IMU data messages.
        """
        self.get_logger().info(f'Received IMU data: {msg.data[:3]} (acceleration)')
        self.imu_data = msg.data

    def camera_data_callback(self, msg):
        """
        Process camera data messages.
        """
        self.get_logger().info(f'Received camera data: {msg.data[:50]}...')
        self.camera_data = msg.data

    def publish_joint_commands(self):
        """
        Publish joint commands based on current sensor data and control logic.
        """
        if not self.current_joint_positions:
            return
            
        # Create joint command message
        cmd_msg = JointState()
        cmd_msg.header.stamp = self.get_clock().now().to_msg()
        cmd_msg.header.frame_id = 'base_link'
        
        # Example: Command neutral position with some variation
        for joint_name in self.current_joint_positions.keys():
            cmd_msg.name.append(joint_name)
            # Move toward neutral position (0.0) with some variation
            neutral_cmd = random.uniform(-0.1, 0.1)
            cmd_msg.position.append(neutral_cmd)
        
        self.joint_command_publisher.publish(cmd_msg)
        self.get_logger().info(f'Published joint commands for {len(cmd_msg.name)} joints')


def main(args=None):
    """
    Main function to run the Physical AI sensor publisher and controller subscriber.
    This demonstrates the perception-action loop in ROS 2.
    """
    rclpy.init(args=args)
    
    # Create both nodes
    sensor_publisher = PhysicalAISensorPublisher()
    controller_subscriber = PhysicalAIControllerSubscriber()
    
    # Create an executor to handle multiple nodes
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(sensor_publisher)
    executor.add_node(controller_subscriber)
    
    try:
        sensor_publisher.get_logger().info('Starting Multi-threaded ROS 2 nodes...')
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        sensor_publisher.get_logger().info('Shutting down nodes...')
        executor.shutdown()
        sensor_publisher.destroy_node()
        controller_subscriber.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()