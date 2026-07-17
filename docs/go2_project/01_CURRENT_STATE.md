# Unitree Go2 项目当前状态

> 本文件是新对话、Codex 执行和阶段交接的第一事实入口。
> 每次工作结束必须更新。
> 本文件只保留当前事实，不写完整历史。

## 0. 元数据

* 最后更新时间：`2026-07-18`
* 状态版本：`STATE-003`
* 仓库：`/home/pengtao/robotics/repos/unitree_rl_mjlab`
* 任务：`Unitree-Go2-Flat`
* 算法基点分支：`ablation/go2-linear-weight1p1`
* 算法基点提交：`6ba35fe1757a83cc2e8e316f8530b15358f52253`
* 独立横向奖励初始实现提交：`4319c39f1f06b302d9d92debbe4412afe41fffa3`
* 当前实验分支：`ablation/go2-lateral-track-std0p15-w0p05`
* 当前实验提交：`__STD0P15_COMMIT__`
* 协议文档提交：`d92ff751ee46591d4e5b485aefd3a35aae700f8c`
* 上一关闭任务：`TASK-G6-001`
* 上一任务状态：`PASSED`
* 当前阶段：`Stage G7`
* 当前唯一任务：`TASK-G7-001`
* 当前状态：`ACTIVE`

## 1. 当前正式结论

Stage G 已实现并验证独立横向速度跟踪代价：

* command-aware；
* body-frame `vy`；
* training-only；
* 不修改 Actor/Critic observation；
* 不修改网络维度、动作、PD、PPO 和命令分布；
* 保持 Ablation E 的共享线速度奖励权重 `1.1` 和 angular std `0.6`。

已完成四组严格单变量实验：

| 实验 | 配置                       | 最终 checkpoint 关键结果                                                      | checkpoint 扫描       | 结论                      |
| -- | ------------------------ | ----------------------------------------------------------------------- | ------------------- | ----------------------- |
| G1 | `std=0.10, weight=-0.05` | F欠跟踪 `15.447%`；F偏航 `4.598°`；B欠跟踪 `2.338%`；B偏航 `6.087°`；B横移 `0.018567 m` | 全 43 checkpoint     | 无 strict candidate      |
| G2 | `std=0.10, weight=-0.03` | F欠跟踪 `8.432%`；F偏航 `4.945°`；B欠跟踪 `16.978%`；B偏航 `2.802°`；B横移 `0.578984 m` | 全 43 checkpoint     | 权重过弱，无 strict candidate |
| G3 | `std=0.10, weight=-0.04` | F欠跟踪 `10.120%`；F偏航 `9.969°`；B欠跟踪 `7.738%`；B偏航 `6.459°`；B横移 `0.015231 m` | 全 43 checkpoint     | 无 strict candidate      |
| G4 | `std=0.15, weight=-0.05` | F欠跟踪 `18.396%`；F偏航 `6.773°`；B欠跟踪 `5.126%`；B偏航 `9.821°`；B横移 `0.253100 m` | 最终模型及 iter 900–1025 | std 过软，后期无 candidate    |

Stage G 奖励参数族的正式关闭状态：

`lateral_velocity_penalty_effective_in_some_checkpoints_but_no_strict_candidate`

当前不继续执行 `weight/std` 网格搜索，也不启动 Seed 43。

## 2. 关键实验身份

### G1：`std=0.10, weight=-0.05`

* Branch：`ablation/go2-lateral-track-w0p05`
* Commit：`4319c39f1f06b302d9d92debbe4412afe41fffa3`
* Training：512 envs、Seed 42、1048 iterations、save interval 25、from scratch
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p05_env512_iter1048_seed42_20260718_021940`
* Final model SHA-256：`97512789efa43baadc28c34dd23c5e5c9ac2928c1cb6b254a43c0e666a8d8a3e`
* Final policy SHA-256：`0b7061b8a87e36f7ab6d92e11c7fb11ec112d89401b1645fc55a0fbf04da237a`

### G2：`std=0.10, weight=-0.03`

* Branch：`ablation/go2-lateral-track-w0p03`
* Commit：`__W0P03_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p03_env512_iter1048_seed42_20260718_042848`

### G3：`std=0.10, weight=-0.04`

* Branch：`ablation/go2-lateral-track-w0p04`
* Commit：`__W0P04_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p04_env512_iter1048_seed42_20260718_053429`

### G4：`std=0.15, weight=-0.05`

* Branch：`ablation/go2-lateral-track-std0p15-w0p05`
* Commit：`__STD0P15_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_std0p15_w0p05_env512_iter1048_seed42_20260718_061802`

固定评测器：

* `scripts/evaluate.py`
* SHA-256：`1c991ce5c301c268ba6ca878b4e927375194a6827267e35d9802ee14ea0ec81d`

## 3. 已确认事实

1. 独立横向奖励函数的数学、shape、CUDA device、对称、单调和有界检查通过。
2. 四组正式训练均 `train_exit=0`，完成 `1047/1048`。
3. 四组 smoke 均完成 `19/20`，无 fatal error。
4. 所有执行的 Key-3 评测均无跌倒和非法接触。
5. `w0p05`、`w0p03`、`w0p04` 的 43 个 checkpoint 均无 strict candidate。
6. `std0p15-w0p05` 最终模型及 iter 900–1025 均无 candidate。
7. `w0p05/model_1047` 显著降低双向横移，但前进速度欠跟踪超限。
8. `w0p04/model_1025` 最接近 strict 门槛，但仍有三个轻微超限项。
9. `std=0.15` 后期 checkpoint 全部存在前进横移风险。

## 4. 分析推断

世界坐标横向速度满足近似运动学关系：

[
\dot y_w=v_x^b\sin\psi+v_y^b\cos\psi
]

因此：

* body-frame `vy` 偏差会贡献横移；
* 持续 heading/yaw 偏差也会通过前进或后退速度积累横移；
* 只惩罚 `vy` 不能稳定保证 world-frame 横移受控；
* 当前结果支持转向检查偏航耦合，但尚不构成严格因果证明。

## 5. 尚未验证内容

* 现有 angular tracking reward 的函数、权重、std 和实际训练注册语义；
* Play 和 Train 的 angular reward 是否完全一致；
* reset 时初始 yaw 是否随机化；
* 绝对 heading penalty 是否与随机 yaw 冲突；
* command-aware yaw-rate penalty 是否是下一最佳单变量；
* 多训练种子稳定性；
* Sim2Sim 和真机性能。

## 6. 当前唯一任务

### `TASK-G7-001：横移—偏航耦合与现有角速度奖励/重置语义只读审计`

目的：

在新增任何奖励或启动训练前，确认：

1. 当前 angular tracking reward 的函数实现、配置来源、权重和 std；
2. Train/Play 的注册差异；
3. yaw command、实际 body-frame yaw rate 和 heading 的调用链；
4. reset 时根姿态和初始 yaw 的随机化范围；
5. world-frame 横移中 `vy` 与 heading 耦合的可观测证据；
6. 下一轮应选择 yaw-rate penalty、heading-relative penalty，还是不修改奖励。

允许执行：

* Git 身份和 tracked/staged 状态检查；
* 只读检查 `rewards.py`、`env_cfgs.py`、command 配置和 reset 配置；
* 读取已经生成的 Key-3 `summary.json` 和必要 `steps.csv`；
* 计算只读运动学代理；
* 输出审计结论、下一单变量设计建议和证据路径。

## 7. TASK-G7-001 通过条件

必须同时满足：

* `source_modified=false`
* `training_executed=false`
* `tracked_source_diff_empty=true`
* `staged_diff_empty=true`
* angular reward 实现和运行时配置已确认；
* Train/Play 差异已确认；
* 初始 yaw/reset 语义已确认；
* 不再将 body-frame `vy` 与 world-frame 横移视为等价指标；
* 下一单变量设计已明确，或明确决定暂不新增奖励；
* 审计日志和 SHA-256 已生成。

## 8. 当前禁止事项

TASK-G7-001 关闭前禁止：

* 修改 `rewards.py`、`env_cfgs.py` 或 reset 配置；
* 新建下一实验分支；
* 启动 smoke 或正式训练；
* 同时修改 lateral 和 angular 奖励；
* 直接增加绝对 heading penalty；
* 继续扫描 `weight=-0.045` 等中间权重；
* 对 `std0p15-w0p05` 执行无依据的全 checkpoint 扫描；
* 启动 Seed 43；
* 删除训练、评测、归档或未跟踪资产；
* 执行 `git clean`、`git reset --hard`、`git add .`。

## 9. 必须保留的资产

归档：

* `/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p05_env512_iter1048_seed42_20260718_021940`
* `/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p03_env512_iter1048_seed42_20260718_042848`
* `/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p04_env512_iter1048_seed42_20260718_053429`
* `/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_std0p15_w0p05_env512_iter1048_seed42_20260718_061802`

评测根目录：

* `evaluation/go2_lateral_track_w0p05/`
* `evaluation/go2_lateral_track_w0p03/`
* `evaluation/go2_lateral_track_w0p04/`
* `evaluation/go2_lateral_track_std0p15_w0p05/`

未跟踪但必须保留：

* `bench_logs/`
* `evaluation/`
* `docs/go2_project/10_CROSS_CHAT_SOP.md`
* `docs/go2_project/tools/sync_new_chat_context.sh`
* `go2_eval_api_probe.txt`
* `go2_eval_core_probe.txt`
* `scripts/evaluate_v01_smoke.py`
* `scripts/evaluate_v02_before_sensor_order_fix.py`
* `scripts/evaluate_v02_before_site_fix.py`

工作区验收只要求：

* tracked source 无未授权修改；
* staged diff 为空；
* 已识别的未跟踪实验资产保持原样。

