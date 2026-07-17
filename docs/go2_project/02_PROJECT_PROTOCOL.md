# Unitree Go2 项目统一推进协议

> 协议版本：`PROTOCOL-1.0`
> 适用范围：ChatGPT、Codex、人工终端操作、训练、评测、文档和面试准备。

## 1. 唯一事实来源

信息冲突时按以下优先级处理：

1. 当前仓库的真实 Git 输出、文件内容和资产 SHA；
2. `01_CURRENT_STATE.md`；
3. `handover/LATEST_HANDOVER.md`；
4. `03_EXPERIMENT_LEDGER.csv`；
5. `04_DECISION_LOG.md`；
6. 已归档的实验日志、manifest、CSV/JSON；
7. 阶段 Word/PDF 报告；
8. 聊天记录和人的记忆。

聊天内容不得覆盖仓库事实。

## 2. 一次对话一个原子任务

每次对话必须只处理一个 Task ID，例如：

- `TASK-G0-001`：实现前只读审计；
- `TASK-G1-001`：创建实验分支；
- `TASK-G1-002`：实现奖励函数；
- `TASK-G2-001`：数学与 shape 测试；
- `TASK-G3-001`：20-iteration smoke；
- `TASK-G4-001`：Seed 42 正式训练；
- `TASK-G5-001`：Key-3 评测。

不得在同一原子任务中同时完成源码修改、正式训练、全 checkpoint 扫描、理论长文和面试总结。

## 3. 每次对话开始协议

### 3.1 必读文件

- `00_PROJECT_CHARTER.md`
- `01_CURRENT_STATE.md`
- `02_PROJECT_PROTOCOL.md`
- `handover/LATEST_HANDOVER.md`

### 3.2 必做核验

```bash
git branch --show-current
git rev-parse HEAD
git status --short
git diff --cached --name-status
git diff --name-status
git log --oneline --decorate -5
```

### 3.3 开始前必须明确

- 当前 Task ID；
- 任务目的；
- 允许修改范围；
- 禁止事项；
- 通过条件；
- 执行目录；
- 删除风险；
- 失败时需回传的日志。

## 4. 命令输出规范

每组命令必须附带：

- **执行目录**
- **是否修改文件**
- **删除风险**
- **预期结果**
- **失败回传内容**

高风险命令必须单独执行并获得人工确认。包括但不限于：

- `rm -rf`
- `git clean`
- `git reset --hard`
- 覆盖复制
- 强制 push
- 大规模自动替换
- 删除训练目录或归档目录

本项目默认禁止 `git add .`，必须使用精确路径。

## 5. Git 与实验分支协议

### 5.1 分支类型

- `study/...`：学习、工具或通用评测开发；
- `ablation/...`：单变量消融；
- `project/...`：协议、项目管理和文档；
- `fix/...`：明确缺陷修复；
- `analysis/...`：只读分析工具或报告。

### 5.2 每个实验必须记录两个基点

- `algorithm_base_commit`：真正决定训练行为的算法基点；
- `repo_head_at_training`：训练时仓库 HEAD，可能包含 docs-only 提交。

docs-only 提交不会改变算法行为，但必须明确记录，避免 SHA 语义混乱。

### 5.3 提交前检查

```bash
git diff --check
git diff --cached --check
git diff --cached --stat
git status --short
```

实验提交只能包含计划文件。发现额外文件立即停止。

## 6. 单变量消融协议

每个正式实验必须在 `templates/EXPERIMENT_PLAN_TEMPLATE.md` 中写明：

- 研究问题；
- 假设；
- 唯一变量；
- 控制变量；
- 父提交；
- 训练配置；
- 评测协议；
- 验收门槛；
- 停止条件；
- 可能混杂因素；
- 预期的正结果、负结果和不可解释结果。

同时改变多个变量的实验不得称为严格消融。

## 7. Smoke 与正式训练协议

### Smoke

目的：

- 语法和导入；
- 配置注入；
- GPU 环境创建；
- rollout 和 PPO update；
- checkpoint/ONNX 生成；
- NaN/Inf/OOM 检查。

Smoke 不允许：

- 用于性能结论；
- 作为正式候选；
- 作为正式训练 resume 来源。

### Formal

当前标准：

- 512 environments；
- 固定训练 seed；
- 1048 iterations；
- from scratch；
- save interval 25；
- 训练前固定 commit；
- 训练后先归档再评测。

## 8. 评测协议

固定名义 Key-3：

1. 站立 `(0,0,0)`；
2. 前进 `(+0.3,0,0)`；
3. 后退 `(-0.3,0,0)`。

固定条件：

- 单环境；
- deterministic Actor；
- randomization off；
- 10 s；
- 2–10 s 稳态；
- 同一 `scripts/evaluate.py` SHA；
- 同一 reset 逻辑；
- 同一指标定义。

Key-3 未通过时，不进入完整场景和真机阶段。

## 9. 指标可信性协议

任何异常指标必须优先检查：

1. 数据源是否实时；
2. CPU/GPU 后端是否同步；
3. 坐标系是否正确；
4. 数组/关节/足端顺序是否正确；
5. 单位是否正确；
6. 稳态窗口是否正确；
7. reset 是否一致；
8. 指标名称是否过度解释。

只有指标链路确认后，才能把异常归因于策略。

## 10. Checkpoint 扫描协议

- 扫描不是默认步骤；
- 最终模型接近门槛或训练行为非单调时才执行；
- 扫描规则必须在看结果前冻结；
- 负欠跟踪不自动视为更好，必须检查方向、overspeed、MAE、RMSE 和响应；
- 扫描得到的候选需要补测站立和安全指标；
- 大规模扫描会引入模型选择偏差，最终候选必须在冻结测试集上复核。

## 11. 训练种子协议

- 评测 seed 不能替代训练 seed；
- 单 seed 用于快速研发；
- 严格候选出现后至少运行 3 个训练 seed；
- 所有配置使用相同 seed 集合；
- 报告均值、标准差、最好值、最差值和失败数；
- 不得只展示最优 seed。

## 12. 资产归档协议

每个正式实验至少保存：

- branch、commit、parent；
- runtime env/agent config；
- 完整训练命令；
- seed；
- checkpoint；
- ONNX；
- TensorBoard event；
- stdout/stderr 日志；
- evaluator 副本及 SHA；
- source patch；
- 评测 CSV/JSON；
- manifest；
- `SHA256SUMS.txt`；
- README 结论。

Baseline 和正式归档目录只读，不在其中续训或覆盖写入。

## 13. 技术学习协议：六层理解

每个重要任务必须从六层整理：

1. **控制问题**：对象、命令、观测、动作、约束；
2. **数学原理**：公式、变量、假设和适用边界；
3. **代码实现**：文件、调用链、shape、device；
4. **实验设计**：变量、对照、门槛、混杂因素；
5. **调试分析**：故障分类、证据链、排除过程；
6. **面试表达**：基础追问、深入追问、工程追问。

## 14. Definition of Done

一个任务只有满足以下内容才能关闭：

- 目标完成或明确失败；
- Git 和文件身份已核验；
- 必要测试通过；
- 产物路径和 SHA 已记录；
- 失败和异常已解释；
- 正式决策已写入日志；
- 面试知识点已补充；
- `01_CURRENT_STATE.md` 已更新；
- `LATEST_HANDOVER.md` 已更新。

“代码能运行”不等于任务完成。

## 15. 对话结束协议

每次结束只生成增量交接，包含：

- 本次 Task ID；
- 已完成；
- 未完成；
- 新证据；
- 新问题；
- 正式决策；
- 当前 Git 状态；
- 下一唯一任务；
- 通过条件；
- 禁止事项。

只有达到以下里程碑时才生成完整 Word/PDF：

- 新 Baseline 冻结；
- 一个阶段性算法结论正式关闭；
- 完整多种子评测完成；
- 鲁棒性阶段完成；
- Sim2Sim/部署阶段完成；
- 面试项目最终整理。

## 16. ChatGPT、Codex 与用户分工

### ChatGPT

- 制定任务卡；
- 检查科学性和因果边界；
- 解释数学、控制和算法；
- 审核结果；
- 生成增量交接和面试问答。

### Codex

- 在真实仓库中执行只读审计、源码修改、测试和日志采集；
- 严格服从 Task ID 和允许范围；
- 不自行扩大任务；
- 不自行启动长训练或危险操作。

### 用户

- 决定是否执行长训练、高风险命令和真机操作；
- 提供真实终端输出；
- 确认实验门槛和正式决策；
- 保管模型与实验资产。
