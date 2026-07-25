# Neo

Neo 是一个面向具身机器人的 Linux 7 工作负载实验平台与资源管理项目。

## 为什么要做

真实机器人不是一个单独的程序，而是 RealSense、Orbbec、MID360、VLA、
YOLO、CLIP、SAM2、ROS 2、Dora、RTAB-Map、FAST-LIO2、MoveIt 2、Nav2
和控制驱动等组件共同运行的复杂系统。

这些负载会同时竞争 CPU、GPU/NPU、内存带宽、USB、以太网、IRQ、存储、
功耗和散热资源。机器人最终表现出的延迟、掉帧、定位漂移、控制超时或任务
失败，可能来自应用、middleware、调度器、内存回收、驱动和设备队列中的
任意一层。

Linux 已经提供 cgroup v2、eBPF、BPF LSM、`sched_ext`、PSI、pidfd、
PREEMPT_RT、SCHED_DEADLINE、dma-buf 等机制。Neo 首先要做的不是凭空
发明新内核接口，而是建立可重复的具身工作负载，测清楚现有机制能解决什么、
不能解决什么。

## 项目目标

- 在通用 ARM64 Linux 7 上运行可重复的端到端具身负载。
- 建立跨应用、middleware、调度、内存、I/O、驱动和设备的观测链。
- 公平比较 stock Linux、静态调优、cgroup、实时策略、eBPF/LSM、
  `sched_ext`、PSI 和组合策略。
- 使用 Rust 构建 workload、policy、trace、replay 和结果管理控制面。
- 只有真实负载证明现有机制仍有缺口时，才增加 Linux 或驱动扩展。
- 对具有通用价值的改动，遵循 Linux upstream 社区流程推进。

## 第一阶段

1. 选择两条可运行的代表性 pipeline。
2. 固定输入、模型、配置、内核、设备和干扰条件。
3. 建立 Linux 7 ARM64/QEMU 基线。
4. 接入 cgroup、eBPF、BPF LSM、`sched_ext`、PSI 和实时机制。
5. 输出可审计的 trace、指标、失败分类和复现实验。

详细内容见：

- [项目计划](docs/PROJECT_PLAN.md)
- [项目意义](docs/WHY.md)
- [工作负载矩阵](docs/WORKLOAD_MATRIX.md)
- [治理规则](GOVERNANCE.md)
- [贡献指南](CONTRIBUTING.md)
