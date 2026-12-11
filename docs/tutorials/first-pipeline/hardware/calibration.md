# With hardware: calibration

**Goal.** Record a session where the subject imagines the movements the cues ask for. The wheel moves **by itself**: there is no decoder yet. The recording is what you train the decoder on.

```mermaid
flowchart LR
    ACQ[acquisition] --> REC[recorder]
    MAN["manager<br/>runs the trials"] <-->|/neuroevent| CTL["control<br/>autopilot"]
    CTL --> FB[feedback]
    MAN -.-> FB
    MAN -.-> REC
```

## 1. The protocol: `protocol_calibration.yaml`

```yaml
--8<-- "first-pipeline/tutorial_first_pipeline/config/protocol_calibration.yaml"
```

One trial, step by step:

```text
start (1 s) → fixation cross (2 s) → cue (1 s) → continuous feedback (4 - 5.5 s) → boom (1 s) → pause (2 s)
```

| Parameter | Node | Meaning |
|---|---|---|
| `trials` | manager | how many trials of each class, shuffled: `[10, 10]` is about 4 minutes |
| `duration.*` | manager | the length of each phase, in ms |
| `protocol: calibration` | control | the wheel goes to the cued class by itself |
| `duration.feedback_min`, `max` | control | how long it takes |

The [manager](../../../packages/manager/synchronous.md) decides **when** things happen, [control](../../../packages/control/feedback.md) decides **what the wheel does**. They talk through events on `/neuroevent`.

## 2. The launch file: `calibration.launch.py`

A launch file is a Python function that returns the list of what to start. Each `Node(...)` has the package, the program, its `name` (the YAML section) and its parameter files.

**The amplifier** starts switched off:

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py:acquisition"
```

**The recorder** writes signal and events in one GDF:

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py:recorder"
```

**The feedback window**:

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py:feedback"
```

**The session**: control and the manager. `on_exit=Shutdown()` closes everything when the trials are over.

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py:session"
```

**The order of the start**, the part not to change: first the recorder and the feedback, 8 s later the amplifier, 5 s later the signal (the service call `/acquisition/start`) together with the trials. In this way no node misses the first data.

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py:order"
```
??? example "The whole file: launch/calibration.launch.py"
    ```python
    --8<-- "first-pipeline/tutorial_first_pipeline/launch/calibration.launch.py"
    ```

## 3. Run it

Tell the subject: *when the cue appears, imagine that movement for as long as the wheel moves, without moving.*

```bash
ros2 launch tutorial_first_pipeline calibration.launch.py subject:=sub01 amplifier:=gusbamp
```

| Argument | Default | Meaning |
|---|---|---|
| `amplifier` | `gusbamp` | `gusbamp`, `eego`, `lsl`, `gdf` |
| `subject` | `sub01` | goes in the file name |
| `output` | `~/ros2neuro_recordings` | folder of the recordings |

The session ends by itself. You find `sub01_task-calibration_<date>.gdf` in the output folder. Record two or three runs.

## 4. Train the decoder

The training is not a node of ROS2neuro: you do it offline, on the GDF files, and the result is a **model folder** with a `manifest.yaml` that the [decoder node](../../../packages/decoder/index.md) loads.

| Your model | How it gets into ROS2neuro |
|---|---|
| the Matlab SMR Gaussian classifier | the [converter](../../../packages/decoder/converters.md) |
| a scikit-learn model you trained | saved with skops, with its manifest: [sklearn decoder](../../../packages/decoder/sklearn.md) |
| made with `mi_training` | it writes the folder for you, but its [code is not released yet](../../../training/mi/index.md) |

The model must be trained with the **same chain** that runs online ([`pipeline.yaml`](evaluation.md#1-the-signal-chain-pipelineyaml)): same channels, filters, window and frequencies.

Next: [Evaluation](evaluation.md).
