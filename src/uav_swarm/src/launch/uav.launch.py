import os
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, RegisterEventHandler, EmitEvent, TimerAction, DeclareLaunchArgument
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    uav_swarm_pkg_path = get_package_share_directory('uav_swarm')
    package_dir = get_package_share_directory('uav_swarm')
    urdf_path = os.path.join(uav_swarm_pkg_path, 'urdf', 'uav.urdf.xacro')
    world_path = os.path.join(uav_swarm_pkg_path, 'worlds', 'hazard.sdf')
    rviz_config_path = os.path.join(uav_swarm_pkg_path, 'rviz', 'rviz.rviz')
    bridge_config_path = os.path.join(uav_swarm_pkg_path, 'config', 'gz_bridge.yaml')
    robot_description = ParameterValue(
        Command(['xacro ', urdf_path, ' namespace:=uav']), 
        value_type=str
    )
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    simulation = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world_path],
        output='screen',
        name='gazebo_simulation'
    )
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time
        }],
        output='screen'
    )
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-x', '0', '-y', '0', '-z', '3'
        ],
        output='screen',
        # Remove namespace if present
        namespace=''
    )
    ros_gz_bridge = Node(
    package='ros_gz_bridge',
    executable='parameter_bridge',
    name='ros_gz_bridge',
    parameters=[
        {
            'use_sim_time': use_sim_time,
            # <-- drop the args, set the bridge config here:
            'config_file': bridge_config_path
        }
    ],
    output='screen'
)

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true'),
        simulation,
        ros_gz_bridge,
        robot_state_publisher_node,
        joint_state_publisher_node,
        spawn_entity,
        rviz_node
    ])