from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os
from launch.actions import TimerAction

def generate_launch_description():

    pkg_share = get_package_share_directory('my_robot_bringup')

    config = os.path.join(pkg_share, 'config', 'params.yaml')
    layout = os.path.join(pkg_share, 'config', 'plotjuggler_layout.xml')

    plotjuggler_node = Node(
            package='plotjuggler',
            executable='plotjuggler',
            name='plotjuggler',
            arguments=['-l', layout],
            output='screen'
        )
    data_to_array_node = Node(
            package='doosan_ft_interfacer',
            executable='data_to_array',
            name='data_to_arrayer',
            #parameters=[config],
            output='screen'
        )
    admittance_control_node = Node(
            package='doosan_ft_interfacer',
            executable='admittance_control',
            name='admittance_controller',
            parameters=[config],
            output='screen'
        )
    

    return LaunchDescription([

        plotjuggler_node,

        TimerAction(
            period=7.0,
            actions=[admittance_control_node, data_to_array_node]
        )

        

    ])
