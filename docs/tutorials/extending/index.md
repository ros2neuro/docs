# Extending the stack

The third group of the [ROS2neuro tutorials](../index.md). From here you write **C++ for the stack**: plugins that the stack loads, and nodes that live next to it. The pluginlib mechanism
behind them is in [Plugins (pluginlib)](../../concepts/ros2/plugins.md) and the list of the families in [Plugin families](../../concepts/plugins.md). You need the tutorials of the
[first group](../start-here/index.md); the ones of [Your first BCI programs](../first-programs/index.md) help but are not required.

## What is in this menu

The tutorials are listed from the easiest to the hardest, and each one needs the ones before it: the two first are the same recipe for two families of plugins; the third combines a plugin with a
node that talks to a robot; the last uses a bridge to other software (a browser, Unity) and needs more tools than the rest.

| # | Tutorial | You will learn | Code |
|---|---|---|---|
| 12 | [Write a filter plugin](../filter-plugin/index.md) | the filter interface, plugin registration, a unit test, loading it in the chain | `tutorial_filter_plugin` |
| 13 | [Write an integrator plugin](../integrator-plugin/index.md) | the integrator interface, state and reset, runtime parameters | `tutorial_integrator_plugin` |
| 14 | [Control a robot in sync with the feedback](../robot-control/index.md) | write a control plugin for a robot (it takes a `NeuroPrediction`) and a node that synchronizes it with the feedback by the header of the messages | `tutorial_robot_control` |
| 15 | [Feedback in virtual reality (WebXR and Unity)](../vr-feedback/index.md) | send the flow of the feedback to a WebXR page (tested) and to Unity (example) through rosbridge | `webxr/`, `unity/` |

## What you will do

* **12-13: your first plugin.** A filter and an integrator: the interface to derive from, how to register the class, a test that does not need ROS, and how the node loads it with a parameter.
* **14: a control for a robot.** A plugin of the control family that turns the probabilities into robot commands, and a node that keeps the robot and the feedback window in step.
* **15: another window.** The flow of the feedback sent to a web page or to Unity, to show it in virtual reality.

## Where to go from here

[Packages](../../packages/index.md) for the base class of every family, and [Reproducibility](../../reproducibility/index.md) to test what you wrote against the numbers of the stack.
