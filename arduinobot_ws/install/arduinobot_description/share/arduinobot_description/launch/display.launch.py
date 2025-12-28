from launch import LaunchDescription
#to start a node lets import from launch_ros library
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
#to declare an argument for a launch file
from launch.actions import DeclareLaunchArgument
#to run a command from the launch file 
from launch.substitutions import Command, LaunchConfiguration
#to specify directory location
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # here we will define all the components that need to started
    # 1 - Lets start by executiong the first node which is robot_state_publisher node
    model_arg = DeclareLaunchArgument(
        name="model", 
        # get_package_share_directory fucntion is used to get the full path of arduinobot_description package
        default_value=os.path.join(get_package_share_directory("arduinobot_description"), "urdf", "arduinobot.urdf.xacro"),
        description="Absolute path to the urdf file"
    )
    robot_description = ParameterValue(Command(["xacro ", LaunchConfiguration("model")]))
    robot_state_publisher_node = Node(
        # in the constructor of this class we need to specify the package that contains the node to be started
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description}] #here the path is variable so we need to get this by argument of launch_description function
    )
    #Above things will start this node called robot_state_publisher which we used to start like this earlier
    #ros2 run robot_state_publisher robot_state_publisher --ros-args -p robot_description:="$(xacro /home/aditya/Desktop/MyCode/ROS2_Learn_C++/arduinobot_ws/src/arduinobot_description/urdf/arduinobot.urdf.xacro)"
    #######################################################################################################################################

    # 2 - Executing the second node which is joint_state_publisher_gui node
    joint_state_publisher_gui_node = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui"
    )

    # 3 - Executing the third node which is rviz2 node
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen", #because we also want to see the output of this node
        #we want to load the default rviz config
        arguments=["-d", os.path.join(get_package_share_directory("arduinobot_description"), "rviz", "display.rviz")]
    )

    # and this function will return a LaunchDescription Object that contains list of all components
    return LaunchDescription([
        model_arg,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node
    ])