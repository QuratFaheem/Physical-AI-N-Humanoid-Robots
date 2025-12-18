# Launch file for the Physical AI Sensor Publisher and Controller Subscriber example

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Physical AI Sensor Publisher Node
        Node(
            package='physical_ai_examples',
            executable='sensor_publisher',
            name='physical_ai_sensor_publisher',
            parameters=[
                {'use_sim_time': False},
            ],
            output='screen'
        ),
        
        # Physical AI Controller Subscriber Node
        Node(
            package='physical_ai_examples',
            executable='controller_subscriber',
            name='physical_ai_controller_subscriber',
            parameters=[
                {'use_sim_time': False},
            ],
            output='screen'
        )
    ])