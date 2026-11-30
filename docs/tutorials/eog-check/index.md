# Detect eye blinks (EOG)

Eye blinks and eye movements produce large electrical deflections, the electro-oculogram (EOG), that the
frontal EEG electrodes (**Fp1** and **Fp2**, just above the eyes) pick up much more strongly than anything the
brain does. In a BCI they matter twice: they contaminate the signal, and a trial in which the subject blinked
is often better discarded.

**Goal.** Build the blink detector the way the [ROS-Neuro tutorials](https://sites.google.com/view/ros-neurotutorial/ros-neuro-tutorial) do it: **a filter chain of its own**
(a band-pass of 1 to 10 Hz), then **a blink node** that looks at the filtered frontal channels and publishes on `/neuroevent` the **start** of every blink and its **end**.
A blink lasts **1.5 s** by default, a value you can change, and **the node manages it**: while a blink is open, other blinks are part of it and no other message is sent.
You also get a small simulator, so you can run everything **without hardware** and without frontal electrodes.

**You will learn**

- why a blink is easy to recognise on Fp1/Fp2 and why a band-pass of 1-10 Hz in front of the detector is enough to detect it with a threshold;
- how a node publishes an event with a **fixed duration**, and why it ignores the blinks that happen while the previous one is open;
- how to time-stamp an event with the exact sample that caused it;
- how this ties in with the stack: the blink is a `NeuroEvent` on `/neuroevent` (id `1024`, and `1024 + 32768` for its end), so the
  [recorder](../../packages/recorder/index.md) saves it next to the signal with no change. At the end, two notes on what the stack **does not do yet** with such an event: [show it](#11-two-notes-what-the-stack-does-not-do-yet)
  (feedback) and [wait for it before closing a session](#wait-for-the-open-blinks-before-closing-the-session) (manager).

**You need** the [power threshold tutorial](../power-threshold-event/index.md), because this one builds on the same ideas, and the [filter chain tutorial](../filter-chain/index.md). About 30 minutes.

The complete package is in the repository, under `docs/tutorials/eog-check/tutorial_eog_check/`. The page includes its files, so the code below is the code that builds.

## 1. What a blink looks like

A blink is a deflection of 100 to 300 µV that lasts about 200 to 400 ms. It has three properties that make it
detectable:

- it is **large** compared with the EEG (tens of µV);
- it is strongest on **Fp1 and Fp2**, with the **same polarity** on both (the eyelid moves both eyes together);
- it is much smaller on the central channels, where the motor rhythms are recorded.

So the mean of Fp1 and Fp2 is a good blink signal: it keeps the common-mode blink and averages out the
independent noise of the two electrodes.

!!! note "Eye movements"
    A horizontal eye movement has *opposite* polarity on the two sides, so it shows up in the difference of two
    lateral channels (F7 and F8, or the dedicated EOG channels) rather than in Fp1 and Fp2. This tutorial detects
    blinks. See the exercises for the next step.

## 2. The plan

```mermaid
flowchart LR
    SIM["simulator<br/>(or the acquisition)"] -->|"/eog/raw"| CH["eog_chain<br/>1-10 Hz band-pass"]
    CH -->|"/eog/filtered"| N["eog_blink node"]
    N -->|"Blink 1024<br/>Blink Off 33792"| EV["/neuroevent"]
    EV --> YOU["a node of yours<br/>(optional)"]
    EV --> REC[recorder]
```

Three nodes, chained only by topics:

1. the **filter chain** (the `filter_chain_node` of the stack, nothing to write) keeps what a blink is made of, between 1 and 10 Hz, and removes the offset, the slow drift and the fast noise;
2. the **blink node** takes the mean of the frontal channels, and for every sample asks the detector: it starts a blink when the signal reaches a threshold, ends it **1.5 s later**,
   and announces nothing in between;
3. it publishes the event, stamped with the time of that sample.

The algorithm is in a header with no ROS code, so it can be tested on its own, as in the previous tutorial.

## 3. Package layout

```text
tutorial_eog_check/
├── CMakeLists.txt
├── package.xml
├── include/tutorial_eog_check/BlinkDetector.h   # the algorithm, no ROS
├── src/eog_blink_node.cpp                       # the detector node
├── src/fake_eog_node.cpp                        # a blink simulator for the demo
├── test/test_blink_detector.cpp
├── config/eog_blink.yaml                        # the simulator, the filter chain and the detector
└── launch/eog_demo.launch.xml
```

## 4. The detector, step by step

We write `BlinkDetector`: a class that receives **one number per sample** (the mean of Fp1 and Fp2, already filtered) and says when a blink starts and ends. It has no ROS in it and
does **no filtering**: that is the job of the chain in front of it.

**The state.** The constructor turns the duration of a blink into a number of samples:

```cpp title="include/tutorial_eog_check/BlinkDetector.h"
--8<-- "eog-check/tutorial_eog_check/include/tutorial_eog_check/BlinkDetector.h:constructor"
```

**One sample in, one decision out.** There are only two rules:

- **A blink starts at the threshold.** When no blink is open and the absolute value of the signal reaches `threshold`, the detector answers `Start`. It uses the absolute value, because depending
  on the reference a blink can be positive or negative.
- **A blink lasts a fixed time.** Once open, the detector only counts samples, and it answers `End` exactly `duration` after the `Start`: **whatever the signal does in between**. A second blink, or the
  ripples of the waveform, that cross the threshold while the blink is open are part of the old blink: no new `Start`, no new event. After the `End` the detector looks for the next blink again.

```cpp
--8<-- "eog-check/tutorial_eog_check/include/tutorial_eog_check/BlinkDetector.h:process"
```

Why a fixed duration and not "until the signal comes back down"? Because the waveform of a blink crosses zero and has ripples: any rule that follows the signal needs a release time and a hysteresis to avoid
several events for one blink, and it still announces the blinks of a series one by one. With a fixed duration one blink is one event of a known length, and the rest of the stack (a feedback, a trial
that must be discarded) can reason on that length.

??? example "The complete header"
    ```cpp
    --8<-- "eog-check/tutorial_eog_check/include/tutorial_eog_check/BlinkDetector.h"
    ```

## 5. The filter chain in front of it

The chain is the node of the [filter chain tutorial](../filter-chain/index.md), started with other parameters: a Butterworth high-pass at 1 Hz and a low-pass at 10 Hz. A blink is made of low
frequencies, so it goes through; the offset, the drift and the fast noise do not, and **the detector needs no baseline**. The section of the file is the **name of the node**, `eog_chain`.

```yaml title="config/eog_blink.yaml"
--8<-- "eog-check/tutorial_eog_check/config/eog_blink.yaml:chain"
```

## 6. The node, step by step

The node is the thin ROS layer: it turns frames into the stream of numbers the detector wants, and the detector's answers into events.

**Parameters and topics.** Everything has a default, so the node works without a YAML file. The threshold is in the unit of the signal (µV), and the duration of a blink is in seconds (`blink_duration_s`, 1.5):

```cpp title="src/eog_blink_node.cpp"
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:parameters"
```

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:topics"
```

**Find the block and the frontal channels.** `channels: ["Fp1", "Fp2"]` is resolved once from `sensor.labels`: the chain keeps the labels of the frames it filters. If a label is missing the node says so and does nothing, instead of silently
reading the wrong channel. The detector is created at the first frame, because only then do we know the sampling rate, so the node works at any rate:

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:find"
```

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:resolve"
```

**One value per sample.** The value of channel `c` at sample `s` is `sensor.data[s * channels + c]` (sample-major). The node averages the frontal channels for every sample:

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:average"
```

**Ask the detector, and stamp the event with the sample that caused it.** Unlike the previous tutorial, the event is stamped with `frame.header.stamp + s / samplerate`, the time of the
sample that triggered it. A blink then lines up with the signal in the recorded file, and its `Start` and its `End` are exactly `blink_duration_s` apart.

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:detect"
```

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:publish"
```

**Event ids.** `1024` is the id this tutorial chooses for *Blink*: it is not an id of the stack, and its end follows the *Off* convention, `1024 + 32768`
([event codes](../../concepts/protocols.md#event-codes)). No node of the stack reacts to it: the recorder saves it, and a node of yours can listen to it (for example to discard a trial
with a blink).

```cpp
--8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp:count"
```

??? example "The complete node"
    ```cpp
    --8<-- "eog-check/tutorial_eog_check/src/eog_blink_node.cpp"
    ```

## 7. The simulator

We need something to detect. Real recordings are not always at hand, and the test GDF of the workspace has no frontal electrodes. The package
includes a small simulator:

```cpp title="src/fake_eog_node.cpp"
--8<-- "eog-check/tutorial_eog_check/src/fake_eog_node.cpp"
```

It publishes five EEG channels (Fp1, Fp2, C3, Cz, C4) with a 10 Hz rhythm and noise, and a Gaussian blink every
four seconds, large and in phase on Fp1/Fp2 and ten times smaller elsewhere. With `second_blink_gap_s` it adds a **second blink** after each one (0.6 s later in the demo):
the detector must announce only the first. It is a useful pattern in its own right: **a tiny publisher with known content lets you test a node without any hardware**.

## 8. The test

Before running anything, check the detector on signals whose answer we know.

```cpp title="test/test_blink_detector.cpp"
--8<-- "eog-check/tutorial_eog_check/test/test_blink_detector.cpp"
```

The tests cover one blink giving exactly one start and one end, **a blink that lasts exactly the duration** (and a different duration if you change it), **a second blink inside the duration that gives no
new event**, a blink after the end that is a new one, a deflection that is too small, a negative blink, and a stream that stops while a blink is open (no `End` is made up).

## 9. Build and test

```bash
colcon build --packages-select tutorial_eog_check
colcon test  --packages-select tutorial_eog_check
colcon test-result --verbose
source install/setup.bash
```

If the package lives outside `src/`, add its path: `colcon build --paths path/to/tutorial_eog_check`. The launch file starts the chain of the stack, so `ros2neuro_filters` and `ros2neuro_filters_butterworth` must be installed.

## 10. Run it

```yaml title="config/eog_blink.yaml"
--8<-- "eog-check/tutorial_eog_check/config/eog_blink.yaml:node"
```

```xml title="launch/eog_demo.launch.xml"
--8<-- "eog-check/tutorial_eog_check/launch/eog_demo.launch.xml"
```

Start the demo:

```bash
ros2 launch tutorial_eog_check eog_demo.launch.xml
```

The detector reports one blink every four seconds, although the simulator makes two:

```text
[eog_blink]: Looking for blinks on '/eog/filtered': threshold 80.0, a blink lasts 1.50 s
[eog_blink]: Using 2 frontal channel(s)
[eog_blink]: blink 1
[eog_blink]: blink 2
[eog_blink]: blink 3
```

In a second terminal look at the events:

```bash
ros2 topic echo /neuroevent --field event_id
```

```text
1024        blink starts
33792       blink ends (1024 + 32768), 1.5 s later
1024
33792
```

Add `--field header.stamp` to see the stamps: the two events of a blink are exactly **1.5 s** apart, and the second blink of the simulator (0.6 s after the first) does not appear.
The threshold and the duration are parameters of the node, given when it starts:

```bash
ros2 run tutorial_eog_check eog_blink_node --ros-args -p threshold:=60.0 -p blink_duration_s:=1.0
```

## 11. Two notes: what the stack does not do yet

The blink node announces the blink, and nothing else in the stack knows what to do with it. Two parts would need a change to take it into account. They are **not done here**: they are notes on how
it could be done.

### Show the blink in the feedback

The feedback is passive and knows only the ids of the protocol (Start, Fixation, the cue, CFeedback, Hit / Miss / Timeout): an event with another id, such as `1024`, is ignored by the
`FeedbackController`, so neither the [wheel](../../packages/feedback/wheel.md) nor the [bars](../../packages/feedback/bar.md) show a blink. To show it, I would change the feedback in four small steps:

1. **A shared id.** A parameter `event.blink` (default `1024`) among the `event.*` ones, written once for every node in the `/**` section of `layout.yaml`, with the same checks as the others (it must not
   collide with another id nor with a class code).
2. **The controller maps it.** In `FeedbackController::on_event`, the id `event.blink` calls `plugin_.show_blink()` and `event.blink + event.off` calls `plugin_.hide_blink()`: as for the outcome,
   the plugins know nothing about ids.
3. **Two methods with an empty default** in the base class `Feedback`, `virtual void show_blink(void) {}` and `virtual void hide_blink(void) {}`, so a plugin that does not care keeps working. Adding a
   virtual method changes the layout of the class: every feedback plugin (wheel, bar, yours) must be **rebuilt** against the new base.
4. **Each drawing decides how.** The wheel could show a shape (a red disc or a frame around the ring) while the blink is open; the bars a strip at the top of the window. It is a shape created hidden in `setup()`
   that `show_blink()` shows and `hide_blink()` hides.

The duration of the blink stays where it is: in the blink node. The feedback only draws what the bus says, for as long as the bus says it.

### Wait for the open blinks before closing the session

An event with a duration has two messages, and a session can end between them. The **manager** is the node that ends a session: the `Synchronous` protocol waits `duration.end` after the last trial, writes
`Protocol ended` and shuts the launch down (`shutdown_on_end`, with `on_exit=Shutdown()` in the launch files). It does not know that blinks exist: if the last blink started less than 1.5 s before, its `End` is never
sent, because the blink node is shut down with everything else, and the recording keeps a `Blink` that never closes.

The change is small, and the manager already hears every event of the bus (`ManagerNode` passes each id to `on_event`):

- count the open blinks in `Synchronous::on_event` (`1024` adds one, `1024 + 32768` takes one away), with the ids as parameters as above;
- before `request_shutdown()`, wait until the count is zero, at most `blink_duration + a margin` (a parameter, so a blink node that has died does not block the session forever).

If you do not want to touch `ros2neuro_manager_synchronous`, **write a protocol plugin of your own** that does the same (see [Writing a new protocol](../../packages/manager/index.md)): it can reuse the
trials of `Synchronous` and only change the end. Whichever way, the rule is the same: **a node that closes a session must be sure that every event that has an `Off` has received it.**

## 12. Use it on real data

- **Real electrodes.** Feed the chain with your acquisition: `-r /neurodata:=/acquisition/neurodata` for the `filter_chain_node` of the demo, and check that `channels` use the labels of your cap
  (`ros2 topic echo --once /acquisition/neurodata_info`). Change the `samplerate` of the two filters to the one of your amplifier.
- **Choose the threshold.** Ask the subject to blink a few times and look at the size of the **filtered** deflection in the
  [visualizer](../../packages/visualizer.md). Set the threshold to about half of it, well above the amplitude of the EEG.
- **Choose the duration.** 1.5 s is a safe value: longer than a blink and than the ripples that follow it. A shorter one is a finer resolution; a longer one makes a series of blinks one event.
- **Why 1-10 Hz.** The blink is made of slow components, so the chain keeps them and removes the offset and the drift (high-pass) and the fast noise (low-pass). Do not raise the high-pass above about 1 Hz: it would distort the waveform.
- **Record and reject.** Run the [recorder](../../packages/recorder/index.md) on `/neuroevent` and the blinks are in the
  GDF file. In an offline analysis they tell you which trials to discard.
- **Check the electrodes.** If no blink is ever detected, the frontal electrodes may have a bad contact. Asking
  the subject to blink is a quick way to check that Fp1 and Fp2 are recording.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `Channel 'Fp1' is not in sensor 'EEG'` | the labels of the stream differ (`Fp1` vs `FP1`), or the cap has no frontal channels |
| no blink is detected | the threshold is above the **filtered** blink amplitude (the band-pass reduces it a little): look at `/eog/filtered` or lower the threshold |
| false blinks | the threshold is too low, or the signal has artifacts below 10 Hz: raise it |
| one blink is announced as two | `blink_duration_s` is shorter than the waveform and its ripples: raise it |
| a real blink is missed | it happened inside the 1.5 s of the previous one: that is the rule; lower `blink_duration_s` if you need a finer resolution |
| a `Blink` without its end in the recording | the session ended while it was open: see [the note on the manager](#wait-for-the-open-blinks-before-closing-the-session) |
| no events at all | the chain is not running or reads another topic: `ros2 topic echo --once /eog/filtered` |

## Exercises

1. Detect **horizontal eye movements**: use two lateral channels and look at their difference, which changes sign
   with the direction of the gaze.
2. Count the blinks per minute and log the rate every 10 seconds. A high rate is a sign of fatigue.
3. Add a service `reset` that clears the blink count, as the integrator does.
4. Combine this node with the [power threshold](../power-threshold-event/index.md) node: publish an event only
   when a blink *and* a rise of the frontal power occur together.
5. Make the duration depend on the blink: end the event when the signal has stayed under the threshold for a time, with a maximum of 1.5 s. What do you lose?

## What you learned

- a blink is a large deflection with the same polarity on Fp1 and Fp2, so their mean is a good blink signal, and a 1-10 Hz band-pass in front of the node is all the preparation it needs;
- an event with a **fixed duration** is made of a `Start` and an `End` that the node sends itself, and the blinks that fall inside it are part of it: no new message;
- an event can be stamped with the exact sample that caused it, so it lines up with the recording;
- an event that has an `Off` must be closed before the session ends, and the feedback has to be told about it to show it: two changes of the stack, noted here;
- a tiny publisher with known content lets you test a node without any hardware.

Next: [A complete pipeline with a deep-learning model](../dl-pipeline/index.md).
