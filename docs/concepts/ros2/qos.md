# QoS, discovery and domains

!!! info ""
    A **ROS 2** idea. It explains three things that look like bugs in ROS2neuro and are not: a node that misses the first messages, two sessions that disturb each other,
    and a subscriber that receives nothing.

## What is on this page

| Section | What you find |
|---|---|
| [No master: discovery](#no-master-discovery) | why a node needs a moment before it receives anything |
| [QoS: reliable, volatile, transient local](#qos-reliable-volatile-transient-local) | the policies that decide what a late node receives |
| [What ROS2neuro does about it](#what-ros2neuro-does-about-it) | the 3-second wait, the acquisition started by a service call, the topic with the stream info |
| [Domains](#domains) | `ROS_DOMAIN_ID`, and what happens when two sessions share one |

## No master: discovery

ROS 2 has no `roscore`. Publishers and subscribers find each other on the network with the **DDS** discovery: when a node starts it announces itself, and the others answer.
This takes a moment (typically a fraction of a second, more when many nodes start together). A message published *before* the other side has been discovered is
not delivered to it, unless the QoS says otherwise.

## QoS: reliable, volatile, transient local

Every publisher and subscriber has a **QoS** (quality of service). The ones that matter here:

| Policy | Values | Meaning |
|---|---|---|
| reliability | `reliable` / `best effort` | `reliable` re-sends what is lost; `best effort` does not |
| durability | `volatile` / `transient local` | `volatile`: a subscriber that arrives late gets only what is published from then on. `transient local`: the publisher keeps the last message(s) and gives them to a late subscriber |
| history, depth | the number of messages kept | |

A publisher and a subscriber with **incompatible** QoS (for example a reliable subscriber of a best-effort publisher) are not connected: no error, no data. To see the QoS of both sides:

```bash
ros2 topic info -v /neuroevent
```

## What ROS2neuro does about it

* `NeuroFrameInfo`, the slow, static description of the stream (names, rate, layout), is published with **`transient local`**: a node that starts after the acquisition still receives it.
* The event bus `/neuroevent` is **`reliable` and `volatile`**: a node discovered late **misses the first events**. For this reason the manager waits at least 3 seconds
  (`duration.begin`) before the first event of a session, and the launch files of [`ros2neuro_devel_test`](../../reproducibility/packages/index.md) start the acquisition and the protocol a few seconds after the nodes that listen. The test launchers start the acquisition
  **switched off** and start it with a service call (`/acquisition/start`) together with the manager and the control: every node gets the first frame.
* If your own node must see the first events or frames, start it before the acquisition (or the manager), and do not start them together.

## Domains

A *domain* is a separate "network" of nodes: only nodes with the same `ROS_DOMAIN_ID` (an integer, 0 by default) see each other.

```bash
export ROS_DOMAIN_ID=42        # in every terminal of one session
ros2 node list                 # shows only the nodes of this domain
```

Two sessions in the **same domain** share the topic names, so the nodes of one hear the other: two acquisitions publish on the same `/acquisition/neurodata`, and a leftover process
from a test that you thought was over silently corrupts the next one. Give every session its own `ROS_DOMAIN_ID`, and when something looks wrong look for strays with `ros2 node list`.

---

**Next:** [Launch files](launch.md) · [back to ROS 2 concepts](index.md)
