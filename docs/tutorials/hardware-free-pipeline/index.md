# Run the complete pipeline without hardware

**Goal.** Start a complete ROS2neuro pipeline on your computer, from the acquisition to the feedback the subject would see, **without an amplifier**. The EEG comes from a GDF file that
is replayed as if it were live. You will run a calibration, look at what each node publishes, and see where each piece of the [architecture](../../concepts/architecture.md) lives.

It is the **without hardware** path of [Your first full pipeline](../first-pipeline/index.md): first a calibration with your own launch file, then (from section 1) a look inside a ready-made pipeline.

It takes about 10 minutes and needs no code. It is also the quickest way to check that your installation works.

**You will learn**

- which node does which stage, and how they are chained only by topics;
- how to follow one piece of data from the acquisition to the feedback with `ros2 topic`;
- which YAML file configures what, and how to change a parameter and see the effect.

**You need** ROS2neuro [installed](../../installation/index.md) (from apt, or built in a workspace) with the package [`ros2neuro_devel_test`](../../reproducibility/packages/index.md), and a display for the
feedback window.

## Calibration from a file

[Get the package `tutorial_first_pipeline`](../first-pipeline/hardware/index.md#1-get-the-package), then run the calibration with a recorded file in place of the amplifier:

```bash
ros2 launch tutorial_first_pipeline calibration.launch.py amplifier:=gdf
```

The file is `data/test.gdf` of `ros2neuro_devel_test`, replayed as if it were live. After about 20 s the trials start and the wheel moves by itself (about 4 minutes; Ctrl-C to stop). The recording goes to `~/ros2neuro_recordings`.

How the launch file and the YAML files are made is explained step by step in [Calibration](../first-pipeline/hardware/calibration.md): everything is the same, only the acquisition changes:

```yaml title="config/acquisition_gdf.yaml"
--8<-- "first-pipeline/tutorial_first_pipeline/config/acquisition_gdf.yaml"
```

### Evaluation and control: what to change

| You want | Run | What differs, and where it is explained |
|---|---|---|
| evaluation | `evaluation.launch.py amplifier:=gdf model:=...` | the signal chain, a model, `protocol_evaluation.yaml`: [Evaluation](../first-pipeline/hardware/evaluation.md) |
| control | `control.launch.py amplifier:=gdf model:=...` | no manager, `protocol_control.yaml`: [Control](../first-pipeline/hardware/control.md) |

A test model that fits the file is in `ros2neuro_devel_test`:

```bash
MODEL=$(ros2 pkg prefix ros2neuro_devel_test)/share/ros2neuro_devel_test/data/models/gaussian/manifest.yaml
ros2 launch tutorial_first_pipeline evaluation.launch.py amplifier:=gdf model:=$MODEL
```

The file does not follow the cues, so Hit, Miss and Timeout only show that the chain works.

## 1. The plan: what will run

The launcher starts one node per stage of the chain:

```mermaid
flowchart LR
    ACQ["acquisition<br/>XDFDevice (GDF replay)"] --> FIL["filters<br/>Laplacian"]
    FIL --> WEL["welch<br/>PSD 4:2:48 Hz"]
    WEL --> DEC["decoder<br/>Gaussian"]
    DEC --> INT["integrator<br/>Exponential"]
    INT --> CTL["control<br/>Feedback plugin"]
    MAN["manager<br/>Synchronous plugin"] <-->|"events (/neuroevent)"| CTL
    CTL -->|"values, thresholds"| FB["feedback<br/>Bar plugin"]
    MAN -.->|"phases"| FB
    CTL -.->|"outcome"| FB
```

| Node | Package | Plugin or model |
|---|---|---|
| `acquisition` | [`ros2neuro_acquisition`](../../packages/acquisition/index.md) | [`ros2neuro::acquisition::XDFDevice`](../../packages/acquisition/xdf.md), replays `data/test.gdf` in a loop at 16 frames per second |
| `filters` | [`ros2neuro_filters`](../../packages/filters/index.md) | Laplacian spatial filter |
| `welch` | [`ros2neuro_processing`](../../packages/processing/index.md) | plugin [`ros2neuro::processing::Welch`](../../packages/processing/spectral.md): power spectral density, 4 to 48 Hz in steps of 2 |
| `decoder` | [`ros2neuro_decoder`](../../packages/decoder/index.md) | [`ros2neuro::decoder::Gaussian`](../../packages/decoder/gaussian.md), model `data/models/gaussian` (both hands / both feet) |
| `integrator` | [`ros2neuro_integrator`](../../packages/integrator/index.md) | [`ros2neuro::integrator::Exponential`](../../packages/integrator/exponential.md), `alpha 0.98` |
| `control` | [`ros2neuro_control`](../../packages/control/index.md) | [`ros2neuro::control::Feedback`](../../packages/control/feedback.md): reads the integrator, knows the thresholds, drives the feedback |
| `manager` | [`ros2neuro_manager`](../../packages/manager/index.md) | [`ros2neuro::manager::Synchronous`](../../packages/manager/synchronous.md): runs the trials |
| `feedback` | [`ros2neuro_feedback`](../../packages/feedback/index.md) | [`ros2neuro::feedback::Bar`](../../packages/feedback/bar.md), one bar per class |

!!! note "The `welch` node depends on the decoder"
    This pipeline uses a classic decoder (Gaussian), which reads a power spectrum, so a Welch node sits between the filters and
    the decoder. A deep-learning decoder (the test `decoder/shallow`) reads a window of
    the signal instead: there the `welch` node is replaced by a `buffer` node. See [Processing](../../packages/processing/index.md).

## 2. Launch it

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash

ros2 launch ros2neuro_devel_test feedback_bars2.launch.py
```

The launcher has **no command-line arguments**. The choices are two constants at the top of the file, which you edit (it lives in the
`feedback/bars2/` folder of the package [`ros2neuro_devel_test`](../../reproducibility/packages/index.md), in your workspace `src/`):

| Constant | Values | Meaning |
|---|---|---|
| `PROTOCOL` | `protocol_calibration.yaml`, `protocol_evaluation.yaml`, `protocol_control.yaml` | the file of the [protocol](../../concepts/protocols.md) the manager and control run: in the line `PROTOCOL = CFG / 'protocol_evaluation.yaml'` change the word after `protocol_` (as delivered: `evaluation`) |
| `INTEGRATOR` | `exponential`, `buffer` | which integrator plugin (default `exponential`) |

To start it without going through the installed copy, give the path of the file: `ros2 launch ~/ros2neuro_ws/src/ros2neuro_devel_test/feedback/bars2/feedback_bars2.launch.py`.

A window with two bars opens. The log shows each node loading its plugin:

```text
[acquisition]: Loaded plugin 'ros2neuro::acquisition::XDFDevice'
[manager]: Layout: protocol classes [BOTH_HANDS (773), BOTH_FEET (771)], rest_mode=none
[decoder]:   Decoder configured. input='/features' output='~/prediction' type='ros2neuro::decoder::Gaussian'
[control]: Layout: protocol classes [...], output classes [...], rest_mode=none, K=2
[manager]: Synchronous: 8 trials, begins in 15000 ms
```

The manager runs the trials and writes their events; control does the rest. In a **calibration** control drives the bars with an autopilot (the target class rises towards its
threshold), as the subject would do when training a classifier. In an **evaluation** the bars follow the real
output of the classifier and control writes the outcome (Hit, Miss or Timeout), and in **control** control resets the integrator when a class reaches its
threshold. Try the three: edit `PROTOCOL` in the launcher, rebuild (`colcon build --packages-select ros2neuro_devel_test`) and launch again.

!!! note "Calibration and evaluation on a replayed file"
    The GDF is not synchronised with the cues, so the hits and misses of an evaluation only show that the chain
    works, not that the classifier is good.

The session ends by itself when the protocol ends: the manager and control are started with `on_exit="shutdown"`. Close the
window with ESC to end it earlier.

## 3. Look inside

Open a second terminal, source the workspace and inspect the running graph.

**The nodes**

```bash
ros2 node list
```

```text
/acquisition
/control
/decoder
/feedback
/filters
/integrator
/manager
/welch
```

**The topics and their types**

```bash
ros2 topic list -t
```

```text
/acquisition/neurodata          [ros2neuro_msgs/msg/NeuroFrame]
/acquisition/neurodata_info     [ros2neuro_msgs/msg/NeuroFrameInfo]
/processing/filtered            [ros2neuro_msgs/msg/NeuroFrame]
/processing/psd                 [ros2neuro_msgs/msg/NeuroFeature]
/classification/prediction      [ros2neuro_msgs/msg/NeuroPrediction]
/integrated/raw                 [ros2neuro_msgs/msg/NeuroPrediction]
/control_feedback/probabilities [ros2neuro_msgs/msg/NeuroControl]
/neuroevent                     [ros2neuro_msgs/msg/NeuroEvent]
```

Each one is a stage of the chain of [Topics and services](../../concepts/topics.md). Follow the data from the
acquisition to the feedback:

```bash
ros2 topic hz /acquisition/neurodata                        # 16 Hz: the frame rate
ros2 topic echo /processing/psd --field shape --once       # the shape of the PSD feature
ros2 topic echo /classification/prediction --field values  # decoder output, per class
ros2 topic echo /integrated/raw --field values             # after the integrator
ros2 topic echo /control_feedback/probabilities            # what the feedback draws
```

**The events**

```bash
ros2 topic echo /neuroevent --field event_id
```

During a calibration trial you see the sequence of the [protocol](../../concepts/protocols.md#event-codes):

```text
1        Start
786      Fixation
773      cue of the class (here BOTH_HANDS)
781      CFeedback: the continuous feedback starts
897      Hit
```

each followed by its *Off* (the same id plus 32768: `32769`, `33554`, `33541`, `33549`, `33665`). These are the events
a recorder would write in the GDF file next to the signal (these launchers do not record).

!!! warning "Check shape and axes"
    Print the `shape` and `axes` of the PSD feature before you use it in your own node. The order of the axes
    (channels and frequency) depends on the node and its configuration. See [Messages](../../concepts/messages.md#neurofeature).

## 4. Where the parameters are

Every test folder of [`ros2neuro_devel_test`](../../reproducibility/packages/index.md) has its own `config/` with all the YAML it needs; for this pipeline it is `feedback/bars2/config/`:

| File | Configures |
|---|---|
| `acquisition_test.yaml`, `psd_pipeline.yaml` | acquisition, and the filters and welch of the processing chain (the decoder manifest is in `data/models/gaussian/`) |
| `integrator_exponential.yaml`, `integrator_buffer.yaml` | the integrator |
| `layout.yaml` | `classes`, `rest_mode`, `thresholds`: loaded by the manager, control **and** the feedback |
| `protocol_calibration.yaml`, `protocol_evaluation.yaml`, `protocol_control.yaml` | the protocol: `/manager` (trials, durations) and `/control` (the plugin, the length of the feedback) |
| `feedback_bars.yaml` | the drawing (the wheel launcher has its own `feedback_wheel.yaml`) |

Try changing something. For example, in `feedback/bars2/config/layout.yaml` change `thresholds: [0.7, 0.7]` to `[0.9, 0.9]` and in
`protocol_calibration.yaml` change `trials`. After editing, rebuild the package, because the launch files use the
installed copies:

```bash
colcon build --packages-select ros2neuro_devel_test
source install/setup.bash
```

## 5. Other launchers

| Launcher | What it shows |
|---|---|
| `feedback_wheel.launch.py` | the same pipeline with the wheel (exactly two classes) |
| `feedback_bars4.launch.py` | four bars with different thresholds (a fictitious 4-class Gaussian model) |

The tests of every stage (the same nodes one stage at a time, each checked against MATLAB) and the rules for the layout are in
[`ros2neuro_devel_test`](../../reproducibility/packages/index.md): `ros2 launch ros2neuro_devel_test decoder_qda.launch.py` runs a stage, `check_decoder_qda` (MATLAB) checks it.

## What you learned

- every stage is a node, and the stages are chained only by topics;
- the plugin of each stage is selected by a parameter in a YAML file;
- the manager runs the trials and control drives the feedback, on top of the signal chain, talking through the events;
- you can replace the amplifier with a file, and nothing else changes.

Next: [Compute the band power of a channel](../band-power/index.md).
