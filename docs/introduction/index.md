# Introduction to ROS 2

ROS2neuro is a set of **ROS 2** programs, so a little ROS 2 is needed before anything else. This section is the minimum, in the order you need it. It follows the introduction of the
[ROS-Neuro tutorials](https://sites.google.com/view/ros-neurotutorial/ros-neuro-tutorial) of the ROS 1 version (*a gentle introduction to ROS*, *publishers and subscribers*), rewritten for ROS 2 and for ROS2neuro.
If you already know ROS 2, skip it and go to the [ROS2neuro tutorials](../tutorials/index.md).

## What is in this menu

| Page | What you do | Read it to... |
|---|---|---|
| Introduction to ROS 2 (this page) | read, a few minutes | know what ROS 2 is made of and which command replaces which ROS 1 command |
| [Nodes, topics, services, parameters and launch files](../tutorials/ros2-basics/index.md) | start the demo nodes of ROS 2 and look at them with the `ros2` commands | see the five ideas working, with no code of your own |
| [Your first publisher and subscriber](../tutorials/publisher-subscriber/index.md) | write, build and run a talker and a listener | write your first two nodes, the shape of every node of the stack |

## What ROS 2 is

ROS 2 (the *Robot Operating System*) is not an operating system: it is a set of libraries and tools to build a program as **many small programs that talk to each other**. Each small program does one
thing and can be written in C++ (`rclcpp`) or Python (`rclpy`); a layer underneath (DDS) takes care of the network, on one computer or on many. That is exactly the idea of ROS2neuro: each stage of a BCI
(the amplifier, the filters, the decoder, the feedback) is one program, and you replace or add one without touching the others.

## The pieces

| Piece | What it is | In ROS2neuro |
|---|---|---|
| **Package** | the smallest unit you can build and release: code, a `package.xml` and a `CMakeLists.txt` (or `setup.py`) | [`ros2neuro_acquisition`](../packages/acquisition/index.md), [`ros2neuro_filters`](../packages/filters/index.md), ... ([Packages](../packages/index.md)) |
| **Workspace** | a folder with the sources (`src/`) of many packages, built together with `colcon build` | `ros2neuro_ws` |
| **Node** | a running program that does one thing | `acquisition`, `filters`, `decoder`, `feedback`, ... |
| **Message** | a typed structure of data | `NeuroFrame`, `NeuroEvent`, ... ([Messages](../concepts/messages.md)) |
| **Topic** | a named channel: nodes *publish* messages on it and others *subscribe*, without knowing each other | `/acquisition/neurodata`, `/neuroevent` ([Topics and services](../concepts/topics.md)) |
| **Service** | a question with an answer: one node asks, another replies | `/acquisition/start`, `/reset` of the integrator |
| **Parameter** | a setting of a node, with a name and a value | `acquisition.framerate`, the `cutoff` of a filter |
| **Launch file** | a file that starts many nodes, with their parameters, with one command | the launchers of [`ros2neuro_devel_test`](../reproducibility/packages/index.md) |

The two pages above show every one of them at work.

## If you come from ROS 1

The ROS-Neuro tutorials of the ROS 1 version use the commands on the left; these are the ones on the right.

| ROS 1 | ROS 2 |
|---|---|
| `roscore` (the master) | **not needed**: the nodes find each other by themselves, you just start them ([QoS, discovery and domains](../concepts/ros2/qos.md)) |
| `rosrun package node` | `ros2 run package executable` |
| `roslaunch package file.launch` | `ros2 launch package file.launch.py` (Python, XML or YAML launch files) |
| `rostopic list` / `echo` / `pub` | `ros2 topic list` / `echo` / `pub` |
| `rosservice call` | `ros2 service call` |
| `rosparam get` / `set`, the parameter server | `ros2 param get` / `set`: a parameter belongs to **one node**, there is no global server ([Parameters](../concepts/ros2/parameters.md)) |
| `rosnode list` | `ros2 node list` |
| `rosbag` | `ros2 bag` |
| `rospy`, `roscpp` | `rclpy`, `rclcpp` |
| `catkin_make` | `colcon build` |

## Where to go from here

| If you want to... | Go to |
|---|---|
| see nodes, topics and services working | [Nodes, topics, services, parameters and launch files](../tutorials/ros2-basics/index.md) |
| write a node | [Your first publisher and subscriber](../tutorials/publisher-subscriber/index.md) |
| go deeper on what ROS2neuro uses of ROS 2 | [ROS 2 concepts](../concepts/ros2/index.md) |
| start with the stack | [ROS2neuro tutorials](../tutorials/index.md) |
