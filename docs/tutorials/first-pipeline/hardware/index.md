# With hardware: prepare

**Goal.** Have a package with the YAML files of your setup, and see the signal of your amplifier on screen.

**You need** ROS2neuro [installed](../../../installation/index.md), an amplifier (g.tec g.USBamp, ANT Neuro eego or any LSL stream), a cap with 16 EEG channels, and a display. Tutorials [1](../../acquisition-recording/index.md) and [5](../../full-pipeline/index.md) explain the nodes used here.

## 1. Get the package

```bash
cd ~/ros2neuro_ws/src
git clone https://github.com/ros2neuro/docs.git ~/ros2neuro_docs
cp -r ~/ros2neuro_docs/docs/tutorials/first-pipeline/tutorial_first_pipeline .
cd ~/ros2neuro_ws
colcon build --packages-select tutorial_first_pipeline
source install/setup.bash
```

It is an ordinary package with only two folders, installed by one line of `CMakeLists.txt` (`install(DIRECTORY config launch ...)`):

```text
tutorial_first_pipeline/
├── package.xml, CMakeLists.txt
├── config/
│   ├── acquisition_gusbamp.yaml   acquisition_eego.yaml   acquisition_lsl.yaml   acquisition_gdf.yaml
│   ├── layout.yaml                the classes and the thresholds
│   ├── feedback.yaml              what the subject sees
│   ├── protocol_calibration.yaml  protocol_evaluation.yaml  protocol_control.yaml
│   └── pipeline.yaml              filters, spectrum, integrator
└── launch/
    ├── setup.launch.py  calibration.launch.py  evaluation.launch.py  control.launch.py
```

To start from an empty package instead: `ros2 pkg create my_bci --build-type ament_cmake`, make the two folders and add the `install` line.

!!! important "Rebuild after every change"
    The launch files read the **installed** copies. After editing a file run `colcon build --packages-select tutorial_first_pipeline` again.

## 2. How a YAML file is read

```yaml
/acquisition:                  # the NAME of the node this section is for
    ros__parameters:           # always this line
        acquisition.framerate: 16.0
```

The section must be the name that the launch file gives to the node (`name='acquisition'`), otherwise it is silently ignored. The section `/**` is read by **every** node that loads the file.

## 3. The amplifier

Pick the file of your amplifier and edit it. For a g.USBamp:

```yaml title="config/acquisition_gusbamp.yaml"
--8<-- "first-pipeline/tutorial_first_pipeline/config/acquisition_gusbamp.yaml"
```

| Parameter | Meaning |
|---|---|
| `acquisition.plugin` | which amplifier: the only line that changes the hardware |
| `samplerate`, `framerate` | samples per second, and packets per second (512 / 16 = 32 samples each) |
| `sensors.eeg.labels` | the electrode on each input, **in order**. The decoder finds the channels by these names (upper and lower case matter) |
| `triggers.*` | the digital line, recorded with the signal |

For the other amplifiers: `acquisition_eego.yaml` ([ANT Neuro](../../../packages/acquisition/antneuro.md)) and `acquisition_lsl.yaml` ([LSL](../../../packages/acquisition/lsl.md)). The vendor SDK of g.tec or eego must be installed: it is not part of ROS2neuro. Treat the eego and LSL files as a starting point: they have not been tried with an amplifier as they are written here.

## 4. The classes and the feedback

```yaml title="config/layout.yaml"
--8<-- "first-pipeline/tutorial_first_pipeline/config/layout.yaml"
```

The manager, control and the feedback all load this file, so these values are written **once**. `classes` are the [codes](../../../concepts/protocols.md#classes-and-codes) of your tasks, their order is left, right on the wheel. `thresholds` is how far the wheel must go: one number per class, above 0.5 and at most 1.

```yaml title="config/feedback.yaml"
--8<-- "first-pipeline/tutorial_first_pipeline/config/feedback.yaml"
```

`plugin` chooses the drawing: the [wheel](../../../packages/feedback/wheel.md) (two classes) or the [bars](../../../packages/feedback/bar.md).

## 5. Check the signal

Wear the cap, then start only the amplifier and the visualizer:

```bash
ros2 launch tutorial_first_pipeline setup.launch.py amplifier:=gusbamp     # or eego, lsl
```

Every channel must show EEG; blinks and jaw movements must be visible. Fix the electrodes now, then close with Ctrl-C.

Next: [Calibration](calibration.md).
