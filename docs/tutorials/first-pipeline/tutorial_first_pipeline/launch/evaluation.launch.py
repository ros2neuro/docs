"""EVALUATION: the same trials, the trained decoder moves the wheel.

    ros2 launch tutorial_first_pipeline evaluation.launch.py subject:=sub01 model:=/path/to/manifest.yaml
"""
import os
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, Shutdown, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

CFG = Path(get_package_share_directory('tutorial_first_pipeline')) / 'config'
GDF = Path(get_package_share_directory('ros2neuro_devel_test')) / 'data' / 'test.gdf'    # replayed when amplifier:=gdf
DELAY = 8.0     # s before the amplifier is opened
SETTLE = 5.0    # s more before the signal starts: every node then receives the first frame


def setup(context):
    value = lambda name: LaunchConfiguration(name).perform(context)
    amplifier = value('amplifier')

    # --8<-- [start:acquisition]
    # the amplifier: SWITCHED OFF (autostart false) until every other node is listening
    parameters = [str(CFG / ('acquisition_%s.yaml' % amplifier)), {'acquisition.autostart': False}]
    if amplifier == 'gdf':
        parameters.append({'acquisition.filename': str(GDF)})
    acquisition = Node(package='ros2neuro_acquisition', executable='acquisition', name='acquisition', output='screen', parameters=parameters)
    start = ExecuteProcess(cmd=['ros2', 'service', 'call', '/acquisition/start', 'std_srvs/srv/Empty', '{}'], output='screen')
    # --8<-- [end:acquisition]

    # --8<-- [start:recorder]
    # signal and events in one GDF file
    recordings = os.path.expanduser(value('output'))
    os.makedirs(recordings, exist_ok=True)
    recorder = Node(package='ros2neuro_recorder', executable='recorder', name='recorder', output='screen',
                    parameters=[{'plugin': 'ros2neuro::recorder::XDFRecorder',
                                 'topic_data': '/acquisition/neurodata',
                                 'topic_info': '/acquisition/neurodata_info',
                                 'topic_event': '/neuroevent',
                                 'output': recordings, 'subject': value('subject'), 'task': 'evaluation', 'xdf.file_type': 'gdf'}])
    # --8<-- [end:recorder]

    # --8<-- [start:feedback]
    feedback = Node(package='ros2neuro_feedback', executable='feedback_node', name='feedback', output='screen',
                    parameters=[str(CFG / 'layout.yaml'), str(CFG / 'feedback.yaml')])
    # --8<-- [end:feedback]

    # --8<-- [start:chain]
    # signal -> Laplacian -> Welch PSD -> decoder -> integrator: the remappings link each node to the one before
    pipeline = str(CFG / 'pipeline.yaml')
    chain = [
        Node(package='ros2neuro_filters', executable='filter_chain_node', name='filters', output='screen', parameters=[pipeline],
             remappings=[('/neurodata', '/acquisition/neurodata'), ('~/filtered', '/processing/filtered')]),
        Node(package='ros2neuro_processing', executable='processing_node', name='welch', output='screen', parameters=[pipeline],
             remappings=[('/neurodata', '/processing/filtered'), ('/features', '/processing/psd')]),
        Node(package='ros2neuro_decoder', executable='decoder_node', name='decoder', output='screen',
             parameters=[{'decoder.manifest': os.path.expanduser(value('model'))}],
             remappings=[('/features', '/processing/psd'), ('~/prediction', '/classification/prediction')]),
        Node(package='ros2neuro_integrator', executable='integrator_node', name='integrator', output='screen', parameters=[pipeline]),
    ]
    # --8<-- [end:chain]

    # --8<-- [start:session]
    # control and manager (the trials). When one of them ends, the whole launch ends.
    session = [
        Node(package='ros2neuro_control', executable='control_node', name='control', output='screen', on_exit=Shutdown(),
             parameters=[str(CFG / 'layout.yaml'), str(CFG / 'protocol_evaluation.yaml')]),
        Node(package='ros2neuro_manager', executable='manager_node', name='manager', output='screen', on_exit=Shutdown(),
             parameters=[str(CFG / 'layout.yaml'), str(CFG / 'protocol_evaluation.yaml')]),
    ]
    # --8<-- [end:session]

    # --8<-- [start:order]
    # first the nodes that listen, then the amplifier, and only then the signal is started
    return [recorder, feedback, *chain,
            TimerAction(period=DELAY, actions=[acquisition]),
            TimerAction(period=DELAY + SETTLE, actions=[start] + session)]
    # --8<-- [end:order]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('amplifier', default_value='gusbamp', description='gusbamp | eego | lsl | gdf (no hardware)'),
        DeclareLaunchArgument('subject', default_value='sub01'),
        DeclareLaunchArgument('output', default_value='~/ros2neuro_recordings', description='folder of the GDF files'),
        DeclareLaunchArgument('model', description='manifest.yaml of the trained decoder (required)'),
        OpaqueFunction(function=setup),
    ])
