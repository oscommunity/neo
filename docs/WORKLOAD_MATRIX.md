# Embodied Linux Workload Matrix

Status: initial characterization plan

The matrix is workload-driven. It does not assume in advance that scheduling,
memory, middleware, drivers, or device queues are the dominant problem.

## Component classes

| Class | Initial candidates | Primary resources and interfaces |
|---|---|---|
| RGB-D cameras | RealSense, Orbbec front/wrist devices | USB3, V4L2/vendor SDK, CPU copy/convert, memory bandwidth |
| LiDAR | Livox MID360 | Ethernet/UDP, IRQ/softirq, packet queues, timestamping |
| Detection/segmentation | YOLO, SAM2 | GPU/NPU, CPU preprocessing, memory bandwidth |
| Embedding/retrieval | CLIP | GPU, model memory, batch/latency tradeoff |
| Robot policy | one representative VLA | GPU/NPU, camera inputs, asynchronous action completion |
| Middleware/runtime | ROS 2 and Dora | DDS/IPC/shared memory, executor scheduling, serialization |
| Mapping/SLAM | RTAB-Map, FAST-LIO2 | CPU, memory, camera/LiDAR synchronization |
| Manipulation | MoveIt 2 | planning CPU, collision scene, controller deadlines |
| Navigation | Nav2 | planner/controller CPU, costmaps, sensor callbacks |
| Actuation | mock first; then CAN/serial/USB robot interface | kernel driver, gateway queue, deadline and lifecycle |

## Reference pipelines

### P0: Sensor and inference contention

```text
RGB-D camera -> preprocess -> YOLO/SAM2/CLIP
MID360       -> packet decode -> FAST-LIO2
```

Purpose:

- characterize USB and Ethernet ingress, IRQ/softirq load, CPU preprocessing,
  GPU contention, memory pressure, timestamp skew, frame/packet loss, and
  thermal behavior.

### P1: Mobile manipulation

```text
RGB-D + MID360
   -> FAST-LIO2 / RTAB-Map
   -> Nav2
   -> VLA / MoveIt 2
   -> base and arm gateway
```

Purpose:

- characterize interference between localization, navigation, foundation-model
  inference, planning, and control;
- determine whether stock scheduling and cgroup controls protect the control
  path without starving perception or logging.

### P2: Front and wrist perception

```text
front RGB-D -> mapping / navigation / scene understanding
wrist RGB-D -> detection / segmentation / grasp pipeline
```

Purpose:

- characterize simultaneous camera bandwidth, callback/executor interference,
  GPU queueing, data copies, and task-dependent priority changes.

### P3: Task switch and delayed completion

```text
task A inference --delayed--> old action
task switch A -> B
task B control -----------> actuator gateway
```

Purpose:

- retain stale-action/effect isolation as one concrete stress case;
- determine whether cgroup, BPF LSM, process lifecycle control, and a gateway
  suffice or whether a driver/device queue hook is required.

## Interference campaigns

| ID | Foreground workload | Interferer | Questions |
|---|---|---|---|
| I0 | 100 Hz controller | CPU stress and logging | Deadline misses, scheduler latency, cgroup isolation |
| I1 | FAST-LIO2 | YOLO/SAM2/VLA inference | CPU/GPU/memory contention, localization drift |
| I2 | Nav2 | RTAB-Map database activity | I/O and memory pressure, planner/controller jitter |
| I3 | MoveIt 2 execution | VLA inference burst | planning/control latency and priority inversion |
| I4 | dual RGB-D capture | LiDAR packet burst | USB/Ethernet IRQ load, drops, timestamp skew |
| I5 | complete pipeline | thermal/power cap | graceful degradation and admission policy |
| I6 | task B controller | delayed task A completion | stale work and device-queue behavior |
| I7 | complete pipeline | node/driver disconnect and restart | recovery time, queue/lifecycle correctness |

## Existing-mechanism policy variants

1. `Stock`: stock Linux 7 configuration and application defaults.
2. `Pinned`: CPU affinity, IRQ affinity, priorities, and static resource tuning.
3. `Cgroup`: cgroup v2 CPU, cpuset, memory, I/O, freeze, and kill policies.
4. `Realtime`: PREEMPT_RT/SCHED_DEADLINE for the selected control path.
5. `BPFObserve`: BPF tracing, ring buffers, and PSI-driven telemetry.
6. `BPFEnforce`: BPF LSM device-access policy and cgroup-aware enforcement.
7. `SchedExt`: workload-aware BPF scheduler pinned to an exact Linux 7 build.
8. `Combined`: the best existing-mechanism composition found without new
   kernel UAPI.
9. `KernelGapFix`: included only after a measured gap justifies kernel or
   driver changes.

## Metrics

System:

- CPU utilization, run-queue latency, migrations, preemptions, IRQ/softirq
  time, and context switches;
- GPU/NPU utilization, queue/completion latency, model residency, and
  throughput;
- memory footprint, bandwidth where available, reclaim, page faults, OOM, and
  PSI;
- USB/Ethernet throughput, frame/packet drops, timestamp skew, and queue depth;
- storage/logging bandwidth, thermal throttling, frequency, and power mode.

Pipeline:

- sensor-to-perception, perception-to-plan, plan-to-command, and full
  sensor-to-actuator latency distributions;
- control deadline miss rate and maximum consecutive misses;
- ROS 2/Dora callback and queue latency;
- SLAM trajectory error/loss, Nav2 progress/success, MoveIt 2 planning and
  execution success, and VLA task success;
- stale work, duplicate commands, recovery time, and live obligations.

## Characterization rule

Do not design new kernel mechanisms from aggregate CPU utilization alone.
Every proposed extension must be backed by:

1. a reproducible workload and interference pair;
2. an event trace localizing the bottleneck or semantic gap;
3. comparison against the best applicable existing Linux mechanism;
4. a falsifiable claim for what the extension changes;
5. an unchanged workload replay demonstrating the improvement and its cost.
