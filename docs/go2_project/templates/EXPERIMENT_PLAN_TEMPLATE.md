# 正式消融实验计划

## 1. 实验身份

- Experiment ID：
- 名称：
- 状态：
- 计划分支：
- algorithm base commit：
- parent：
- 训练 seed：
- 评测器 SHA：

## 2. 研究问题

本实验试图回答的唯一问题：

## 3. 可证伪假设

若唯一变量有效，预期：

若无效，预期：

哪些结果会使实验无法解释：

## 4. 唯一变量

- Baseline 值：
- 实验值：
- 生效范围：
- 代码文件：
- 配置路径：

## 5. 控制变量

- 命令分布：
- curriculum：
- rewards：
- observations：
- action：
- PPO：
- env count：
- iterations：
- seed：
- evaluator：
- scenario：
- steady window：

## 6. 混杂因素

-
-
-

## 7. 数学定义

写出新变量、奖励或控制项的公式、范围、梯度和边界。

## 8. 静态测试

- [ ] import
- [ ] py_compile
- [ ] config instantiation
- [ ] training/play isolation
- [ ] shape
- [ ] device
- [ ] symmetry
- [ ] monotonicity
- [ ] boundedness
- [ ] diff check

## 9. Smoke

- envs：
- seed：
- iterations：
- from scratch：
- pass gate：

## 10. Formal

- envs：
- seed：
- iterations：
- save interval：
- run name：
- archive name：

## 11. 评测门槛

- stand：
- forward：
- backward：
- safety：
- contact：
- impact：

## 12. 决策规则

- 全部通过：
- 核心通过但 strict 失败：
- 接近门槛：
- 全部失败：
- seed 间差异：

## 13. 资产清单

- source commit
- runtime config
- train log
- TensorBoard
- checkpoints
- ONNX
- evaluator
- evaluation CSV/JSON
- manifest
- SHA256SUMS
- conclusion README
