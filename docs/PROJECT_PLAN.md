# Neo Project Plan

Status: proposed project charter

Date: 2026-07-25

Primary platform: generic ARM64 Linux 7, starting with QEMU `virt`; Jetson and
other available ARM64 boards are hardware backends

## 1. Product promise

Neo is a Linux 7 workload laboratory and resource manager for embodied-robot
stacks. It first asks:

1. How do representative camera, LiDAR, VLA, perception, SLAM, planning,
   navigation, middleware, and control workloads consume and contend for Linux
   resources on ARM64?
2. Which latency, jitter, drop, pressure, priority, lifecycle, and device-queue
   failures are reproducible under realistic workload combinations?
3. How far can existing cgroup, BPF, `sched_ext`, PSI, real-time, tracing, and
   driver mechanisms solve those failures?
4. Which remaining gap, if any, justifies a Linux or driver extension?

The concrete promise is:

> Neo provides reproducible embodied workload profiles, cross-layer traces, and
> resource policies on Linux 7; every proposed kernel extension must be
> justified by a real workload failure that the best applicable existing Linux
> mechanism does not solve.

Stale-action/effect isolation remains one initial stress case, not the assumed
central problem.

## 2. Users and value

Primary users:

- developers debugging ROS 2, Dora, VLA, and WAM robot stacks;
- driver and runtime developers testing failure behavior;
- platform teams tuning ARM64 robot computers;
- CI systems that need reproducible robot-domain fault injection;
- OS researchers deciding which embodied mechanisms belong in userspace,
  Linux, a safety MCU, or a microkernel.

Capabilities that are not available as one enforceable facility in a typical
ARM64/Linux robot stack:

- a reproducible suite spanning sensors, AI inference, SLAM, planning,
  navigation, middleware, and control;
- cross-resource characterization across CPU, accelerators, memory, I/O,
  interrupts, thermal limits, and device queues;
- comparable stock, static-tuned, cgroup, real-time, BPF, and `sched_ext`
  policies;
- cross-layer causal identity from observation to physical-effect request;
- systematic injection and replay of semantic robot faults;
- revocation checked at the final actuator choke point rather than only at a
  task process or middleware node;
- explicit distinction between rejected, queued, started, completed,
  cancelled, and non-cancellable live effects.

## 3. Non-goals for the first release

- a custom CPU ISA or Linux architecture port;
- a replacement for ROS 2, Dora, CUDA, TensorRT, or Linux;
- a new on-disk filesystem;
- instruction-level or bit-exact replay of Jetson GPU execution;
- hard-real-time guarantees for an entire VLA pipeline;
- automatic rollback of the physical world;
- unrelated kernel rewrites outside the embodied-effect contract.

## 4. Initial cross-component contract

The workload framework records every relevant event with:

```text
run_id
sequence
task_id
epoch
observation_id
producer
monotonic_timestamp
deadline
```

Actuator effect requests additionally carry:

```text
effect_id
actuator
operation
parameters_digest
causal_observations[]
valid_until
idempotency_key
authority
```

Effect lifecycle:

```text
proposed -> prepared -> dispatched -> started -> completed
                    \-> rejected
                    \-> cancelled
                    \-> live_obligation
```

The first semantic stress-case invariant is:

```text
dispatch(effect) implies
  effect.epoch == current_epoch(effect.task_id)
  and now <= effect.valid_until
  and authority_allows(effect)
```

This invariant is one characterization target. Epoch validation must occur at
the last software-controlled actuator choke
point. Suspending or killing the old policy process is not sufficient because
results and commands may already be buffered elsewhere.

## 5. Technical architecture

```text
ROS 2 / Dora / native robot application
                  |
        neo-agent / neoctl
 task epochs, gateway, trace, replay
                  |
      libbpf maps and ring buffers
                  |
      existing Linux 7 mechanisms
 cgroup v2 | BPF LSM | tracing | sched_ext
 PSI | pidfd | SCHED_DEADLINE | PREEMPT_RT
                  |
        existing device drivers
                  |
      virtual or physical actuator
```

### 5.1 Existing Linux 7 mechanisms first

The MVP does not introduce a syscall, miscdevice, or new subsystem. It first
builds and measures a composition of existing kernel mechanisms:

- cgroup v2 defines one resource and lifecycle domain per embodied task,
  controller, inference worker, logger, and device gateway;
- `cgroup.freeze` and `cgroup.kill`, together with pidfds, provide explicit
  process quiescence and termination;
- BPF LSM restricts direct access to protected actuator device endpoints so
  commands must pass through the designated gateway;
- BPF tracepoints, fentry/fexit where available, and BPF ring buffers export
  ordered kernel events to the recorder;
- BPF maps carry task, epoch, cgroup, and policy metadata shared by attached BPF
  programs and the userspace control plane;
- `sched_ext` experiments with cgroup/task-aware CPU scheduling and falls back
  safely when its BPF scheduler exits or fails;
- `SCHED_DEADLINE` or PREEMPT_RT handles control loops that need established
  real-time scheduling rather than an experimental `sched_ext` policy;
- PSI reports CPU, memory, and I/O pressure for admission, load shedding, and
  degradation policies;
- existing dma-buf/fence, SocketCAN, tty, USB, V4L2, and vendor accelerator
  interfaces remain the device data paths.

This is still kernel work: eBPF, BPF LSM, and `sched_ext` policies execute in the
kernel and are verified/managed through Linux kernel interfaces. The project
simply avoids changing core Linux before demonstrating a missing mechanism.

The initial Linux 7 configuration enables at least BPF, BPF JIT, BTF, cgroup
BPF, BPF LSM, `sched_ext`, PSI, and the tracing/selftest facilities required by
the selected programs. The exact config and feature probe are shipped and
tested rather than assumed.

### 5.2 Userspace control plane

Userspace is the normal process layer that loads and configures the existing
kernel mechanisms. It does not mean that all scheduling, security, tracing, or
resource isolation happens outside the kernel.

The Rust userspace components provide:

- `neo-agent` for creating cgroups, loading BPF objects, updating BPF maps,
  monitoring pidfds/PSI, and controlling the actuator gateway;
- `neoctl` for task epochs, fault campaigns, inspection, and replay;
- `neo-runtime` adapters for ROS 2, Dora, and native applications;
- causal graph construction and monotonic event sequencing;
- MCAP trace storage;
- offline replay with physical outputs disabled;
- experiment orchestration and result summaries.

Inference accelerators are initially treated as opaque asynchronous devices.
Neo records model and configuration identity, input identity, output digest,
completion order, timing, and deadline status. Replay may substitute the
recorded output. Rerunning CUDA/TensorRT is a separate, non-bit-exact validation
mode.

### 5.3 What "userspace driver" means

Neo distinguishes three cases:

1. A normal kernel driver owns enumeration, MMIO, IRQ, DMA, power, and the
   standard Linux subsystem. Neo adds a kernel effect hook before hardware queue
   admission.
2. A split driver uses a small kernel/VFIO/UIO component for ownership,
   interrupt delivery, DMA/IOMMU safety, and mapping, while a userspace process
   implements the device protocol.
3. A userspace adapter uses an existing kernel interface such as SocketCAN,
   tty, USB, V4L2, or a vendor GPU/camera API. This is not a complete userspace
   driver.

Custom PCIe or FPGA devices may be suitable for VFIO/IOMMUFD. CAN, serial, USB,
Jetson GPU, and vendor camera stacks should not be casually reimplemented as
userspace drivers. For those devices, Neo integrates through their existing
kernel driver or through a dedicated kernel/safety-controller gateway.

### 5.4 Storage

Use MCAP for timestamped streams, schemas, attachments, and metadata, plus a
small committed effect-receipt index if required. Store data on an existing
filesystem.

Do not build a filesystem until measurements identify a requirement that MCAP
and existing filesystems cannot satisfy, such as unavoidable payload copies,
cross-device durability ordering, or recovery of a committed effect prefix.

### 5.5 Containment and observability

After the broker contract works:

- use cgroups for process/resource containment;
- use seccomp to deny direct access or interpose a narrow legacy syscall
  surface;
- use eBPF tracepoints for observability;
- evaluate `sched_ext` only as a pinned-kernel scheduling experiment.

Neither eBPF nor `sched_ext` is the actuator safety boundary.

### 5.6 Virtual test platform

Run ARM64 Linux on QEMU `virt`. Reuse the Rust broker as a vhost-user backend
for virtual sensor, accelerator, and actuator queues.

The virtual lane provides:

- deterministic virtual time;
- CI fault injection;
- VM snapshot plus broker-log replay;
- driver protocol fuzzing;
- architecture-independent tests without a custom ISA.

QEMU instruction record/replay does not cover external CUDA or physical devices;
all such inputs must remain broker-mediated and logged.

### 5.7 Gap gate for new kernel code

A new UAPI, subsystem, driver hook, Rust kernel abstraction, or miscdevice is
justified only if the existing-mechanism matrix demonstrates at least one of
these:

- the broker cannot exclusively own the real endpoint;
- a command can bypass the final epoch check;
- IRQ/DMA/device-queue ordering cannot be observed or controlled from
  userspace;
- a watchdog or revocation action must survive broker failure;
- measured latency or jitter violates the acceptance target;
- an agreed in-tree driver needs a reusable Rust abstraction.

The expected hard boundary is semantic state already inside a device or driver
queue. cgroup freezing stops tasks but does not invalidate buffered commands;
BPF LSM can control access but cannot automatically understand every vendor
command format; an IOMMU can block future DMA but cannot prove that a physical
actuator stopped. If this boundary is reached in a real test, the next step is a
minimal driver admission/revocation hook, not a broad new kernel subsystem.

VFIO/IOMMUFD is considered only for an isolatable DMA device with known reset
semantics. IOMMU revocation alone does not prove that a device queue has drained
or an actuator has reached a safe state.

## 6. Milestones and gates

### M0: Linux 7 mechanism inventory and executable contract

Deliver:

- the workload matrix in `docs/WORKLOAD_MATRIX.md`;
- workload manifests for sensor, inference, SLAM/planning/navigation, and
  control components;
- trace schema and the initial effect lifecycle state machine;
- Linux 7 ARM64 configuration and QEMU `virt` boot;
- a capability/coverage matrix for cgroup v2, BPF LSM, tracing, BPF ringbuf,
  `sched_ext`, PSI, pidfd, real-time policies, dma-buf/fence, and relevant
  driver interfaces;
- a feature probe and reproducible kernel configuration;
- initial libbpf CO-RE programs and Rust control-plane loader;
- reference mock sensor, delayed inference worker, and mock actuator;
- property tests for epoch and receipt invariants;
- selftests for cgroup lifecycle, BPF policy, and process-exit behavior;
- one scripted stale-completion scenario.

Gate:

- at least two representative pipelines run reproducibly;
- resource and latency measurements are attributable to named components;
- no new kernel mechanism is proposed from an unlocalized aggregate symptom.

### M1: Characterization and existing-mechanism control plane

Deliver:

- `neo-agent`, `neo-runtime`, and `neoctl`;
- cgroup layout and lifecycle control;
- BPF LSM device-access policy;
- BPF causal tracing and ring-buffer export;
- one `sched_ext` policy experiment plus SCHED_DEADLINE/PREEMPT_RT comparison;
- delayed virtual actuator gateway using existing Linux interfaces;
- representative RealSense/Orbbec/MID360 and
  YOLO/CLIP/SAM2/VLA/ROS2/Dora/SLAM/planning/navigation profiles as hardware and
  software availability permits;
- record, fault, replay, and inspect CLI commands;
- MCAP trace and effect receipts;
- ROS 2 or Dora adapter;
- ARM64 QEMU CI, with x86_64 build/testing where useful.

Gate:

- every claimed bottleneck has a reproducible workload/interferer pair and a
  trace locating it;
- stock, static-tuned, and applicable existing-mechanism baselines are compared;
- any proposed kernel gap survives the best existing-mechanism configuration.

### M2: ARM64 hardware-in-the-loop

Deliver:

- exact board, kernel/BSP, device-tree, and hardware manifest;
- camera/inference adapter;
- loopback or real CAN/serial actuator gateway;
- delayed completion, task switch, process crash, and device reconnect tests;
- auditable logs and video for physical tests.

Gate:

- the same contract holds on hardware;
- all direct actuator bypass paths are documented or closed.

### M3: Extended ARM64 virtual embodied machine

Deliver:

- QEMU ARM64 `virt` test image;
- standalone vhost-user robot-device backend;
- deterministic fault schedules and CI replay;
- driver and protocol fuzz targets.

Gate:

- the virtual and Jetson lanes consume the same protocol and conformance tests.

### M4: Minimal kernel extension/RFC, only if the gap gate is met

Deliver:

- a failure trace showing exactly which existing mechanism and hook is
  insufficient;
- the smallest reusable kernel subsystem/driver API;
- C or Rust reference drivers in the relevant subsystems;
- KUnit/kselftest and userspace conformance tests;
- RFC-quality patch series.

Gate:

- the kernel version supplies a measurable guarantee or capability that the
  userspace gateway cannot provide.

## 7. Evaluation protocol

### 7.1 Explicit claims

| ID | Claim | Falsifier |
|---|---|---|
| C1 | Neo can reproducibly characterize representative embodied pipelines and interference. | Repeated runs cannot reproduce the reported trend or localize it to components/resources. |
| C2 | Existing Linux 7 policies can be compared apples-to-apples under the same workload and fault schedule. | A policy comparison changes workload, input, model, or success criteria. |
| C3 | The selected existing-mechanism composition improves at least one end-to-end metric without hiding failures or unacceptable regressions. | Improvement disappears under the locked protocol or harms required control/task outcomes. |
| C4 | Every proposed kernel extension corresponds to a measured gap left by the best applicable existing mechanism. | cgroup/BPF/RT/sched_ext/driver configuration solves the same case adequately. |
| C5 | For the stale-action stress case, old-epoch commands are either rejected before dispatch or explicitly reported as already-started live obligations. | A stale effect executes silently or is falsely reported cancelled. |

### 7.2 Locked variables

For every direct comparison, lock:

- application/policy and model checkpoint;
- input observations and initial state;
- fault schedule and random seed;
- task and switch time;
- device interface and control frequency;
- kernel, Jetson BSP, firmware, and power mode;
- success and failure labels.

### 7.3 Baselines

1. `Stock`: stock Linux 7 and application defaults.
2. `Pinned`: conventional affinity, priority, IRQ, and static tuning.
3. `Cgroup`: cgroup v2 resource/lifecycle policy.
4. `Realtime`: PREEMPT_RT/SCHED_DEADLINE for the selected critical path.
5. `BPFObserve`: BPF tracing/ringbuf plus PSI telemetry.
6. `BPFEnforce`: BPF LSM and cgroup-aware access policy.
7. `SchedExt`: workload-aware BPF scheduler on an exact kernel build.
8. `Combined`: best composition using only existing mechanisms.
9. `KernelGapFix`, only if M4 exists.

### 7.4 Fault matrix

- delayed accelerator completion across a task switch;
- queued action across process termination;
- sensor delay, drop, duplication, reorder, and stale timestamp;
- broker/application crash and restart;
- actuator rejection, disconnect, reconnect, and queue backlog;
- duplicate effect ID and repeated delivery;
- deadline expiry before dispatch;
- non-cancellable effect already started at revocation.

### 7.5 Metrics

Correctness:

- stale proposed/prepared/dispatched/started effect counts;
- duplicate execution count;
- receipt completeness and lifecycle violations;
- causal-path completeness;
- replay decision-trace match rate;
- false rejection rate in no-fault and no-switch runs.

Timing and cost:

- revocation acknowledgement latency;
- broker admission latency, p50/p95/p99/max;
- end-to-end sensor-to-effect latency;
- control deadline misses;
- CPU, memory, log bandwidth, and storage cost;
- inference throughput change;
- recovery time after component restart.

Robot outcomes:

- task success and abort rate;
- collision, drop, fixture, and resource-ownership violations;
- count and duration of live obligations;
- time to safe stop or compensating action.

### 7.6 Provisional v0.1 acceptance targets

These are engineering targets to validate, not pre-declared achievements:

- zero stale dispatches in at least 10,000 deterministic or randomized virtual
  switch/crash schedules;
- 100% effect-decision trace match in deterministic broker replay;
- 100% receipts for prepared effects, including explicit unresolved live
  obligations;
- no frame-payload copy introduced by causal metadata propagation;
- p99 kernel-plus-userspace admission overhead no more than 5% of the control period and no
  more than 1 ms for a 100 Hz reference loop;
- inference throughput degradation no more than 5% in the reference pipeline;
- revocation acknowledgement and rejection of new stale commands within one
  control period, excluding already-started physical effects;
- hardware-in-the-loop results report all trials and errors separately; physical
  sample counts are set after the loopback characterization establishes failure
  rates.

### 7.7 Required artifacts

Every evaluation bundle records:

- source commit and dirty state;
- kernel release/commit and configuration;
- Jetson model, BSP/JetPack tag, firmware, power mode, and device manifest;
- Rust/LLVM/tool versions;
- policy/model/configuration identity;
- fault schedule and random seed;
- MCAP trace, effect receipts, summary JSON, and failure taxonomy;
- video and device telemetry for physical trials.

## 8. Kernel upstream strategy

### 8.1 Canonical upstream

The canonical kernel upstream is Torvalds' Linux tree. Rust support is already
part of Linux. Kernel changes should ultimately follow normal subsystem and Rust
mailing-list review, not rely on GitHub pull requests as the acceptance path.

As of 2026-07-25:

- mainline development is at 7.2-rc4, stable is 7.1.5, and the current
  linux-next snapshot is `next-20260723`;
- 6.18.y and 6.12.y are longterm series projected through December 2028.

Use:

- Linux 7.1.y as the initial stable development and demonstration line;
- current Torvalds mainline/7.2-rc for `neo-next` development;
- dated `linux-next` snapshots for CI and conflict discovery, not as a product
  branch;
- 6.18.y only as an optional LTS compatibility lane;
- the exact board vendor BSP tag when a physical ARM64 board cannot run the
  selected upstream Linux 7 kernel directly.

### 8.2 Dual-lane policy

Upstream lane:

- never merge NVIDIA vendor code;
- maintain small, bisectable feature branches;
- test latest mainline, 6.18.y, and dated linux-next;
- send Rust patches to both the relevant subsystem and Rust lists;
- contact subsystem maintainers early and send an RFC for major abstractions.

Board-vendor lane:

- pin an immutable BSP source tag chosen for the exact ARM64 product;
- keep only a minimal auditable patch queue and build/configuration scripts;
- use the vendor-supported RT flavor when required and measure actual
  board/driver latency;
- do not assume plain mainline preserves vendor GPU, camera, multimedia,
  display, power, boot, or carrier-board support.

Platform-neutral protocol, broker, tests, and userspace code must build and run
in both lanes.

## 9. Proposed GitHub topology

The `oscommunity` organization already contains `linux_lkl`, a fork of
`lkl/linux`. Do not repurpose it.

Initial repositories:

1. `oscommunity/linux` — fork of `torvalds/linux`, used to pin/test Linux 7,
   carry kernel configuration and selftest work, and later host `neo-next`
   patches only if the gap gate is met.
2. `oscommunity/neo` — specification, Rust userspace control plane, adapters,
   tests, documentation, evaluation artifacts, and demos.
3. `oscommunity/neo-platforms` — exact board/BSP manifests, patch queues, build
   scripts, and hardware validation; no copied proprietary components.

Create later only when needed:

- `oscommunity/neo-ci` for large CI tooling or images;
- a QEMU fork only if a standalone vhost-user backend is insufficient;
- an out-of-tree Rust module template pinned to an exact kernel branch.

Suggested kernel-fork branches, modeled on Rust-for-Linux:

- `neo-next`: features intended for a future upstream merge window;
- `neo-fixes`: fixes for code already accepted in the current cycle;
- scoped `*-next` subtree branches only when review volume justifies them.

GitHub is used for project issues, design documents, internal PR review, CI, and
discoverability. Upstream kernel submission remains patch-based through the
appropriate mailing lists and maintainer trees.

## 10. Immediate decisions before remote creation

1. Confirm the public project name and repository names.
2. Select the first physical ARM64 board and exact kernel/BSP release; QEMU
   ARM64 is the mandatory initial platform and does not block kernel work.
3. Select the first actuator interface: mock, CAN, serial, USB, or a specific
   robot.
4. Select the first application integration: native demo, ROS 2, or Dora.
5. Freeze the M0 stale-completion scenario and trace schema.
6. Create `oscommunity/linux` from `torvalds/linux` and `oscommunity/neo` after
   the public names and M0 contract are confirmed; do not add a new UAPI before
   the existing-mechanism matrix and fault campaign are complete.

## 11. Primary references

- Rust-for-Linux branches: https://rust-for-linux.com/branches
- Rust-for-Linux contributing: https://rust-for-linux.com/contributing
- Linux active releases: https://www.kernel.org/releases.html
- Linux Rust architecture support: https://docs.kernel.org/rust/arch-support.html
- Linux `sched_ext`: https://docs.kernel.org/scheduler/sched-ext.html
- Linux VFIO: https://docs.kernel.org/driver-api/vfio.html
- Linux IOMMUFD: https://docs.kernel.org/userspace-api/iommufd.html
- QEMU ARM `virt`: https://www.qemu.org/docs/master/system/arm/virt.html
- QEMU vhost-user: https://www.qemu.org/docs/master/system/devices/virtio/vhost-user.html
- QEMU record/replay: https://www.qemu.org/docs/master/system/replay.html
- NVIDIA Bring Your Own Kernel:
  https://docs.nvidia.com/jetson/archives/r38.2/DeveloperGuide/SD/Kernel/BringYourOwnKernel.html
- MCAP specification: https://mcap.dev/spec
- ROS 2 MCAP storage plugin:
  https://docs.ros.org/en/ros2_packages/kilted/api/rosbag2_storage_mcap/
