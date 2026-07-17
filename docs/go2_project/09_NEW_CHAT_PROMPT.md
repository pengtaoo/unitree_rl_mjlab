# 新对话固定开场提示词

## 版本 A：普通 ChatGPT 对话

请将以下内容复制到新对话，并上传或粘贴四个文件：

- `00_PROJECT_CHARTER.md`
- `01_CURRENT_STATE.md`
- `02_PROJECT_PROTOCOL.md`
- `handover/LATEST_HANDOVER.md`

---

这是 Unitree Go2 强化学习运动控制项目的延续。

请把我提供的以下文件作为本次工作的事实基础：

1. `00_PROJECT_CHARTER.md`
2. `01_CURRENT_STATE.md`
3. `02_PROJECT_PROTOCOL.md`
4. `handover/LATEST_HANDOVER.md`

执行规则：

1. 本次只处理 `01_CURRENT_STATE.md` 中的“当前唯一任务”。
2. 先复述当前 Task ID、目的、允许范围、禁止事项和通过条件。
3. 不自行扩大任务范围，不提前进入下一阶段。
4. 所有命令必须注明执行目录、是否改文件、删除风险、预期结果和失败回传内容。
5. 一次只给我一组相关步骤，等待我回传输出后再继续。
6. 不把 smoke 结果用于性能结论。
7. 不同时修改多个实验变量。
8. 技术解释必须包含数学原理、代码调用链、实验理由和面试追问。
9. 若文件内容与真实 Git 输出冲突，以真实 Git 输出为准，并先更新 `01_CURRENT_STATE.md`。
10. 本次结束时只生成增量交接，不重新写完整项目总结。

先不要给命令。先告诉我你理解的当前 Task ID 和本次边界。

---

## 版本 B：Codex 执行提示词

你正在真实仓库中执行 Unitree Go2 项目任务。

先读取：

- `docs/go2_project/00_PROJECT_CHARTER.md`
- `docs/go2_project/01_CURRENT_STATE.md`
- `docs/go2_project/02_PROJECT_PROTOCOL.md`
- `docs/go2_project/handover/LATEST_HANDOVER.md`

严格要求：

1. 只执行 CURRENT_STATE 中的当前 Task ID。
2. 先运行只读 Git 身份检查。
3. 未经任务授权不得修改 tracked source。
4. 不执行 `git clean`、`git reset --hard`、`rm -rf`、`git add .`。
5. 保留 bench_logs、evaluation 和列出的未跟踪实验资产。
6. 每一步记录命令、输出、exit code 和证据路径。
7. 若预期 branch/commit/SHA 不匹配，立即停止。
8. 若任务是 read-only audit，必须保证 source_modified=false。
9. 不启动长训练，除非 CURRENT_STATE 明确授权正式训练。
10. 完成后生成 Delta Handover 草稿，但不要自行修改实验结论。

首先输出：
- current_task_id
- allowed_actions
- forbidden_actions
- pass_conditions
- planned_read_only_checks
