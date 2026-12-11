# ROS2neuro tutorials

Step-by-step guides to **use** and **extend** ROS2neuro. Each tutorial has its explanation and its code **in the same folder**, and the code is a
real ROS 2 package that you can build and test yourself (see below). The code shown in each page is included from that package, so what you read is what builds.

New to ROS 2? The two pages of the [Introduction to ROS 2](../introduction/index.md) come first.

## What is in this menu

The tutorials are in four groups, to be followed **in order**. Each group has a page that says in a few lines what its tutorials are about, with a table that links them; the tutorials are then listed in the menu.

| Group | Goal | Tutorials |
|---|---|---|
| [Start here](start-here/index.md) | **run a whole pipeline from zero**: start the pieces one by one and chain them, with no code of your own | [1](acquisition-recording/index.md) [2](visualizer/index.md) [3](filter-chain/index.md) [4](multiple-chains/index.md) [5](full-pipeline/index.md) |
| [Your first full pipeline](first-pipeline/index.md) | **a complete BCI**: calibration, evaluation and control, with an amplifier or from a file | [with hardware](first-pipeline/hardware/index.md), [6: without hardware](hardware-free-pipeline/index.md) |
| [Your first BCI programs](first-programs/index.md) | write small programs of your own on top of the stack: a band power, a feedback window, an event from a power threshold, a blink detector, and a second complete pipeline with a deep-learning model | [7](band-power/index.md) [8](feedback-gui/index.md) [9](power-threshold-event/index.md) [10](eog-check/index.md) [11](dl-pipeline/index.md) |
| [Extending the stack](extending/index.md) | write C++ for the stack: filter and integrator plugins, a control for a robot, feedback in virtual reality | [12](filter-plugin/index.md) [13](integrator-plugin/index.md) [14](robot-control/index.md) [15](vr-feedback/index.md) |

**Order inside a group.** From the easiest to the hardest: a tutorial always comes after the ones it needs; among the others, the ones with no code of your own come first, then Python, then C++,
then the ones that need more tools; the tutorial that puts the group together comes last.

## Where the ROS-Neuro tutorials went

These tutorials follow the [ROS-Neuro tutorials](https://sites.google.com/view/ros-neurotutorial/ros-neuro-tutorial) of the ROS 1 version, rewritten for ROS 2 and for ROS2neuro. Every page of that site has its counterpart here:

| ROS-Neuro tutorial (ROS 1) | Here |
|---|---|
| A) Setup the virtual machine | [Installation](../installation/index.md): the apt packages or a [container](../installation/container.md) replace the virtual machine |
| B) Gentle introduction to ROS | [Introduction to ROS 2](../introduction/index.md) and [Nodes, topics, services, parameters and launch files](ros2-basics/index.md) |
| C) ROS publishers and subscribers | [Your first publisher and subscriber](publisher-subscriber/index.md) |
| 1) Acquisition, visualization and recording | [1. Acquire, view and record the EEG](acquisition-recording/index.md) and [2. View the signals in the visualizer](visualizer/index.md) |
| 2) EEG filtering | [3. Build a filter chain](filter-chain/index.md) and [4. Run several filter chains in parallel](multiple-chains/index.md) |
| 3) A simple blink detector | [10. Detect eye blinks (EOG)](eog-check/index.md): a filter chain of 1-10 Hz, a blink node with a threshold, and `Start` / `End` events on `/neuroevent` (a blink lasts 1.5 s, a parameter) |
| 4) Band power calculation | [7. Compute the band power of a channel](band-power/index.md) |
| 5) Creation of a simple feedback GUI | [8. A feedback window that follows the band power](feedback-gui/index.md) |

## Prerequisites

- A built ROS2neuro workspace on ROS 2, sourced:

  ```bash
  source /opt/ros/jazzy/setup.bash
  source install/setup.bash
  ```

- Basic ROS 2 knowledge: nodes, topics, parameters, `colcon`: the [Introduction to ROS 2](../introduction/index.md) covers it.
- The [Concepts](../concepts/index.md), in particular [Architecture](../concepts/architecture.md), [Messages](../concepts/messages.md) and
  [Plugin families](../concepts/plugins.md).

Only the [With hardware](first-pipeline/hardware/index.md) pages of *Your first full pipeline* need an amplifier, and their launch files also run without one (`amplifier:=gdf`). All the other
tutorials run on the synthetic acquisition, on a replayed GDF file or on the small simulator that comes with the tutorial.

## Building a tutorial package

Every tutorial package is an ordinary ROS 2 package. Put it in the `src/` folder of your workspace (or point
`colcon` to it) and build it:

```bash
colcon build --packages-select tutorial_filter_plugin
colcon test  --packages-select tutorial_filter_plugin
source install/setup.bash
```

```bash
# from anywhere, without copying the package into the workspace
colcon build --paths path/to/docs/tutorials/filter-plugin/tutorial_filter_plugin
```

## Conventions

- Tutorial packages are called `tutorial_*` so they never clash with the packages of the stack.
- The logic that does not need ROS (detectors, power, filters' maths) is in a header that is tested on its own;
  the node is a thin layer around it. Follow the same pattern in your packages.
- Events published by your own nodes should use ids that do not collide with the ones the stack reserves (see
  [Protocols](../concepts/protocols.md#event-codes)).
