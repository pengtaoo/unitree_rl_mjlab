# Go2 项目技术知识地图

> 目标：把每一次工程任务转化为运动控制算法岗位所需的深层知识，而不是只记住命令。

## 1. 当前能力分层

| 方向 | 当前状态 | 下一步证据 |
|---|---|---|
| PPO / Actor-Critic / GAE | 已有项目实践，需深化推导与训练诊断 | 能解释 clipping、GAE、entropy、action std 与行为关系 |
| 奖励与命令分布 | 已有较强实践 | 完成横向惩罚尺度分析和多目标冲突分析 |
| MuJoCo / Warp | 已能训练和排错 | 补充 contact、Jacobian、后端同步机制 |
| 定量评测 | 已建立 | 增加冻结测试集、统计区间和鲁棒性 |
| Git/归档/复现 | 较强 | 协议化、实验台账自动化 |
| 机器人运动学 | 基础不足 | Pinocchio FK/Jacobian 与 MuJoCo 交叉验证 |
| 刚体动力学 | 基础不足 | CRBA、RNEA、接触动力学实践 |
| 经典闭环控制 | 需系统补齐 | PD、阻抗、WBC、QP、MPC |
| C++ 机器人库 | 需补齐 | Pinocchio C++ 最小程序 |
| 时序网络 | 尚未系统实践 | 历史堆叠 MLP 与 GRU 对照 |
| Sim-to-Real | 尚未开始 | ONNX 一致性、延迟、噪声、Sim2Sim |
| 真机调试 | 无法夸大 | 学习接口、安全、状态估计；如实描述经验边界 |

## 2. 强化学习主线

### 必须掌握

- MDP；
- policy、value、advantage；
- on-policy 数据；
- PPO probability ratio；
- clipped surrogate objective；
- GAE；
- entropy；
- observation normalization；
- Gaussian action distribution；
- action std；
- curriculum；
- domain randomization；
- asymmetric Actor-Critic。

### 项目实践问题

1. 为什么训练 reward 更高不一定控制指标更好？
2. 为什么 angular std 收紧会压制偏航但让纵向速度变保守？
3. 为什么共享线速度权重提高后，后退横移仍可能失败？
4. 为什么训练 seed 产生互斥折中？
5. checkpoint 扫描为何会产生 selection bias？

### 面试输出

- 5 分钟 PPO 推导；
- 3 分钟解释本项目 Actor/Critic 观测差异；
- 一个 reward hacking 或指标错误案例；
- 一个训练种子方差案例。

## 3. 空间数学与运动学

### 必须掌握

- 旋转矩阵；
- Euler angle；
- quaternion；
- \(SO(3)\)、\(SE(3)\)；
- 齐次变换；
- FK；
- geometric Jacobian；
- differential kinematics；
- numerical IK；
- singularity；
- damped least squares。

### 项目实践

使用 Pinocchio 读取 Go2 URDF：

1. 输出关节和 frame 列表；
2. 计算四个足端 FK；
3. 计算足端 6D Jacobian；
4. 通过有限差分验证 Jacobian；
5. 与 MuJoCo 足端位置交叉验证；
6. 分析关节顺序和 frame 顺序。

### 关键公式

\[
{}^A\mathbf{T}_B=
\begin{bmatrix}
{}^A\mathbf{R}_B & {}^A\mathbf{p}_B\\
0 & 1
\end{bmatrix}
\]

\[
\dot{\mathbf{x}}
=
\mathbf{J}(\mathbf{q})\dot{\mathbf{q}}
\]

阻尼最小二乘：

\[
\dot{\mathbf{q}}
=
\mathbf{J}^T
(\mathbf{J}\mathbf{J}^T+\lambda^2\mathbf{I})^{-1}
\dot{\mathbf{x}}_d
\]

## 4. 刚体动力学

### 必须掌握

浮动基多刚体动力学：

\[
\mathbf{M}(\mathbf{q})\ddot{\mathbf{q}}
+
\mathbf{h}(\mathbf{q},\dot{\mathbf{q}})
=
\mathbf{S}^T\boldsymbol{\tau}
+
\mathbf{J}_c^T\boldsymbol{\lambda}
\]

其中：

- \(\mathbf{M}\)：质量矩阵；
- \(\mathbf{h}\)：Coriolis、离心和重力等非线性项；
- \(\mathbf{S}\)：执行器选择矩阵；
- \(\mathbf{J}_c\)：接触 Jacobian；
- \(\boldsymbol{\lambda}\)：接触力。

### Pinocchio 实践

- `forwardKinematics`
- `computeJointJacobians`
- `crba`
- `nonLinearEffects`
- `rnea`
- `centerOfMass`

### 面试追问

- 四足机器人为什么是 floating-base system？
- 接触力为什么通过 \(J_c^T\lambda\) 进入广义力？
- CRBA 与 RNEA 分别计算什么？
- 强化学习策略是否“绕开了动力学”？

## 5. 经典控制

学习顺序：

1. 关节 PD；
2. 重力补偿；
3. 关节阻抗；
4. 足端笛卡尔阻抗；
5. Whole-Body Control；
6. QP；
7. MPC；
8. 接触约束和摩擦锥。

关键理解：

- RL Actor 输出什么；
- 底层 PD 负责什么；
- WBC/MPC 和 RL 可以怎样组合；
- 为什么真机不能只把 ONNX 输出直接送给电机。

## 6. 仿真与接触

必须掌握：

- time step 与数值稳定性；
- decimation；
- contact model；
- friction；
- restitution；
- solver；
- sensor update；
- CPU/GPU data synchronization；
- body/site/geom/frame 的区别；
- 关节、足端和传感器索引。

项目案例：

足端速度异常不是策略严重打滑，而是数据同步和足端顺序问题。这是最重要的调试案例之一。

## 7. 状态估计

必须学习：

- IMU；
- encoder；
- contact detection；
- base orientation；
- base velocity estimation；
- complementary filter；
- EKF；
- time synchronization；
- sensor noise and bias。

与当前项目的联系：

Actor 当前没有直接读取 base linear velocity。真机部署需要思考策略如何从本体感知历史间接估计运动，或由状态估计器提供可部署速度估计。

## 8. 时序网络与高级结构

优先顺序：

1. observation history stacking；
2. GRU/LSTM；
3. Transformer；
4. Mixture of Experts；
5. Sparse MoE。

推荐项目实验：

- MLP Actor；
- history-stacked MLP；
- GRU Actor。

比较：

- 速度跟踪；
- 扰动恢复；
- 推理延迟；
- 参数量；
- ONNX 导出；
- 真机可部署性。

不应在当前 Stage G 与横向奖励同时修改网络结构。

## 9. C++、Python 与 Linux

### Python

- PyTorch tensor；
- dataclass/config；
- vectorized environment；
- logging；
- CSV/JSON；
- unit test；
- profiling。

### C++

- RAII；
- smart pointer；
- templates；
- STL；
- Eigen；
- concurrency；
- ONNX Runtime；
- Pinocchio。

### Linux/Git

- process；
- permissions；
- environment；
- grep/find；
- logs；
- branch/commit/diff；
- safe cleanup；
- reproducible environment。

## 10. Sim-to-Real

顺序：

1. PyTorch checkpoint 与 ONNX 输出一致性；
2. 观测顺序和归一化冻结；
3. 关节顺序、默认姿态和 action scale；
4. 控制频率、延迟和 jitter；
5. PD 参数和电机模型；
6. 噪声和参数随机化；
7. Sim2Sim；
8. 安全状态机；
9. 真机低风险站立；
10. 逐级解锁运动命令。

## 11. 每个 Task 的知识产物

每个任务结束至少写：

- 1 个核心公式；
- 1 条代码调用链；
- 1 个实验因果解释；
- 1 个失败模式；
- 3 个面试问题；
- 1 个“不能过度声称”的边界。
