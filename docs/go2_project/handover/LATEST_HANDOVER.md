# Unitree Go2 最新增量交接

## 1. 交接身份

- Handover ID：`HANDOVER-20260717-001`
- 对应状态：`STATE-001`
- 当前阶段：`Stage G0`
- 当前 Task ID：`TASK-G0-001`
- 算法基点：`ablation/go2-linear-weight1p1`
- 算法基点提交：`6ba35fe1757a83cc2e8e316f8530b15358f52253`

## 2. 已完成

- 环境和训练链路；
- 512 env 性能基准；
- Baseline 训练与归档；
- 确定性评测器；
- 足端指标校正；
- Baseline 全方向名义评测；
- Ablation A/B/C/D/E；
- Ablation E 全 43 checkpoint 双向扫描；
- 扫描 gate 语义修正；
- Ablation E 不可变归档；
- Stage F 横向漂移只读诊断；
- Stage F 独立横向奖励设计冻结；
- 统一项目推进协议初始文件生成。

## 3. 当前正式结论

Ablation E：

- 前进欠跟踪 3.512%，累计偏航绝对值 4.912°；
- 后退欠跟踪 5.701%，累计偏航绝对值 1.212°；
- 后退 world-frame 横向位移 0.100312 m；
- 严格门槛为 0.0679 m；
- 所有 43 checkpoint 均无 strict candidate。

因此 E 的关闭状态为：

`core_feasible_but_no_strict_candidate`

## 4. 当前冻结设计

下一轮拟新增：

- command-aware；
- body-frame lateral velocity tracking；
- training-only；
- `std=0.10`；
- `weight=-0.05`。

当前尚未：

- 创建 Stage G 实验分支；
- 修改源码；
- 启动 smoke；
- 启动正式训练；
- 评测新奖励。

## 5. 当前唯一任务

`TASK-G0-001：Stage G 实现计划与变更前只读审计`

输出物：

- read-only audit log；
- implementation plan；
- reviewed patch preview；
- mathematical test plan；
- audit report SHA。

## 6. 当前风险

1. 真实仓库分支或 commit 可能与文档记录不一致，必须先核验；
2. 未跟踪实验资产很多，不能用 `git clean`；
3. docs-only 协议提交与 algorithm base commit 必须分开记录；
4. 新横向奖励尺度可能过小或过早饱和，需要离线分布分析；
5. Stage F 不是严格因果证明；
6. 单 Seed 42 不能证明鲁棒性。

## 7. 下一任务通过条件

- no tracked source modification；
- no staged diff；
- no Stage G branch；
- no training；
- 插入锚点唯一；
- 导出链确认；
- patch preview 完成；
- 数学测试设计完成；
- 审计资产生成并校验 SHA。

## 8. 禁止事项

- 不直接落地 patch；
- 不创建 `ablation/go2-lateral-track-w0p05`；
- 不启动训练；
- 不删除实验资产；
- 不修改 Actor observation；
- 不修改 angular std 或共享线速度奖励；
- 不执行 `git add .`。
