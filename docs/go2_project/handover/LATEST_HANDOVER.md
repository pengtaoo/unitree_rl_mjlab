# Unitree Go2 最新增量交接

## 1. 交接身份

* Handover ID：`HANDOVER-20260718-001`
* 对应状态：`STATE-003`
* 上一关闭阶段：`Stage G6`
* 上一关闭 Task ID：`TASK-G6-001`
* 上一任务状态：`PASSED`
* 当前阶段：`Stage G7`
* 当前 Task ID：`TASK-G7-001`
* 当前任务状态：`ACTIVE`
* 仓库：`/home/pengtao/robotics/repos/unitree_rl_mjlab`
* 当前实验分支：`ablation/go2-lateral-track-std0p15-w0p05`
* 当前实验提交：`__STD0P15_COMMIT__`

## 2. 本轮实际完成

本轮完成了 Stage G 独立横向速度奖励从实现到实验关闭的完整链路：

1. 在 `src/tasks/velocity/mdp/rewards.py` 中实现 command-aware、body-frame `vy` 横向速度误差代价；
2. 在 Go2 Flat 训练配置中以 training-only 方式注册；
3. 完成纯数学、shape、CUDA device、对称性、单调性和有界性检查；
4. 完成初始 `std=0.10, weight=-0.05` 的 smoke、正式训练、归档、Key-3 和全 43 checkpoint 扫描；
5. 完成 `weight=-0.03` 的 smoke、正式训练、归档、Key-3 和全 43 checkpoint 扫描；
6. 完成 `weight=-0.04` 的 smoke、正式训练、归档、Key-3 和全 43 checkpoint 扫描；
7. 完成 `std=0.15, weight=-0.05` 的 smoke、正式训练、归档、Key-3 和后期 checkpoint 扫描；
8. 四组实验均未产生 strict candidate；
9. 根据停止规则关闭 lateral reward 的 `weight/std` 参数族搜索；
10. 确定下一任务转为偏航耦合和现有角速度奖励的只读审计。

## 3. 已确认事实

### G1：`std=0.10, weight=-0.05`

* Branch：`ablation/go2-lateral-track-w0p05`
* Commit：`4319c39f1f06b302d9d92debbe4412afe41fffa3`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p05_env512_iter1048_seed42_20260718_021940`
* 最终模型：

  * 站立净位移 `0.012218 m`
  * 前进欠跟踪 `15.447%`
  * 前进偏航 `4.598°`
  * 前进横移绝对值 `0.023180 m`
  * 后退欠跟踪 `2.338%`
  * 后退偏航 `6.087°`
  * 后退横移绝对值 `0.018567 m`
* 全 43 checkpoint 无 strict candidate。
* 最接近模型：`model_1047`，只因前进欠跟踪超限失败。

### G2：`std=0.10, weight=-0.03`

* Branch：`ablation/go2-lateral-track-w0p03`
* Commit：`__W0P03_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p03_env512_iter1048_seed42_20260718_042848`
* 最终模型：

  * 站立净位移 `0.025353 m`
  * 前进欠跟踪 `8.432%`
  * 前进偏航 `4.945°`
  * 前进横移绝对值 `0.337111 m`
  * 后退欠跟踪 `16.978%`
  * 后退偏航 `2.802°`
  * 后退横移绝对值 `0.578984 m`
* 全 43 checkpoint 无 strict candidate。
* 权重偏弱，无法稳定压制横移。

### G3：`std=0.10, weight=-0.04`

* Branch：`ablation/go2-lateral-track-w0p04`
* Commit：`__W0P04_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_w0p04_env512_iter1048_seed42_20260718_053429`
* 最终模型：

  * 站立净位移 `0.017874 m`
  * 前进欠跟踪 `10.120%`
  * 前进偏航 `9.969°`
  * 前进横移绝对值 `0.688963 m`
  * 后退欠跟踪 `7.738%`
  * 后退偏航 `6.459°`
  * 后退横移绝对值 `0.015231 m`
* 全 43 checkpoint 无 strict candidate。
* 最接近模型为 `model_1025`：

  * 前进欠跟踪 `14.136%`
  * 前进偏航 `3.021°`
  * 前进横移 `0.0535 m`
  * 后退欠跟踪 `15.630%`
  * 后退偏航 `2.578°`
  * 后退横移 `0.0705 m`
* 仍有三个轻微超限项。

### G4：`std=0.15, weight=-0.05`

* Branch：`ablation/go2-lateral-track-std0p15-w0p05`
* Commit：`__STD0P15_COMMIT__`
* Archive：`/home/pengtao/robotics/experiments/go2_ablations/ablation_lateral_track_std0p15_w0p05_env512_iter1048_seed42_20260718_061802`
* 最终模型：

  * 站立净位移 `0.014831 m`
  * 前进欠跟踪 `18.396%`
  * 前进偏航 `6.773°`
  * 前进横移绝对值 `0.525908 m`
  * 后退欠跟踪 `5.126%`
  * 后退偏航 `9.821°`
  * 后退横移绝对值 `0.253100 m`
* iter 900–1025 均无 candidate。
* 所有后期 checkpoint 均存在前进横移风险。
* 根据停止规则未执行早期 checkpoint 全量扫描。

所有已运行 Key-3 场景：

* `fell_over_rate=0`
* `illegal_contact_rate=0`
* 评测退出码均为 `0`

## 4. 分析推断

世界坐标横向运动近似满足：

[
\dot y_w=v_x^b\sin\psi+v_y^b\cos\psi
]

当前结果说明：

1. body-frame `vy` 偏差确实是横移来源之一；
2. 独立 `vy` 代价能够在部分 checkpoint 显著降低横移；
3. 但 world-frame 横移还受到 heading/yaw 的持续耦合；
4. 只扫描 lateral reward 的 `weight/std` 无法稳定得到 strict candidate；
5. 下一步应审计现有 angular reward、yaw command 和 reset 语义。

以上属于基于实验和运动学关系的分析推断，不是严格动力学因果证明。

## 5. 尚未验证

* 当前 angular reward 的完整函数调用链和运行时参数；
* Train/Play 的 angular reward 是否存在差异；
* reset 时初始 yaw 的随机化范围；
* heading-relative penalty 是否可定义且不破坏随机初始姿态；
* command-aware yaw-rate penalty 是否应成为下一单变量；
* 多训练种子鲁棒性；
* Sim2Sim 和真机表现；
* `std0p15-w0p05` 早期 checkpoint 是否存在偶然候选。

## 6. 正式决策

1. 关闭 `weight=-0.03/-0.04/-0.05` 与 `std=0.10/0.15` 的 lateral reward 参数搜索。
2. 不测试 `weight=-0.045` 等插值参数。
3. 不启动 Seed 43。
4. 不立即新增 heading 或 yaw-rate reward。
5. 下一步先执行只读角速度奖励和 reset 语义审计。
6. 不把 body-frame `vy` 跟踪等同于 world-frame 横移控制。

Stage G 参数族关闭状态：

`lateral_velocity_penalty_effective_in_some_checkpoints_but_no_strict_candidate`

## 7. 当前 Git 状态

预期当前分支：

`ablation/go2-lateral-track-std0p15-w0p05`

当前实验提交：

`__STD0P15_COMMIT__`

已确认的未跟踪资产：

* `bench_logs/`
* `evaluation/`
* `docs/go2_project/10_CROSS_CHAT_SOP.md`
* `docs/go2_project/tools/sync_new_chat_context.sh`
* `go2_eval_api_probe.txt`
* `go2_eval_core_probe.txt`
* `scripts/evaluate_v01_smoke.py`
* `scripts/evaluate_v02_before_sensor_order_fix.py`
* `scripts/evaluate_v02_before_site_fix.py`

这些资产必须保留，不得使用 `git clean`。

## 8. 当前唯一任务

### `TASK-G7-001：横移—偏航耦合与现有角速度奖励/重置语义只读审计`

本任务只允许：

* 核验当前 branch、commit、tracked diff 和 staged diff；
* 只读检查 angular tracking reward；
* 只读检查 Go2 Train/Play 奖励配置；
* 只读检查 yaw command 和 root pose reset；
* 使用已有评测资产计算运动学代理；
* 输出审计结论和下一单变量设计。

## 9. 通过条件

* `source_modified=false`
* `training_executed=false`
* `tracked_source_diff_empty=true`
* `staged_diff_empty=true`
* angular reward 的函数、权重、std 和 Train/Play 语义确认；
* reset yaw 随机化语义确认；
* yaw-rate 与 heading 两种设计的适用性确认；
* 下一唯一实验变量明确，或明确决定暂停奖励修改；
* 审计日志和 SHA-256 生成。

## 10. 禁止事项

* 不修改源码；
* 不创建新实验分支；
* 不启动 smoke 或正式训练；
* 不继续扫描 lateral reward 数值；
* 不测试 `weight=-0.045`；
* 不直接增加绝对 heading penalty；
* 不同时修改 lateral 和 angular reward；
* 不启动 Seed 43；
* 不重复审计已确认且无异常的训练归档；
* 不删除任何未跟踪实验资产；
* 不执行 `git clean`、`git reset --hard`、`git add .`。

## 11. 下一对话开始位置

下一对话首先：

1. 读取五个项目上下文文件；
2. 复述 `TASK-G7-001` 的目的、允许范围、禁止事项和通过条件；
3. 执行一次只读 Git 身份检查；
4. 只检查当前 angular reward、command 和 reset 调用链；
5. 不重复本轮训练、Key-3 或 checkpoint 扫描。

