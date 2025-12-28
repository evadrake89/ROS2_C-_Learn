from launch import LaunchDescription
from pathlib import Path
#to start a node lets import from launch_ros library
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
#to declare an argument for a launch file
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable, IncludeLaunchDescription #to start another launch file from this launch file
from launch.launch_description_sources import PythonLaunchDescriptionSource
#to run a command from the launch file 
from launch.substitutions import Command, LaunchConfiguration
#to specify directory location
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    arduinobot_description_dir = get_package_share_directory("arduinobot_description")
    model_arg = DeclareLaunchArgument(
        name="model", 
        # get_package_share_directory fucntion is used to get the full path of arduinobot_description package
        default_value=os.path.join(arduinobot_description_dir, "urdf", "arduinobot.urdf.xacro"),
        description="Absolute path to the urdf file"
    )

    gazebo_resource_path = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=[
            str(Path(arduinobot_description_dir).parent.resolve())
        ]
    )

    robot_description = ParameterValue(Command(["xacro ", LaunchConfiguration("model")]))
    robot_state_publisher_node = Node(
        # in the constructor of this class we need to specify the package that contains the node to be started
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description,
                     "use_sim_time": True}] #here the path is variable so we need to get this by argument of launch_description function
    ) 

    # this command is used to start a gazebo simulation with empty environment with a ground and a light source
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory("ros_gz_sim"),
                "launch"
            ), "/gz_sim.launch.py"]
        ),
        launch_arguments=[
            ("gz_args", [" -v 4 -r empty.sdf"])
        ]
    )

    gz_spawn_entity = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=["-topic", "robot_description",
                   "-name", "arduinobot"]
    )

    gz_ros2_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/image_raw@sensor_msgs/msg/Image[gz.msgs.Image",
            "/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo"
        ]
    )

    return LaunchDescription([
        model_arg,
        gazebo_resource_path,
        robot_state_publisher_node,
        gazebo,
        gz_spawn_entity,
        gz_ros2_bridge
    ])