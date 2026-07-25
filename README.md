# Neo

Linux 7 workload laboratory and resource manager for embodied robotics.

[中文说明](README.zh-CN.md)

## Why Neo?

An embodied robot is not one application. It is a continuously interacting
system of cameras, LiDAR, perception and foundation models, middleware, SLAM,
planning, navigation, control, drivers, and accelerators.

Real stacks combine components such as RealSense, Orbbec, Livox MID360, VLA
inference, YOLO, CLIP, SAM2, ROS 2, Dora, RTAB-Map, FAST-LIO2, MoveIt 2, and
Nav2. They contend for CPU time, GPU/NPU queues, memory bandwidth, USB and
Ethernet ingress, interrupts, storage, power, and thermal headroom. A failure
seen by the robot may originate several layers below the application that
reports it.

Linux already provides powerful mechanisms including cgroup v2, eBPF, BPF LSM,
`sched_ext`, PSI, pidfds, PREEMPT_RT, SCHED_DEADLINE, dma-buf, and mature driver
subsystems. What is missing is a reproducible embodied workload suite and a
cross-layer method for applying and evaluating these mechanisms together.

Neo starts there. It does not invent a kernel problem first.

## Goals

- Build reproducible end-to-end embodied workloads on generic ARM64 Linux 7.
- Attribute latency, jitter, drops, pressure, interference, and failures across
  application, middleware, scheduler, memory, I/O, driver, and device layers.
- Compare stock Linux, static tuning, cgroup, real-time policies, eBPF/LSM,
  `sched_ext`, PSI-driven policies, and their best composition.
- Provide a Rust control plane for workload deployment, policy management,
  tracing, interference campaigns, replay, and result packaging.
- Add Linux or driver extensions only for measured gaps that remain after the
  best applicable existing mechanism is evaluated.
- Develop kernel work in the open and send generally useful changes through the
  normal upstream Linux process.

## Non-goals

- A new CPU ISA or Linux architecture port.
- A replacement for Linux, ROS 2, Dora, CUDA, TensorRT, or robot frameworks.
- A benchmark that reports only aggregate utilization without causal evidence.
- Kernel patches justified only by hypothetical workloads.
- Claims of deterministic physical-world rollback or bit-identical GPU replay.

## Initial scope

```text
Sensors                 AI and perception       Robot software
RealSense / Orbbec  ->  YOLO / CLIP / SAM2  -> ROS 2 / Dora
Livox MID360        ->  VLA inference        -> RTAB-Map / FAST-LIO2
                                               MoveIt 2 / Nav2 / control
                              |
                              v
                    Linux 7 on ARM64
        cgroup v2 | eBPF/LSM | sched_ext | PSI | RT
```

QEMU ARM64 `virt` is the reproducible base platform. Physical ARM64 boards are
added as hardware backends with exact kernel, BSP, firmware, and device
manifests.

## Method

1. Run a named workload and interference pair.
2. Capture cross-layer evidence.
3. Localize the bottleneck or semantic gap.
4. Apply the best existing Linux mechanism.
5. Replay the unchanged workload and report improvements and regressions.
6. Propose kernel or driver changes only if the residual gap is reproducible.

## Current stage

Neo is in M0: community bootstrap, workload selection, Linux 7 configuration,
and measurement protocol definition. No performance or kernel claims have been
established yet.

See:

- [Project plan](docs/PROJECT_PLAN.md)
- [Why this project exists](docs/WHY.md)
- [Workload and interference matrix](docs/WORKLOAD_MATRIX.md)
- [Governance](GOVERNANCE.md)
- [Contributing](CONTRIBUTING.md)

## Community

Questions and early design discussion belong in GitHub Discussions. Reproducible
bugs, workload requests, and scoped proposals belong in Issues. Kernel-facing
changes are developed with the relevant upstream subsystem and mailing lists in
mind from the beginning.

Neo is licensed under the [MIT License](LICENSE). Future Linux-kernel patches
remain subject to the Linux kernel's GPL-2.0-only license and contribution
process.
