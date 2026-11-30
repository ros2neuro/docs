# Launch files

!!! info ""
    A **ROS 2** idea. The first one you meet is in [Introduction to ROS 2](../../tutorials/ros2-basics/index.md#6-launch-files-many-nodes-one-command).

A **launch file** starts many nodes with one command, with their parameters, their topic remaps and, if you want, a delay or a rule for when the session ends. A ROS2neuro pipeline
has ten nodes: a launch file is how you use it.

## What is on this page

| Section | What you find |
|---|---|
| [A launch file](#a-launch-file) | the smallest one that starts a stage of the signal chain |
| [Parameters, names and remaps](#parameters-names-and-remaps) | the three arguments of `Node(...)` you will use all the time |
| [Delays and the end of the session](#delays-and-the-end-of-the-session) | `TimerAction` and `on_exit=Shutdown()` |
| [Arguments and other formats](#arguments-and-other-formats) | `name:=value`, XML and YAML launch files |

## A launch file

Python launch files, the format used in [`ros2neuro_devel_test`](../../reproducibility/packages/index.md):

```python
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='ros2neuro_filters', executable='filter_chain_node', name='filters',
             parameters=['psd_pipeline.yaml'],
             remappings=[('/neurodata', '/acquisition/neurodata'),
                         ('~/filtered', '/processing/filtered')]),
    ])
```

```bash
ros2 launch my_package my_launch.launch.py      # a launch file installed with a package
ros2 launch ~/path/to/my_launch.launch.py       # or by its path
```

## Parameters, names and remaps

* `parameters=[...]` takes parameter files and dictionaries ([Parameters](parameters.md)).
* `name='filters'` is the **name of the node**, and therefore the section of the YAML it reads. Two nodes of the same executable (two filter chains, two processing plugins) need two names.
* `remappings=[('/neurodata', '/acquisition/neurodata')]` connects a topic the node uses with another one: that is how the output of one stage becomes the input of the next without
  touching the code. A name that starts with `~/` is relative to the node.

## Delays and the end of the session

```python
from launch.actions import Shutdown, TimerAction

stage = [ ... ]                                   # the nodes that listen
session = [
    Node(package='ros2neuro_acquisition', executable='acquisition', name='acquisition', ...),
    Node(package='ros2neuro_control', executable='control_node', name='control',
         on_exit=Shutdown()),                       # when this node ends, the whole launch ends
]
return LaunchDescription(stage + [TimerAction(period=3.0, actions=session)])
```

`TimerAction` starts its nodes after a delay: the launch files of [`ros2neuro_devel_test`](../../reproducibility/packages/index.md) use it so that every node is listening before the acquisition and the
protocol start (see [QoS and discovery](qos.md)). `on_exit=Shutdown()` makes the manager and the control end the session when the protocol ends.

## Arguments and other formats

A launch file can declare arguments (`DeclareLaunchArgument('subject', default_value='sub-01')`) that you give on the command line, `ros2 launch ... subject:=sub-02`. A value with spaces needs quotes.
ROS 2 also reads launch files written in XML (`.launch.xml`, as in the tutorial [Detect eye blinks](../../tutorials/eog-check/index.md)) and in YAML: they say the same things
with a different syntax.

---

**Next:** [back to ROS 2 concepts](index.md) · [ROS2neuro concepts](../ros2neuro/index.md)
