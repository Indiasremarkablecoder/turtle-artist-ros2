from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    share = get_package_share_directory('turtle_artist')
    params = os.path.join(share, 'config', 'params.yaml')

    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node'),
        Node(
            package='turtle_artist',
            executable='shape_server',
            parameters=[params]
        ),
        Node(package='turtle_artist', executable='stats_node'),
        Node(package='turtle_artist', executable='tf_broadcaster'),
        Node(package='turtle_artist', executable='turtle_follower'),
        TimerAction(
            period=2.0,
            actions=[
                Node(
                    package='turtle_artist',
                    executable='spawn_turtle'
                )
            ]
        )
    ])
