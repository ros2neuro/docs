# With hardware: control

**Goal.** The subject controls the wheel freely: no cues, no trials. When a class reaches its threshold that is a **command**; the integrator goes back to the middle and the control continues.

## What changes from the evaluation

| | Evaluation | Control |
|---|---|---|
| protocol file | `protocol_evaluation.yaml` | `protocol_control.yaml` |
| manager | runs the trials | **not started** |
| reset of the integrator | at the start of every trial | when a threshold is reached (service `/reset`, called by control) |
| end | after the last trial | when you press Ctrl-C |

The signal chain, the model, the amplifier and the feedback are the same.

```yaml title="config/protocol_control.yaml"
--8<-- "first-pipeline/tutorial_first_pipeline/config/protocol_control.yaml"
```

In the launch file only the session changes:

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/control.launch.py:session"
```
??? example "The whole file: launch/control.launch.py"
    ```python
    --8<-- "first-pipeline/tutorial_first_pipeline/launch/control.launch.py"
    ```

## Run it

```bash
ros2 launch tutorial_first_pipeline control.launch.py subject:=sub01 amplifier:=gusbamp \
    model:=~/models/sub01/manifest.yaml
```

Change the thresholds while it runs, and the markers of the wheel follow:

```bash
ros2 param set /control thresholds "[0.8, 0.8]"
```

The session is recorded too (`task-control` in the file name).

## Use the commands

To drive something (a game, a robot), read what control publishes on `/control_feedback/probabilities`: see [Control a robot in sync with the feedback](../../robot-control/index.md).
