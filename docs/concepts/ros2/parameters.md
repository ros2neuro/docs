# Parameters and parameter files

!!! info ""
    A **ROS 2** idea. The parameters that several ROS2neuro nodes must share are in [Shared parameters](../shared-parameters.md).

A **parameter** is a setting of one node: it has a name, a type and a value. Almost everything that you choose in ROS2neuro is a parameter: the plugin of a stage,
the frame rate of the acquisition, the cutoff of a filter, the thresholds of a control. A node **declares** its parameters (with a default); you can then change
the value when you start the node, with a file, or while it runs.

## What is on this page

| Section | What you find |
|---|---|
| [A parameter file](#a-parameter-file) | the YAML layout: the section is the **name of the node** |
| [Giving the values to a node](#giving-the-values-to-a-node) | from a file, from the command line, from a launch file |
| [Types](#types) | why `16` and `16.0` are not the same |
| [Reading and changing a parameter while the node runs](#reading-and-changing-a-parameter-while-the-node-runs) | `ros2 param` |

## A parameter file

```yaml
/acquisition:                              # the NAME of the node
  ros__parameters:                         # always this word
    acquisition.plugin: ros2neuro::acquisition::XDFDevice
    acquisition.framerate: 16.0
    acquisition.loop: true

/**:                                       # every node
  ros__parameters:
    classes: [773, 771]
```

* The top-level key is the **name of the node** the values are for, not the name of its package or of its executable. A node started with `-r __node:=welch` reads the section
  `/welch`; one started with `name='welch'` in a launch file reads the same. This is the most common reason for a "parameter ignored": the section and the node name differ.
* `/**` is a wildcard: its values are given to **every** node that loads the file. ROS2neuro uses it for the values that several nodes must hold in common
  (the `classes`, the thresholds and the ids of the events): see [Shared parameters](../shared-parameters.md).
* A dot in a name is part of the name: `acquisition.framerate` is one parameter, not a nested one. The node decides its names.
* A value for a parameter that the node never declares is ignored, without an error.

## Giving the values to a node

```bash
# from a file
ros2 run ros2neuro_acquisition acquisition --ros-args --params-file acquisition.yaml

# one value, from the command line (it wins over the file if it comes later)
ros2 run ros2neuro_acquisition acquisition --ros-args --params-file acquisition.yaml -p acquisition.framerate:=32.0

# rename the node, so that it reads another section of the file
ros2 run ros2neuro_processing processing_node --ros-args -r __node:=welch --params-file spectral_nodes.yaml
```

In a [launch file](launch.md) the files and the values are in the `parameters=[...]` argument of `Node(...)`, and the name in `name='...'`.

## Types

A parameter has a type, fixed when the node declares it. A parameter declared as a **double** refuses an integer, and the other way round: write `16.0`, not `16`, for a frame
rate, and `16` for an integer. The same holds for the items of an array: `[1, 1]` is an array of integers and `[0.8, 0.8]` an array of doubles. The ROS2neuro nodes that read
a list of numbers (the `thresholds`, for example) accept both, so `thresholds: [1, 1]` works too. If a node stops at start with a message about the type of a parameter,
look at the decimal point first.

## Reading and changing a parameter while the node runs

```bash
ros2 param list /control                      # the parameters of a node
ros2 param get /control thresholds
ros2 param set /control thresholds "[0.9, 0.9]"
ros2 param dump /control                      # the whole set, as YAML: a file to start from
```

A node decides which parameters it lets you change. In ROS2neuro the thresholds of a control can change while it runs (the feedback follows them), while the
`classes` or the ids of the events are read once, at start. A refused value answers with the reason.

!!! warning "Launch files in YAML"
    A launch file written in YAML replaces `$(var ...)` also **inside comments**: do not write that text literally in a comment.

---

**Next:** [QoS, discovery and domains](qos.md) · [back to ROS 2 concepts](index.md)
