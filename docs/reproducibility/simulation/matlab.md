# Simulation in MATLAB

One script, [`simulate_evaluation.m`](https://github.com/ros2neuro/ros2neuro_devel_test/tree/main/simulation/matlab), redoes a recorded evaluation with a **QDA** decoder on the Welch PSD. Read [Simulate a recorded run](index.md) first for the pipeline and the figures.

## What you need

* MATLAB with the **Signal Processing Toolbox** (tested on R2022a);
* [BIOSIG](https://biosig.sourceforge.net), to read the GDF;
* the repository:

```bash
git clone https://github.com/ros2neuro/ros2neuro_devel_test.git
```

The folder of the simulation holds everything the script reads:

```text
ros2neuro_devel_test/
├── matlab/                        the r2n_* functions
└── simulation/matlab/
    ├── simulate_evaluation.m
    ├── qda_evaluation.gdf         the recording (exactly one GDF)
    ├── model/                     manifest.yaml + the .r2nd of the QDA
    └── config/                    the yaml files of the online run
```

## Run it

In MATLAB:

```matlab
setenv('BIOSIG_PATH', '/path/to/biosig')      % the folder that contains t200_FileAccess
cd ros2neuro_devel_test/simulation/matlab
simulate_evaluation
```

It prints one line per trial (offline outcome, online outcome, time difference) and saves `simulation_whole.png` and `simulation_trials.png` in `runs/`.

## What the script does

| Step | Function | Parameters from |
|---|---|---|
| read signal and events | BIOSIG `sload`; the EEG channels are taken by label | `acquisition.yaml` |
| Laplacian | [`r2n_laplacian`](../matlab.md#r2n_laplacian) | `psd_pipeline.yaml`, `/filters_lap` |
| band-pass (high-pass, low-pass) | [`r2n_butterworth`](../matlab.md#r2n_butterworth) | `psd_pipeline.yaml`, `/filters_band` |
| PSD, once per frame | [`r2n_welch`](../matlab.md#r2n_welch) | `psd_pipeline.yaml`, `/welch` |
| decoder | [`r2n_qda_read`](../matlab.md#r2n_qda_read), [`r2n_qda_predict`](../matlab.md#r2n_qda_predict) | `model/` |
| integrator, reset at every CFeedback | [`r2n_integrator_exponential`](../matlab.md#r2n_integrator_exponential) | `integrator_exponential.yaml` |
| outcome of the trial | [`r2n_threshold_winner`](../matlab.md#r2n_threshold_winner) | `layout.yaml` (classes, thresholds), `protocol.yaml` (time limit) |

??? example "simulate_evaluation.m"
    ```matlab
    --8<-- "files/simulation/simulate_evaluation.m"
    ```

## Results

![MATLAB: the whole run, divided into fixation, cue, continuous feedback and outcome](../files/img/simulation_matlab_whole.png)

![MATLAB: every trial with fixation, cue, continuous feedback and outcome](../files/img/simulation_matlab_trials.png)

The example is a replay of `data/test.gdf` through the pipeline of [`pipeline/qda/`](../pipeline.md). The outcome is the same in **8 trials of 8**:

| Trial | Cue | MATLAB | Online | Online − offline |
|---|---|---|---|---|
| 1 | 773 | Timeout | Timeout | 3.9 ms |
| 2 | 773 | Miss | Miss | 9.8 ms |
| 3 | 771 | Timeout | Timeout | 2.0 ms |
| 4 | 773 | Hit | Hit | 9.8 ms |
| 5 | 771 | Miss | Miss | 9.8 ms |
| 6 | 771 | Hit | Hit | 9.8 ms |
| 7 | 771 | Miss | Miss | 9.8 ms |
| 8 | 773 | Timeout | Timeout | 3.9 ms |

The last column goes from the frame that crosses the threshold to the outcome event: the time the pipeline needs to carry that frame to control (for a Timeout it is counted from CFeedback + the time limit). The model is a test model, so Hit and Miss say nothing about how good it is.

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
| `model/` | the folder of your decoder | the `.r2nd` |
| `config/acquisition.yaml` | acquisition | frame rate, EEG labels (written as a list `[...]`) |
| `config/psd_pipeline.yaml` | filters and Welch | sections `/filters_lap`, `/filters_band` (filters `hp`, `lp`), `/welch` |
| `config/layout.yaml` | layout | `classes`, `thresholds` |
| `config/protocol.yaml` | protocol of the evaluation | `duration.timeout`, `duration.boom` |
| `config/integrator_exponential.yaml` | integrator | `alpha`, `rejection`, `reset_event` |

### 3. Run the copy

```matlab
cd ros2neuro_devel_test/simulation/my_run
simulate_evaluation
```

### What it covers

The script simulates **this** chain: Laplacian → high-pass and low-pass → Welch → QDA → exponential integrator, with `rejection` off (negative) and `reset_event: 781`. For another decoder or filter, change the corresponding line with the function of [MATLAB](../matlab.md#the-functions).
