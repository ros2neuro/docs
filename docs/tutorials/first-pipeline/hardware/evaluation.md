# With hardware: evaluation

**Goal.** The same trials of the calibration, but now **the decoder moves the wheel**. A trial is a **Hit** if the cued class reaches its threshold, a **Miss** if the other one does, a **Timeout** if none does.

```mermaid
flowchart LR
    ACQ[acquisition] --> F[filters] --> W[welch] --> D[decoder] --> I[integrator] --> CTL[control] --> FB[feedback]
    MAN[manager] <-->|/neuroevent| CTL
    ACQ --> REC[recorder]
```

Compared with the calibration there are **four new nodes**, one new YAML file and one changed word in the protocol.

## 1. The signal chain: `pipeline.yaml`

```yaml
--8<-- "first-pipeline/tutorial_first_pipeline/config/pipeline.yaml"
```

| Section | What it does | Change it when |
|---|---|---|
| `/filters` | spatial filter: each channel minus its neighbours ([filters](../../../packages/filters/index.md)) | your montage or filters differ |
| `/welch` | power spectrum of the last second, 16 times a second ([spectral](../../../packages/processing/spectral.md)) | your model uses other frequencies or windows |
| `/integrator` | smooths the probabilities ([integrator](../../../packages/integrator/exponential.md)) | the wheel is too nervous (raise `alpha`) or too slow (lower it) |

For a deep-learning model the spectrum is replaced by a window of the signal: see [tutorial 11](../../dl-pipeline/index.md).

## 2. The protocol: `protocol_evaluation.yaml`

```yaml
--8<-- "first-pipeline/tutorial_first_pipeline/config/protocol_evaluation.yaml"
```

The manager part is the same. In `/control`: `protocol: evaluation`, `input_topic` (the output of the integrator) and `duration.timeout` replaces the two times of the autopilot.

## 3. The launch file: `evaluation.launch.py`

It is the calibration launcher plus the chain. Each `remappings` gives a node the output of the one before as its input:

```python
--8<-- "first-pipeline/tutorial_first_pipeline/launch/evaluation.launch.py:chain"
```

`value('model')` is a new argument of the launch file: the manifest of **your** model. It has no default on purpose, so you cannot run a subject with the wrong model by mistake.

??? example "The whole file: launch/evaluation.launch.py"
    ```python
    --8<-- "first-pipeline/tutorial_first_pipeline/launch/evaluation.launch.py"
    ```

## 4. Run it

```bash
ros2 launch tutorial_first_pipeline evaluation.launch.py subject:=sub01 amplifier:=gusbamp \
    model:=~/models/sub01/manifest.yaml
```

The log shows every trial and, at the end, `Summary: hit=... miss=... timeout=... accuracy=...`.

* The classes of the model must be those of `layout.yaml`. If the model uses other codes, add `input_fields` to `/control` ([codes](../../../concepts/protocols.md#from-integrator-values-to-the-flow)).
* Too many Timeouts: lower the thresholds, also while it runs: `ros2 param set /control thresholds "[0.65, 0.65]"`.
* The decoder stops with a message about channels or frequencies: `pipeline.yaml` or the labels differ from the training.

Next: [Control](control.md).
