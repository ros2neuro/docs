![ROS2neuro](assets/logo.png){ .home-logo }

# ROS2neuro

**ROS2neuro** is a modular C++ framework for real-time neurophysiological signal acquisition, processing,
decoding and closed-loop Brain-Computer Interface (BCI) applications, built on **ROS 2**.

Every stage of the pipeline is a ROS 2 node whose behaviour is chosen at launch time by loading a **plugin**:
the amplifier, the filters, the decoder, the integrator, the recorder, the protocol and the feedback are all
interchangeable pieces that talk through a small set of messages.

## The loop

[![The ROS2neuro loop](assets/fig_loop.png)](assets/fig_loop.png)

The **signal chain** (acquisition, filters, features, decoder, integrator) turns the amplifier signal into class probabilities. **Control**
decides what to do with them (thresholds, outcome of a trial, reset of the integrator) and sends the values to the **feedback**, which the subject
sees: that closes the loop. The **manager** runs the trials of an experiment and writes their phases on an event bus, which the recorder stores
next to the signal. The dashed boxes are extensions that are not part of the stack: the *Robot Control* is **your** plugin, to drive a robot.
Click the figure to enlarge it; it is explained in [Architecture](concepts/architecture.md).

## The plugins

[![The plugin families of ROS2neuro](assets/fig_plugins.png)](assets/fig_plugins.png)

Every colour is a **family**: a package that defines a base class, and under it the plugins available (the amplifier, the filters, the decoder, the
integrator, the recorder, the control, the protocol, the drawing). You pick one with a parameter and nothing else changes. The package of every family
is written in its header; see [Plugin families](concepts/plugins.md) for the classes and [Plugins (pluginlib)](concepts/ros2/plugins.md) for how to write your own.

!!! info "Which BCIs"
    ROS2neuro has been tested with motor imagery (MI). It should work for any BCI paradigm: the processing stage has no
    fixed implementation, so other paradigms, such as the exogenous SSVEP or P300, can be supported by writing your own processing plugin:
    see [Processing](packages/processing/index.md).

!!! info "Tested on ROS 2 Jazzy"
    All of ROS2neuro was built and tested on **ROS 2 Jazzy** (Ubuntu 24.04), and the Debian packages are built for it:
    see [Installation](installation/index.md). The commands in this documentation use `jazzy`; other releases have not been tested.

## Where to start

<div class="grid cards" markdown>

-   **[Installation](installation/index.md)**

    Three ways to get ROS2neuro: the apt packages, a container (Docker, Podman, Distrobox) or a build from source.

-   **[Introduction to ROS 2](introduction/index.md)**

    The minimum ROS 2 you need: nodes, topics, services, parameters and launch files, with two hands-on pages. Skip it if you know ROS 2.

-   **[Concepts](concepts/index.md)**

    Two menus: the ideas of **ROS 2** that ROS2neuro relies on (plugins, parameter files, QoS, launch files) and the concepts of **ROS2neuro** (architecture, plugin families, messages, topics, protocols, shared parameters).

-   **[Packages](packages/index.md)**

    One page per family of packages (what it does, its plugins, its node and base class) and one per plugin: topics, parameters and how to use it.

-   **[ROS2neuro tutorials](tutorials/index.md)**

    Step-by-step guides, from the easiest to the hardest, in three groups: run a complete pipeline, your first BCI programs, and how to extend the stack.

-   **[BCI decoders training](training/index.md)**

    How to make the models the decoders load: motor imagery with `mi_training` (P300 and SSVEP to come).

-   **[Reproducibility](reproducibility/index.md)**

    The tests of every package and of the whole pipeline, and the MATLAB and Python functions that redo each stage offline and match the nodes.

</div>

## The stack in one paragraph

Data flows from the hardware (or a GDF file) through the **acquisition**, the **filters** and the
**processing** (a Welch spectrum for the classic classifiers, a window of the signal for the deep-learning ones), is
classified by a **decoder** and smoothed by an **integrator**. **Control** knows the
thresholds: it drives a passive **feedback**, decides the outcome of the trials and resets the integrator. A **manager**
runs the trials of a calibration or an evaluation and writes their events. A **recorder** writes everything to GDF/BDF and a **visualizer** shows the signals.

## Conventions used in this documentation

- Package names are written as in the workspace ([`ros2neuro_filters`](packages/filters/index.md)), plugin classes with their full
  pluginlib name ([`ros2neuro::acquisition::XDFDevice`](packages/acquisition/xdf.md)).
- Commands assume a sourced ROS 2 environment (`source /opt/ros/jazzy/setup.bash`) and ROS2neuro installed, from apt or from a workspace (`source install/setup.bash`): see [Installation](installation/index.md).
- Parameters are shown in YAML (`ros__parameters`), the way they are normally passed to a node.
