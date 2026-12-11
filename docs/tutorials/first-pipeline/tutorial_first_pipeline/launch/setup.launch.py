"""SETUP: only the amplifier and the visualizer, to check the signal and the impedances of the cap. Nothing is saved.

    ros2 launch tutorial_first_pipeline setup.launch.py amplifier:=gusbamp
"""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

CFG = Path(get_package_share_directory('tutorial_first_pipeline')) / 'config'
GDF = Path(get_package_share_directory('ros2neuro_devel_test')) / 'data' / 'test.gdf'


def setup(context):
    amplifier = LaunchConfiguration('amplifier').perform(context)
    parameters = [str(CFG / ('acquisition_%s.yaml' % amplifier)), {'acquisition.autostart': True}]
    if amplifier == 'gdf':
        parameters.append({'acquisition.filename': str(GDF)})
    return [Node(package='ros2neuro_acquisition', executable='acquisition', name='acquisition', output='screen', parameters=parameters),
            Node(package='ros2neuro_visualizer', executable='neuroviz', output='screen')]


def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('amplifier', default_value='gusbamp', description='gusbamp | eego | lsl | gdf'),
                              OpaqueFunction(function=setup)])
