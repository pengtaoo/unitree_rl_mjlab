# 运动控制算法工程师岗位映射

## 1. 岗位要求与当前项目证据

| 岗位能力 | 当前可展示证据 | 仍需补齐 |
|---|---|---|
| 机器人运动控制算法研究与实现 | Go2 PPO 训练、奖励消融、速度/偏航/横移耦合优化 | 传统控制、WBC/MPC |
| 运动学、动力学模型与仿真 | MuJoCo/Warp、12 关节动作、接触分析 | FK/IK、Pinocchio、浮动基动力学 |
| 算法问题定位 | CPU/GPU 同步、足端顺序、指标语义、seed 方差 | 真机时序、通信和状态估计 |
| 前沿技术预研 | PPO、asymmetric Actor-Critic、时序观测规划 | GRU/Transformer/S-MoE 实验 |
| C++ / Python / Linux | Python 训练评测；Linux/Git；其他项目有 C++ | Go2 C++ 推理和 Pinocchio |
| 仿真工具 | MuJoCo、MuJoCo Warp | Isaac Lab 最小实践 |
| 真机调试 | 当前无正式 Go2 真机闭环证据 | 安全状态机、低级接口、实机验证 |

## 2. 项目介绍的推荐结构

### 30 秒版本

“我基于 Unitree Go2 的 MuJoCo Warp 强化学习项目，建立了从 PPO 训练、固定条件评测、指标校正到单变量消融和模型归档的完整链路。项目重点不是让机器人简单走起来，而是解决前后速度跟踪、持续偏航和横向漂移之间的耦合。目前已经通过 A–E 消融把双向速度和偏航推进到核心可行域，下一步用独立横向速度奖励解决后退横移，同时补做多训练种子、鲁棒性和 Sim2Sim。”

### 3 分钟版本

1. 项目目标；
2. Baseline 主要缺陷；
3. 为什么建立确定性评测器；
4. 足端指标排错案例；
5. A–E 消融因果链；
6. 当前 Stage F/G；
7. 多种子和部署边界；
8. 自己学到的运动控制与工程方法。

## 3. 最重要的 STAR 案例

### 案例一：足端“严重打滑”指标排错

- Situation：评测显示接触期足端速度约 0.5 m/s，与画面不符。
- Task：确认是真实控制问题还是指标链路错误。
- Action：
  - 检查 CPU `MjData` 与 GPU Warp 实时状态；
  - 检查 contact；
  - 枚举足端数组排列；
  - 定位 ContactSensor 顺序与手动 site 顺序错配；
  - 修正并更名指标。
- Result：均值下降到约 0.02 m/s 的合理量级，避免围绕错误指标调奖励。
- 深层价值：展示数据可信性、后端理解和系统调试，而不是盲目调参。

### 案例二：速度和偏航的多目标折中

- Situation：Baseline 后退欠跟踪和偏航严重。
- Action：
  - A：扩大负向范围；
  - B：只提高负向采样概率；
  - C/D：调整 angular reward 敏感度；
  - E：提高线速度奖励权重。
- Result：识别到采样、角速度约束和线速度能力之间的耦合，并获得核心可行策略。
- 边界：单 seed 不能证明统计鲁棒性。

### 案例三：checkpoint 语义与选择偏差

- Situation：最终模型横向门槛失败，怀疑中间 checkpoint 更优。
- Action：扫描 43 个 checkpoint，并修正欠跟踪/超速语义。
- Result：确认无 strict candidate，避免只靠最终 checkpoint 或错误 gate 得出结论。
- 深层价值：模型选择、协议冻结和可复现性。

## 4. 高频基础问题

1. Actor 和 Critic 为什么观测不同？
2. PPO clipping 的作用是什么？
3. GAE 的 \(\lambda\) 控制什么？
4. RL 策略输出的是力矩还是关节位置？
5. body frame 和 world frame 有什么区别？
6. 为什么小 yaw-rate 偏差会产生大 heading 误差？
7. smoke 和正式训练有什么区别？
8. 为什么评测 seed 不能替代训练 seed？
9. 为什么 Viewer 不能替代定量评测？
10. 为什么 reward 更高不一定控制更好？

## 5. 深入追问

1. 为什么 `angular std=0.5` 会让纵向速度变保守？
2. Gaussian reward 的 std 如何影响梯度敏感区？
3. 为什么 world-frame `dy` 不适合直接作为唯一逐步奖励？
4. 为什么 command-aware 横向惩罚优于一律惩罚 `vy`？
5. Actor 不输入 base linear velocity，如何跟踪速度？
6. 什么时候应使用历史堆叠或 GRU？
7. 多奖励之间如何做尺度分析和 Pareto 分析？
8. checkpoint 扫描怎样产生 selection bias？
9. Warp GPU 仿真时为何 CPU `MjData` 可能过期？
10. Sim2Real 中最危险的不一致是什么？

## 6. 机器人学补课后的追问

1. 写出浮动基机器人动力学方程。
2. 接触力如何进入广义动力学？
3. FK、Jacobian 和 IK 的关系是什么？
4. Pinocchio 的 CRBA 和 RNEA 各自做什么？
5. 足端笛卡尔阻抗控制如何转换为关节力矩？
6. WBC、MPC 与 RL 各自适合解决什么问题？
7. 摩擦锥约束在 QP 中如何表达？
8. 四足机器人为什么需要状态估计器？

## 7. 不得夸大的内容

面试时必须如实说明：

- 当前主要是仿真项目；
- 暂无完整 Go2 真机闭环调试证据；
- 名义评测通过不等于鲁棒性；
- Stage F 是诊断性推断；
- Stage G 尚未验证新奖励；
- 单 Seed 42 结果不等于统计显著；
- `foot_site_speed_contact` 不是严格真实滑移；
- ONNX 导出完成不等于部署完成。

诚实说明边界通常比夸大经验更可信。
