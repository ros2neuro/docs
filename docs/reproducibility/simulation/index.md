# Simulate a recorded run

A **simulation** redoes a recorded evaluation **offline**, from the file to the outcome of every trial, without ROS 2 running. The input is the GDF that the [recorder](../../packages/recorder/index.md) saved: the **signal and the events**, nothing else. A script redoes the whole chain with the `r2n_*` functions and, for every trial, looks for the moment a class reaches its threshold. If the replica is right, it is the same outcome, at the same instant, that ROS 2 wrote online.

## Choose your language

| | [Simulation in MATLAB](matlab.md) | [Simulation in Python](python.md) |
|---|---|---|
| Example decoder | QDA on the Welch PSD | deep-learning model (EEGTCNet, braindecode) |
| Script | `simulation/matlab/simulate_evaluation.m` | `simulation/python/simulate_evaluation.py` |
| Runs in | MATLAB | the ROS2neuro container |

The two pages have the same structure: what you need, how to run it, what the script does, the results, and how to use it on your own recording.

## The pipeline

```text
GDF (signal + events) → filters → feature → decoder → integrator → thresholds → Hit / Miss / Timeout
                                                          ↑
                                        reset at every CFeedback (event 781)
```

Online, each box is a node. Offline, each box is a function, applied to the file in the same order:

* the filters are **causal**, start at the first sample of the file and keep their state;
* there is **one prediction per frame** of 32 samples;
* the integrator is **reset to 1/K** (K classes) at every CFeedback, and only there;
* a trial ends on the **first threshold touched** during the continuous feedback; if none is touched within the time limit it is a Timeout;
* the chain is followed over the **whole** time limit, not stopped at the outcome written online.

## The events in the file

| Event | Code |
|---|---|
| trial start | 1 |
| fixation | 786 |
| cue | the code of the class (769, 771, ...) |
| continuous feedback (CFeedback) | 781 |
| outcome: Hit, Miss, Timeout | 897, 898, 899 |
| end of one of the above | the same code + 32768 (BIOSIG gives it as the duration, `EVENT.DUR`) |

## How to read the figures

Each script saves two figures in `runs/`: the **whole run**, and **every trial** from its start to the end of its outcome.

* the coloured bands are the phases: fixation, cue, continuous feedback, outcome (green Hit, red Miss, grey Timeout);
* the **black line** is CFeedback: every class goes back to 1/K;
* the **dashed line** is the threshold, drawn only where it counts;
* the **yellow dot** is the crossing found offline, the **red line** the outcome written online: a Hit or a Miss ends where the curve reaches the threshold;
* a **Timeout** reaches the red line with no curve over the threshold.

!!! note "One frame of uncertainty"
    The GDF holds no online probabilities, so what is compared is the outcome and its instant. The integrator is reset when the CFeedback event reaches it: a prediction still on its way can fall on either side. A trial that crosses the threshold by less than that difference can end one frame (62.5 ms) earlier or later offline.
