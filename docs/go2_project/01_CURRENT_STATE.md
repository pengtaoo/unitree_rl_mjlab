# Unitree Go2 项目当前状态

> 本文件是新对话、Codex 执行和阶段交接的第一事实入口。
> 每次工作结束必须更新。
> 本文件只保留当前事实，不写完整历史。

## 0. 元数据

- 最后更新时间：`2026-07-17`
- 状态版本：`STATE-002`
- 仓库：`/home/pengtao/robotics/repos/unitree_rl_mjlab`
- 任务：`Unitree-Go2-Flat`
- 算法基点分支（待真实仓库核验）：`ablation/go2-linear-weight1p1`
- 算法基点提交：`6ba35fe1757a83cc2e8e316f8530b15358f52253`
- 协议文档分支：`project/go2-project-protocol`
- 协议文档提交：`d92ff751ee46591d4e5b485aefd3a35aae700f8c`
- 当前阶段：`Stage G0`
- 当前唯一任务：`TASK-G0-001`
- 当前状态：`READY_FOR_READ_ONLY_AUDIT`

## 1. 当前正式结论

Ablation E 保留 50/50 正负纵向命令采样和 `angular std=0.6`，只将训练期共享线速度奖励权重从 `1.0` 提高到 `1.1`。

正式身份：

- Branch：`ablation/go2-linear-weight1p1`
- Commit：`6ba35fe1757a83cc2e8e316f8530b15358f52253`
- Training：512 envs、Seed 42、1048 iterations、save interval 25、from scratch
- Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_linear_weight1p1_env512_iter1048_seed42_20260716_204508`

最终模型关键结果：

| 场景 | 稳态纵向速度 | 欠跟踪 | 累计偏航 | world-frame 横向/净位移 | 结论 |
|---|---:|---:|---:|---:|---|
| 站立 | -0.0000435 m/s | — | -1.255° | 净位移 0.002644 m | 通过 |
| 前进 +0.3 | +0.289464 m/s | 3.512% | -4.912° | -0.184619 m | 核心与横向通过 |
| 后退 -0.3 | -0.282898 m/s | 5.701% | -1.212° | +0.100312 m | 核心通过，strict 横向失败 |

Ablation E 的 43 个 checkpoint 已完成双向扫描。`original/balanced` 候选包括 iter 1000 和 1047，但 `strict candidate` 为空。

正式关闭状态：

`core_feasible_but_no_strict_candidate`

## 2. Stage F 已冻结结论

Stage F 只读诊断认为：后退 world-frame 横向位移主要由稳定的 body-frame 横向速度偏差贡献；持续偏航也会贡献横移，但不是当前唯一或主要可控因素。

下一轮冻结设计：

- 新增独立横向速度跟踪惩罚；
- 使用 body-frame `vy`；
- command-aware；
- training-only；
- 初始 `std=0.10`；
- 初始 `weight=-0.05`；
- 不继续修改共享纵向奖励权重；
- 不继续修改 angular std；
- 不修改 Actor observation；
- 不改变网络维度和部署接口。

注意：这是一项待验证实验假设，不是已证明的唯一因果解释。

## 3. 当前唯一任务

### `TASK-G0-001：Stage G 实现计划与变更前只读审计`

目的：在任何源码修改前，确认奖励函数导出链、配置导入、唯一插入锚点、预期 diff、数学性质和测试计划。

允许执行：

1. 核验 Git 分支、commit、tracked diff 和 staged diff；
2. 核验 Stage F 报告、决策文件和 SHA；
3. 只读检查 `src/tasks/velocity/mdp/__init__.py`；
4. 只读检查 `src/tasks/velocity/mdp/rewards.py`；
5. 只读检查 `src/tasks/velocity/config/go2/env_cfgs.py`；
6. 确认 `RewardTermCfg` 的正确导入来源；
7. 确认新函数和新配置的唯一插入锚点；
8. 生成 patch preview，但不写入源码；
9. 设计纯数学、shape、device、对称、单调和有界测试；
10. 生成 Stage G implementation plan 和只读审计日志。

## 4. TASK-G0-001 通过条件

必须同时满足：

- `source_modified=false`
- `new_stage_g_branch_created=false`
- `training_executed=false`
- `tracked_source_diff_empty=true`
- `staged_diff_empty=true`
- 奖励函数导出路径已确认；
- 两个计划修改文件已确认；
- 插入锚点唯一；
- patch preview 已审核；
- 数学测试设计完整；
- 审计报告和 SHA 已生成。

## 5. 当前禁止事项

在 TASK-G0-001 关闭前禁止：

- 创建 `ablation/go2-lateral-track-w0p05`；
- 修改任何 tracked source；
- 执行自动写回脚本；
- 启动 smoke 或正式训练；
- 从 smoke checkpoint resume；
- 修改 Actor/Critic observation；
- 修改 action scale、PD 参数、PPO 参数或命令分布；
- 修改 `angular std` 或共享 `track_linear_velocity` 权重；
- 执行 `git clean`；
- 删除 `bench_logs/`、`evaluation/` 和临时探测脚本；
- 执行 `git add .`。

## 6. 关键固定身份

- Ablation E model_1047 SHA-256：`1b30372f756b54ceb91e5554523c4c20a40b7ca76642f1e00c00aff18a6a366a`
- 正式 `scripts/evaluate.py` SHA-256：`1c991ce5c301c268ba6ca878b4e927375194a6827267e35d9802ee14ea0ec81d`
- Stage F 最终设计报告 SHA-256：`41f37ee6f27cea116c952b1c876d1becab846b886388bd7e1561fe0a015de081`
- Stage F 冻结决策 SHA-256：`b7a9fe7d89882f015155ff35fe6456181a942118e2f7eb75a957875da9d9c1f2`

## 7. 必须保留的未跟踪资产

以下内容不得因为“工作区不干净”而删除：

- `bench_logs/`
- `evaluation/`
- `go2_eval_api_probe.txt`
- `go2_eval_core_probe.txt`
- `scripts/evaluate_v01_smoke.py`
- `scripts/evaluate_v02_before_sensor_order_fix.py`
- `scripts/evaluate_v02_before_site_fix.py`

工作区验收只要求：

- 已跟踪源码无未授权修改；
- 暂存区为空；
- 未跟踪实验资产已识别且保留。

## 8. 开始下一次工作前的核验命令

```bash
cd /home/pengtao/robotics/repos/unitree_rl_mjlab

echo '===== branch / commit ====='
git branch --show-current
git rev-parse HEAD

echo '===== status ====='
git status --short

echo '===== staged diff ====='
git diff --cached --name-status

echo '===== tracked unstaged diff ====='
git diff --name-status

echo '===== evaluator SHA ====='
sha256sum scripts/evaluate.py
```

执行后把完整输出保存到本轮审计日志。

## 9. 本次任务关闭后如何更新本文件

TASK-G0-001 通过后：

- 当前阶段改为 `Stage G1`；
- 当前唯一任务改为 `TASK-G1-001：创建实验分支并应用 reviewed patch`；
- 写入 G0 审计报告路径和 SHA；
- 不得直接跳到正式训练；
- 更新 `handover/LATEST_HANDOVER.md`。
