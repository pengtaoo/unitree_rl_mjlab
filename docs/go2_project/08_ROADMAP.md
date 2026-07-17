# Unitree Go2 项目后续路线图

## 1. 主线 A：当前算法闭环

### Stage G0：实现前只读审计

- Task：`TASK-G0-001`
- 不修改源码；
- 核验导出链、插入锚点、配置导入和预期 patch；
- 设计数学和张量测试；
- 输出只读审计报告。

### Stage G1：创建分支并实现 reviewed patch

计划分支：

`ablation/go2-lateral-track-w0p05`

计划仅修改：

1. `src/tasks/velocity/mdp/rewards.py`
2. `src/tasks/velocity/config/go2/env_cfgs.py`

如 `mdp/__init__.py` 已使用 `from .rewards import *`，不得无必要修改。

### Stage G2：静态和单元测试

- `py_compile`
- `git diff --check`
- 配置实例化；
- training/play 隔离；
- 数学零点、对称、单调、有界；
- tensor shape/device；
- 无 CPU 循环；
- 奖励分布离线尺度分析。

### Stage G3：20-iteration smoke

- 512 envs；
- Seed 42；
- 20 iterations；
- from scratch；
- 无 NaN/Inf/OOM；
- 配置注入日志正确；
- checkpoint 与 ONNX 正常。

### Stage G4：Seed 42 正式训练

- 512 envs；
- 1048 iterations；
- save interval 25；
- from scratch；
- 先归档，再评测。

### Stage G5：Key-3

顺序：

1. stand；
2. forward +0.3；
3. backward -0.3。

失败时按门槛停止。

### Stage G6：checkpoint 扫描

只在最终模型接近门槛或存在合理训练阶段折中时执行。

### Stage G7：多训练种子

严格候选出现后至少：

- Seed 42；
- Seed 43；
- Seed 44 或其他预冻结 seed。

## 2. 主线 B：完整控制性能矩阵

在 G 多种子候选稳定后：

### 纵向速度

- ±0.1
- ±0.2
- ±0.3
- ±0.5
- ±0.8

### 横向速度

- `vy=±0.2`
- `vy=±0.3`

### 转向

- `wz=±0.3`
- `wz=±0.6`

### 组合命令

- 前进 + 转向；
- 后退 + 转向；
- 横移 + 转向。

### 瞬态

- 0 → +0.3；
- +0.3 → 0；
- 0 → -0.3；
- +0.3 → -0.3；
- 横移方向切换。

### 长时

- 20–30 s 低偏差积累测试。

## 3. 主线 C：鲁棒性

- 摩擦；
- 机身质量；
- 质心；
- 腿部质量和惯量；
- motor strength；
- PD 参数；
- 控制延迟；
- action dropout；
- IMU/encoder 噪声；
- push disturbance；
- 小坡度和高度扰动。

输出：

- 成功率；
- 均值和标准差；
- 置信区间；
- 失败模式分类。

## 4. 主线 D：Sim2Sim 与部署

1. PyTorch 与 ONNX 输出一致性；
2. 47 维观测顺序；
3. normalization；
4. 12 关节顺序；
5. default joint pose；
6. action scale；
7. 50 Hz 时序；
8. PD 参数；
9. 推理延迟和 jitter；
10. 另一个仿真后端 Sim2Sim；
11. 安全状态机和急停；
12. 真机分级解锁。

## 5. 并行学习线：岗位能力补齐

### L1：运动学

- \(SO(3)\)、\(SE(3)\)
- FK
- Jacobian
- IK
- Pinocchio Go2 URDF 实践

### L2：动力学

- floating-base dynamics
- CRBA
- RNEA
- contact Jacobian
- centroidal dynamics

### L3：经典控制

- PD
- gravity compensation
- impedance
- WBC
- QP
- MPC

### L4：状态估计

- IMU
- encoder
- contact
- EKF
- base velocity

### L5：时序网络

- history stack
- GRU/LSTM
- Transformer
- MoE/S-MoE

### L6：C++ 与部署

- Eigen
- Pinocchio C++
- ONNX Runtime
- real-time loop
- logging
- safety

## 6. 里程碑产物

| 里程碑 | 必须产物 |
|---|---|
| Stage G 关闭 | 多种子实验报告 + 决策 |
| 名义场景完成 | 全命令矩阵与曲线 |
| 鲁棒性完成 | 成功率与失败模式 |
| Sim2Sim 完成 | 一致性与延迟报告 |
| 运动学补课完成 | Pinocchio FK/Jacobian 项目 |
| 动力学补课完成 | CRBA/RNEA 示例与讲解 |
| 面试准备完成 | 项目讲稿、追问、边界声明 |
