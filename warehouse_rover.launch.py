from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Get slam_bot paths
    pkg_share = get_package_share_directory('rover_project')
    world_path = os.path.join(pkg_share, 'worlds', 'Warehouse.world')
    urdf_path = os.path.join(pkg_share, 'urdf', 'slam_rover.urdf')

    # Safety check: world must exist
    if not os.path.exists(world_path):
        raise FileNotFoundError(f" World file not found: {world_path}")
    
    # Read URDF
    with open(urdf_path, 'r') as f:
        robot_desc = f.read()
        
        
    return LaunchDescription([
        # Start Gazebo with moon.world
        ExecuteProcess(
            cmd=[
                'gazebo', '--verbose', world_path,
                '-s', 'libgazebo_ros_init.so',
                '-s', 'libgazebo_ros_factory.so'
            ],
            output='screen'
        ),

        # Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_desc,
                'use_sim_time': True
            }]
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2'
        ),
        Node(
        package='rover_project',
        executable='serial_nodes.py',
        name='rover_project',
        output='screen'
        ),
        #Node(
        #package="rplidar_ros",
        #executable="rplidar_composition",
        #name="rplidar",
        #output="screen",
        #parameters=[{
       #"serial_port": "/dev/ttyUSB1",
       #"serial_baudrate": 115200,  # For A1/A2
       #"frame_id": "laser_frame",
       #"inverted": False,
       #"angle_compensate": True
        # }]
        #),
    

        # Spawn rover into Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', 'rover',
                '-topic', 'robot_description',
                '-x', '2.0',   # Starting position inside warehouse
                '-y', '1.0',   
                '-z', '0.1'
            ],
            output='screen'
        ),
        # Autonomous Navigator Node
        #Node(
            #package='rover_project',
            #executable='autonomous_navigator.py',
            #name='autonomous_navigator',
            #output='screen',
            #parameters=[{'use_sim_time': True}]
        #)
    ])
