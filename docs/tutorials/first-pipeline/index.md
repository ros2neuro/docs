# Your first full pipeline

Here you build a complete BCI and run its three sessions. You write **no code**: only YAML files, which say what every node does, and launch files, which say which nodes start. The example is motor imagery with two classes, **both hands** (773) and **both feet** (771).

## The three sessions

| Session | What the subject does | Who moves the wheel | You get |
|---|---|---|---|
| **Calibration** | follows the cues | the system, by itself (autopilot) | a recording to **train** the decoder |
| **Evaluation** | follows the cues | the **decoder** | the accuracy: Hit, Miss, Timeout |
| **Control** | decides alone what to do | the decoder | free control, no trials |

```text
calibration → train a decoder on its recording → evaluation → control
```

## Choose your path

| Path | For | Start from |
|---|---|---|
| [With hardware](hardware/index.md) | an amplifier and a subject | [Prepare](hardware/index.md), then [Calibration](hardware/calibration.md), [Evaluation](hardware/evaluation.md), [Control](hardware/control.md) |
| [Without hardware](../hardware-free-pipeline/index.md) | trying it on your computer, with a recorded file | [tutorial 6](../hardware-free-pipeline/index.md) |

Both use the same package, [`tutorial_first_pipeline`](hardware/index.md#1-get-the-package): the only difference is the argument `amplifier:=gdf`.
