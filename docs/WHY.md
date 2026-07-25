# Why Neo Exists

## The gap

Linux performance and real-time work is often evaluated with isolated
microbenchmarks. Robotics frameworks are often evaluated with task-success or
algorithm metrics. Neither view alone explains an embodied system failure.

A robot pipeline can miss a control deadline because of:

- camera conversion and memory copies;
- LiDAR receive-path IRQ and softirq bursts;
- middleware executor or DDS queueing;
- CPU scheduling and priority inversion;
- accelerator queue contention;
- memory pressure, reclaim, or model residency;
- storage and recording interference;
- driver or device-internal queues;
- power and thermal throttling.

The application sees the final symptom, while Linux sees disconnected tasks,
cgroups, file descriptors, sockets, buffers, and devices.

## What Neo changes

Neo creates a common experimental unit:

```text
workload + inputs + model/config + kernel + hardware manifest
+ interference/fault schedule + trace + outcome
```

That unit makes three activities possible:

1. reproduce an embodied systems failure;
2. compare existing Linux mechanisms without changing the workload;
3. justify a kernel or driver change with evidence from the residual gap.

## What success looks like

Neo is useful if a developer can:

- select a representative robot pipeline;
- reproduce its latency and interference behavior;
- identify the layer and resource responsible for a failure;
- apply a cgroup, BPF, real-time, scheduler, or driver policy;
- replay the same experiment;
- obtain a result bundle that another machine can audit.

Neo is also successful when an apparent kernel problem disappears after correct
use of an existing mechanism. Avoiding an unnecessary kernel patch is a valid
result.

## Evidence standard

No optimization claim should rely only on average CPU or GPU utilization.
Results must retain:

- exact source, kernel, configuration, model, firmware, and hardware identity;
- locked inputs and interference schedule;
- latency distributions rather than averages alone;
- task-level and robot-level outcomes;
- errors and excluded trials;
- traces that connect the symptom to the proposed mechanism.

## Kernel-extension gate

A new UAPI, scheduler feature, BPF hook, Rust abstraction, driver hook, or
subsystem is considered only when:

1. a real workload fails reproducibly;
2. evidence localizes the missing kernel capability;
3. the best existing mechanism has been evaluated fairly;
4. the proposed extension has a falsifiable benefit;
5. the same workload demonstrates the benefit and cost.
