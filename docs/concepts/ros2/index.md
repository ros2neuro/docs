# ROS 2 concepts

Ideas of **ROS 2 itself** that ROS2neuro relies on, in the way ROS2neuro uses them. If you have never used ROS 2, start from the
[Introduction to ROS 2](../../introduction/index.md): it explains nodes, topics, services and parameters from the beginning. Here we assume you know what those are and go one
step further: how a class is loaded from a parameter, how a parameter file is read, why a node misses messages, how a pipeline is started.

## What is in this menu

| Page | The question it answers | Read it to... |
|---|---|---|
| [Plugins (pluginlib)](plugins.md) | how does a node load a class chosen by a parameter? | understand `plugins.xml`, the class loader and what makes the pieces of ROS2neuro interchangeable |
| [Parameters and parameter files](parameters.md) | where do the values of a node come from? | write a YAML file for a node, know that its section is the **name of the node**, change a value while it runs |
| [QoS, discovery and domains](qos.md) | why does a node miss the first messages, or hear another session? | understand `transient local` and `volatile`, the wait at start and `ROS_DOMAIN_ID` |
| [Launch files](launch.md) | how do I start ten nodes with one command? | write a launch file with parameters, remaps, delays and the end of the session |

The pages can be read in any order; the first one is the one the whole stack depends on.

## Where to go from here

| If you want to... | Go to |
|---|---|
| see how ROS2neuro uses these ideas | [ROS2neuro concepts](../ros2neuro/index.md) |
| learn ROS 2 from zero | [Introduction to ROS 2](../../introduction/index.md) |
| write a plugin | [Plugins (pluginlib)](plugins.md), then [Extending the stack](../../tutorials/extending/index.md) |
