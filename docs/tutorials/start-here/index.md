# Start here

The first group of the [ROS2neuro tutorials](../index.md). You write **no code of your own**: you start the pieces of the stack one at a time, look at what each one does,
and chain them until you run a complete pipeline. If you have never used ROS 2, do the [Introduction to ROS 2](../../introduction/index.md) first.

## What is in this menu

The tutorials are listed from the easiest to the hardest, and each one needs the ones before it. The **goal** of the group is the last two: build the whole pipeline step by step, and run the
complete one with the manager, the control and the feedback.

| # | Tutorial | You will learn | Code |
|---|---|---|---|
| 1 | [Acquire, view and record the EEG](../acquisition-recording/index.md) | the acquisition node and its YAML, the visualizer, the recorder, a launch file for the three | `tutorial_signal_chain` |
| 2 | [View the signals in the visualizer](../visualizer/index.md) | show the EEG filtered between 2 and 40 Hz and its Welch spectrum, side by side, and the trigger lines | `acquisition_gdf.yaml` |
| 3 | [Build a filter chain](../filter-chain/index.md) | write a chain in YAML, start it, remap its topics, check it in the visualizer | `tutorial_signal_chain` |
| 4 | [Run several filter chains in parallel](../multiple-chains/index.md) | the same node started twice (two bands), chains in parallel and in series | `tutorial_signal_chain` |
| 5 | [Build the whole pipeline step by step](../full-pipeline/index.md) | acquisition, filters, spectrum, decoder and integrator in one launch file, checked stage by stage | `tutorial_signal_chain` |
| 6 | [Run the complete pipeline without hardware](../hardware-free-pipeline/index.md) | the ready-made pipeline with the manager, control and feedback; inspect nodes, topics and events | none |

## What you will do

* **1-2: the signal comes in.** You replay a recorded EEG as if it came from an amplifier, look at it, and record it again in a GDF file.
* **3-4: the signal is cleaned.** A filter chain is a list in a YAML file: you write one, start it, and run two of them in parallel for two bands.
* **5-6: the whole loop.** You add the spectrum, the decoder and the integrator, check each stage, and then run the ready-made pipeline that closes the loop with a manager, a control and a feedback window.

They follow the first tutorials of the [ROS-Neuro tutorials](https://sites.google.com/view/ros-neurotutorial/ros-neuro-tutorial) of the ROS 1 version (acquisition, visualization and recording; EEG filtering): see the
[table of the ROS2neuro tutorials](../index.md#where-the-ros-neuro-tutorials-went).

## Where to go from here

[Your first BCI programs](../first-programs/index.md): write small programs of your own on top of the stack.
