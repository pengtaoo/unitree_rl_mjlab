## DEC-G-20260718-001：关闭独立横向速度奖励参数族并转入偏航耦合审计

* 日期：`2026-07-18`
* 状态：`ACCEPTED`
* 对应关闭任务：`TASK-G6-001`
* 下一任务：`TASK-G7-001`

### 背景

Ablation E 的核心双向速度和偏航指标通过，但后退 world-frame 横向位移 `0.100312 m` 超过 strict 门槛 `0.0679 m`。

Stage G 新增了 command-aware、body-frame `vy`、training-only 的独立横向速度跟踪代价，并完成以下四组 Seed 42 实验：

1. `std=0.10, weight=-0.05`
2. `std=0.10, weight=-0.03`
3. `std=0.10, weight=-0.04`
4. `std=0.15, weight=-0.05`

### 证据

* `w0p05`：全 43 checkpoint 无 strict candidate；
* `w0p03`：全 43 checkpoint 无 strict candidate；
* `w0p04`：全 43 checkpoint 无 strict candidate；
* `std0p15-w0p05`：最终模型和 iter 900–1025 均无 candidate；
* `w0p05/model_1047` 能显著降低双向横移，但前进欠跟踪失败；
* `w0p04/model_1025` 最接近门槛，但前后欠跟踪和后退横移仍轻微失败；
* `std=0.15` 的后期 checkpoint 全部存在前进横移风险。

### 决策

1. 正式关闭当前独立横向速度奖励的 `weight/std` 参数族。
2. 不继续测试 `weight=-0.045` 或更密集权重网格。
3. 不启动 Seed 43。
4. 不立即新增 heading 或 yaw-rate penalty。
5. 下一任务先执行现有 angular reward、yaw command、Train/Play 配置和 reset yaw 语义的只读审计。
6. 不再将 body-frame `vy` 跟踪结果直接等同于 world-frame 横移控制。

### 理由

世界坐标横向速度近似满足：

[
\dot y_w=v_x^b\sin\psi+v_y^b\cos\psi
]

因此，持续 heading 偏差可以在 `vy` 较小时继续产生显著横移。当前参数扫描已经足以说明单纯调整 lateral penalty 的权重和 std 不能稳定得到 strict candidate。

### 影响

* Stage G 参数族关闭状态：

  `lateral_velocity_penalty_effective_in_some_checkpoints_but_no_strict_candidate`

* 下一唯一任务：

  `TASK-G7-001：横移—偏航耦合与现有角速度奖励/重置语义只读审计`

* 在 `TASK-G7-001` 关闭前不允许修改源码或启动训练。

### 尚未证明

本决策不证明偏航是横移失败的唯一原因，也不证明新增 yaw-rate 或 heading penalty 一定有效。下一阶段必须先通过只读审计确认现有实现和 reset 语义。

