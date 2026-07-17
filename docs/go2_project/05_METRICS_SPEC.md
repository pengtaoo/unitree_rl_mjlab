# Unitree Go2 固定评测指标规范

> 版本：`METRICS-1.0`
> 任何脚本修改若改变指标语义，必须新建决策记录并更新版本。

## 1. 固定评测条件

- 环境数量：1
- Actor：deterministic
- randomization：off
- 总时长：10 s
- 启动阶段：0–2 s
- 稳态阶段：2–10 s
- 策略频率：50 Hz
- 评测器 SHA-256：
  `1c991ce5c301c268ba6ca878b4e927375194a6827267e35d9802ee14ea0ec81d`

## 2. 坐标系约定

### Body frame

- \(v_x^B\)：机身前向速度；
- \(v_y^B\)：机身左向横向速度；
- \(\omega_z^B\)：机身偏航角速度。

命令和训练速度奖励使用 body frame。

### World frame

- \(x^W,y^W\)：世界坐标位置；
- \(\psi\)：unwrapped heading。

平面近似下：

\[
\begin{bmatrix}
v_x^W \\
v_y^W
\end{bmatrix}
=
\begin{bmatrix}
\cos\psi & -\sin\psi \\
\sin\psi & \cos\psi
\end{bmatrix}
\begin{bmatrix}
v_x^B \\
v_y^B
\end{bmatrix}
\]

因此：

\[
\Delta y^W
=
\int
\left(
\sin\psi(t)v_x^B(t)
+
\cos\psi(t)v_y^B(t)
\right)dt
\]

结论：world-frame 横移同时受 body-frame `vy` 和 heading 影响，二者不能简单等同。

## 3. 稳态速度

对 2–10 s 时间窗：

\[
\bar v_x
=
\frac{1}{N}\sum_{k=1}^{N}v_{x,k}
\]

相同方式计算 \(\bar v_y,\bar\omega_z\)。

必须同时保存 mean、MAE、RMSE。单独使用均值可能掩盖振荡。

## 4. 方向正确性

纵向命令非零时：

\[
v_x^{cmd}\bar v_x > 0
\]

才认为方向正确。

若实际速度方向错误，即使“欠跟踪公式”给出某个数值，也必须判定失败。

## 5. 欠跟踪率

对方向正确的非零纵向命令：

\[
U_v
=
\frac{|v_x^{cmd}|-|\bar v_x|}
{|v_x^{cmd}|}
\times 100\%
\]

- \(U_v>0\)：欠跟踪；
- \(U_v=0\)：幅值完全匹配；
- \(U_v<0\)：超速。

负欠跟踪不得自动视为优秀，必须结合：

- overspeed；
- MAE；
- RMSE；
- 响应时间；
- 方向；
- 安全指标。

## 6. 累计偏航

使用展开后的 heading：

\[
\Delta\psi
=
\psi(t_{end})-\psi(t_{start})
\]

禁止直接用包裹在 \([-\pi,\pi]\) 的角度相减。

当前前进/后退门槛：

\[
|\Delta\psi| \le 8^\circ
\]

## 7. 世界坐标位移

\[
\Delta x^W=x^W(t_{end})-x^W(t_{start})
\]

\[
\Delta y^W=y^W(t_{end})-y^W(t_{start})
\]

站立净位移：

\[
d_{net}
=
\sqrt{(\Delta x^W)^2+(\Delta y^W)^2}
\]

站立门槛：

\[
d_{net}\le 0.03\,m
\]

后退严格横向门槛：

\[
|\Delta y^W|\le 0.0679\,m
\]

## 8. 速度误差

\[
e_x(t)=v_x^B(t)-v_x^{cmd}(t)
\]

\[
e_y(t)=v_y^B(t)-v_y^{cmd}(t)
\]

\[
e_\omega(t)=\omega_z^B(t)-\omega_z^{cmd}(t)
\]

MAE：

\[
MAE(e)=\frac{1}{N}\sum_{k=1}^{N}|e_k|
\]

RMSE：

\[
RMSE(e)=
\sqrt{
\frac{1}{N}\sum_{k=1}^{N}e_k^2
}
\]

## 9. 新横向惩罚的预期数学性质

冻结设计目标：

\[
e_y=v_y^B-v_y^{cmd}
\]

一种计划形式：

\[
p_y
=
1-\exp\left(-\frac{e_y^2}{\sigma_y^2}\right)
\]

\[
R_y=w_y p_y,
\qquad
\sigma_y=0.10,\quad w_y=-0.05
\]

必须满足：

- \(e_y=0 \Rightarrow p_y=0\)；
- \(p_y(e_y)=p_y(-e_y)\)；
- 随 \(|e_y|\) 单调增加；
- \(0\le p_y<1\)；
- \(w_y\le R_y\le 0\)；
- shape 为 `(num_envs,)`；
- device 与环境张量一致；
- 不使用 CPU 循环；
- command-aware：真正横移命令下跟踪 \(v_y^{cmd}\)，而不是一律压制 \(v_y\)。

最终实现形式必须以 Stage G reviewed patch 为准。

## 10. 足端指标

正式名称：

`foot_site_speed_contact`

含义：足端 site 在被判定为接触期间的水平速度代理。

它不等于严格地面接触点切向相对速度，不得直接写成“真实滑移速度”。

必须固定足端顺序：

`FL, FR, RL, RR`

## 11. 安全指标

任何候选出现以下情况立即失败：

- 跌倒；
- 非法接触；
- episode 未完整运行；
- NaN/Inf；
- 关节或动作异常；
- 最大落脚冲击相对基线出现无法解释的倍数级放大；
- 接触期足端速度出现无法解释的倍数级放大。

## 12. Key-3 门槛

| 场景 | 速度门槛 | 偏航门槛 | 横向/位移门槛 | 安全 |
|---|---|---|---|---|
| 站立 | 无 | 记录 | 净位移 ≤ 0.03 m | 必须通过 |
| 前进 +0.3 | 欠跟踪 ≤ 13.735% | ≤ 8° | 不劣于冻结 Baseline 参考 | 必须通过 |
| 后退 -0.3 | 欠跟踪 ≤ 15% | ≤ 8° | strict: \|dy\| ≤ 0.0679 m | 必须通过 |

## 13. 指标解释边界

- 名义固定场景通过，不等于随机扰动鲁棒；
- 单次确定性轨迹，不提供统计置信区间；
- checkpoint 扫描候选，不等于冻结测试集通过；
- 代理指标改善，不自动证明真机接触改善；
- world-frame 终点位移不能单独解释为某一个奖励项的因果结果。
