# Simulation in Python

One script, [`simulate_evaluation.py`](https://github.com/ros2neuro/ros2neuro_devel_test/tree/main/simulation/python), redoes a recorded evaluation with a **deep-learning** decoder (EEGTCNet, braindecode). Read [Simulate a recorded run](index.md) first for the pipeline and the figures.

## What you need

* the [ROS2neuro container](../../installation/container.md): it has `numpy`, `scipy`, `torch`, `braindecode` and `pyyaml`; `mne`, which reads the GDF, and `matplotlib`, for the figures, are installed with `braindecode`;
* the repository:

```bash
git clone https://github.com/ros2neuro/ros2neuro_devel_test.git
```

The folder of the simulation holds everything the script reads:

```text
ros2neuro_devel_test/
├── python/                        the r2n_*.py functions
└── simulation/python/
    ├── simulate_evaluation.py
    ├── eegnet_evaluation.gdf      the recording (exactly one GDF)
    ├── model/                     manifest.yaml + the weights
    └── config/                    the yaml files of the online run
```

## Run it

```bash
python3 ros2neuro_devel_test/simulation/python/simulate_evaluation.py
```

It prints one line per trial (offline outcome, online outcome, time difference) and saves `simulation_whole.png` and `simulation_trials.png` in `runs/`. With a display it also opens the two figures.

## What the script does

| Step | Function | Parameters from |
|---|---|---|
| read signal and events | `mne.io.read_raw_gdf`; the EEG channels are taken by label, in the units of the file (µV) | `acquisition.yaml` |
| band-pass (high-pass, low-pass) | [`r2n_butterworth`](../python.md#r2n_butterworth) | `pipeline.yaml`, `/filters` |
| window: the last 512 samples, once per frame | slicing | `pipeline.yaml`, `/buffer` |
| network | [`r2n_braindecode_load`](../python.md#r2n_braindecode_load), [`r2n_braindecode_predict`](../python.md#r2n_braindecode_predict) | `model/` |
| integrator, reset at every CFeedback | [`r2n_integrator_exponential`](../python.md#r2n_integrator_exponential) | `integrator_exponential.yaml` |
| outcome of the trial | [`r2n_threshold_winner`](../python.md#r2n_threshold_winner) | `layout.yaml` (classes, thresholds), `protocol.yaml` (time limit) |

??? example "simulate_evaluation.py"
    ```python
    --8<-- "files/simulation/simulate_evaluation.py"
    ```

## Results

![Python: the whole run, divided into fixation, cue, continuous feedback and outcome](../files/img/simulation_python_whole.png)

![Python: every trial with fixation, cue, continuous feedback and outcome](../files/img/simulation_python_trials.png)

The outcome is the same in **20 trials of 20**:

| Trial | Cue | Python | Online | Online − offline |
|---|---|---|---|---|
| 1 | 769 | Hit | Hit | 11.7 ms |
| 2 | 770 | Hit | Hit | 9.8 ms |
| 3 | 769 | Hit | Hit | 13.7 ms |
| 4 | 769 | Hit | Hit | 17.6 ms |
| 5 | 770 | Hit | Hit | 11.7 ms |
| 6 | 770 | Hit | Hit | 9.8 ms |
| 7 | 770 | Hit | Hit | −58.6 ms |
| 8 | 770 | Hit | Hit | 13.7 ms |
| 9 | 770 | Hit | Hit | 11.7 ms |
| 10 | 770 | Hit | Hit | 11.7 ms |
| 11 | 769 | Hit | Hit | 5.9 ms |
| 12 | 770 | Hit | Hit | 11.7 ms |
| 13 | 769 | Hit | Hit | 19.5 ms |
| 14 | 769 | Miss | Miss | 19.5 ms |
| 15 | 769 | Hit | Hit | 15.6 ms |
| 16 | 770 | Timeout | Timeout | 11.7 ms |
| 17 | 769 | Hit | Hit | 13.7 ms |
| 18 | 769 | Timeout | Timeout | 5.9 ms |
| 19 | 770 | Hit | Hit | 13.7 ms |
| 20 | 769 | Hit | Hit | 17.6 ms |

The last column goes from the frame that crosses the threshold to the outcome event (for a Timeout it is counted from CFeedback + the time limit). **Trial 7** is negative: online it ended about one frame before the offline crossing, the [frame of uncertainty](index.md#how-to-read-the-figures) of the reset.

## Use it on your own recording

### 1. Record an evaluation

Run your pipeline with the manager in evaluation and the recorder writing a GDF, with the signal **and** the events:

```bash
ros2 launch ros2neuro_recorder_xdf xdf_recorder.launch.py \
  topic_data:=/acquisition/neurodata topic_info:=/acquisition/neurodata_info \
  output:=<folder> subject:=<id> task:=evaluation xdf_file_type:=gdf
```

The **order of the start** matters: online the filters start from the first sample they receive, offline from the first sample of the file, so the recorder and every node of the pipeline must receive the same first frame. Do as the launch files of the tests do:

1. start the acquisition **switched off** (parameter `acquisition.autostart: false`), with the recorder and all the other nodes;
2. when every node is up, switch it on:

```bash
ros2 service call /acquisition/start std_srvs/srv/Empty '{}'
```

### 2. Prepare a folder

Make `simulation/my_run/` (it must stay inside `simulation/`, the script finds the functions from there) with a copy of the script and:

| File | Copy it from your online run | The script reads |
|---|---|---|
| `<name>.gdf` | the recording | signal and events; **one GDF only** |
| `model/` | the folder of your decoder | the braindecode model |
| `config/acquisition.yaml` | acquisition | frame rate, EEG labels |
| `config/pipeline.yaml` | filters and buffer | sections `/filters` (Butterworth only) and `/buffer` |
| `config/layout.yaml` | layout | `classes`, `thresholds` |
| `config/protocol.yaml` | protocol of the evaluation | `duration.timeout` (`/control`), `duration.boom` (`/manager`) |
| `config/integrator_exponential.yaml` | integrator | `alpha`, `rejection`, `reset_event` |

### 3. Run the copy

```bash
python3 ros2neuro_devel_test/simulation/my_run/simulate_evaluation.py
```

### What it covers

The script simulates **this** chain: Butterworth filters → window → braindecode network → exponential integrator, with `rejection` off (negative) and `reset_event: 781`. The model must publish the classes of `layout.yaml`. For a scikit-learn or `.r2nd` decoder, change the corresponding lines with the functions of [Python](../python.md#the-functions).
