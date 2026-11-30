# Your first BCI programs

The second group of the [ROS2neuro tutorials](../index.md). Now you write programs of your own, small ones, on top of a stack that already works: a node that computes the band power of a channel,
a window that follows it, a node that raises an event when a power crosses a threshold, a blink detector. The last tutorial returns to the whole pipeline, with a deep-learning model.
You need the [Start here](../start-here/index.md) tutorials: here the pipeline is a tool, not the subject.

## What is in this menu

The tutorials are listed from the easiest to the hardest, and each one needs the ones before it: the first two go together (the window shows the number the first one computes), the
third is the base of the blink detector, and the last puts the group together in a complete pipeline.

| # | Tutorial | You will learn | Code |
|---|---|---|---|
| 7 | [Compute the band power of a channel](../band-power/index.md) | square, moving average and logarithm of a band-passed channel, in a node with tested maths | `tutorial_band_power` |
| 8 | [A feedback window that follows the band power](../feedback-gui/index.md) | a window with a bar that follows the band power of a channel (Python, tkinter) | `tutorial_feedback_gui` |
| 9 | [Raising an event when a channel power crosses a threshold](../power-threshold-event/index.md) | read a `NeuroFrame`, compute power, hysteresis, publish a `NeuroEvent` aligned with the data | `tutorial_power_threshold` |
| 10 | [Detect eye blinks (EOG)](../eog-check/index.md) | a 1-10 Hz filter chain in front of a blink node that publishes the start and the end of every blink (1.5 s, a parameter) as events; and what the stack does not do yet with such an event | `tutorial_eog_check` |
| 11 | [A complete pipeline with a deep-learning model](../dl-pipeline/index.md) | the same chain with a Buffer and a ShallowNet instead of a Welch and a Gaussian: what changes and what does not | `dl_pipeline.launch.py` and its yaml |

## What you will do

* **7-8: a number and a picture of it.** The band power of an alpha channel, as a stream of numbers, and a window with a bar that grows with it.
* **9-10: from a signal to an event.** A power that crosses a threshold becomes an event on the bus, aligned with the data; the same idea, with its own filter chain and an event of fixed duration, detects the blink of an eye.
* **11: another complete pipeline.** The one of the first group, with a deep-learning model in place of the classic decoder: you see which stages change and which do not.

They are the tutorials *band power calculation*, *a simple blink detector* and *creation of a simple feedback GUI* of the [ROS-Neuro tutorials](https://sites.google.com/view/ros-neurotutorial/ros-neuro-tutorial) of the ROS 1 version, rewritten for ROS 2: see the
[table of the ROS2neuro tutorials](../index.md#where-the-ros-neuro-tutorials-went).

## Where to go from here

[Extending the stack](../extending/index.md): write C++ plugins for the stack.
