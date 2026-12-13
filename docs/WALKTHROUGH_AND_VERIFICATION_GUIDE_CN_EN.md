# STEM-AnalytiX 验证测试与 10 分钟演示指导（中英文对照 / Bilingual Verification & 10-Min Walkthrough Guide）

- **公网在线版 / Live Public App:** https://usc-masc534-stem-analytix.streamlit.app
- **GitHub 仓库 / Repository:** https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX

---

## 1. 自动化测试与命令行复现 / Automated Test Suite & CLI Verification

提交或演示前，先运行全套单元测试与 Streamlit 无头冒烟测试，确保计算引擎与交互前端零报错。  
*Before submission or recording, run both the unit-test suite and headless `AppTest` smoke check to confirm zero regressions.*

```bash
cd /Volumes/personal_folder/NAS_Documents/GBZ/MLH0166/USC-MASC534-FA26-STEM-AnalytiX

# 1. 运行物理单元测试与全部 8 项文献基准校验 / Run 10 physics & benchmark tests
python3 -m unittest discover -s tests -v

# 2. 重新生成 README 中的 3 张 AIP 风格图表 / Regenerate README figures from physics engine
python3 scripts/generate_figures.py
```

**预期输出 / Expected Output:** `Ran 10 tests in 0.001s ... OK`，覆盖下表全部 8 项核心检验（与 Tab 6 `6. Validation` 一致）：

| 检验项 / Benchmark Check | 目标预期 / Expected | 实测计算值 / Computed | 状态 / Status |
| :--- | :--- | :--- | :--- |
| 200 keV 电子波长 / Relativistic $\lambda$ [1] | 2.5079 pm | 2.5079 pm (`0.0014%` err) | PASS |
| 纯衍射极限 / Diffraction-only ($C_s=C_c=d_{\mathrm{src}}=0, 20\text{ mrad}$) | 0.07524 nm | 0.07524 nm (`0%` err) | PASS |
| 200 kV 探针对比 / Uncorr. vs $C_s$-corr. probe [4, 9] | ~0.3–0.4 nm vs ~0.10–0.15 nm | 0.357 nm (@5.2) vs 0.127 nm (@17.4) | PASS |
| 束展宽标度律 / $b_{90}$ scaling (Si, 40 nm / 10 nm) [9, 12] | $8.0000\times$ ($4^{3/2}$) | $8.0000\times$ (`1.19 nm` @ 40 nm) | PASS |
| 离域标度律 / $d_{50}$ scaling (16.7 eV vs 532 eV O-K) [9, 10] | 2.058 nm vs 0.153 nm | 2.058 nm vs 0.153 nm | PASS |
| 薄样品定量一致性 / Cliff–Lorimer vs $\zeta$-factor ($\mu/\rho=0$) [2, 3] | $C_A(\mathrm{CL})=C_A(\zeta)=0.500$ | 0.500 vs 0.500 (`0.0034%` err) | PASS |
| EDS 探测极限量级 / MMF & MDM (100 pA, 20 s, 30 nm Si) [3, 11] | MMF ~0.5–3.0 wt%, MDM ~$10^{-21}\text{ g}$ | `1.82 wt%`, `6.09e-22 g` | PASS |
| EELS 合成谱反演 / Log-ratio recovery & Si $\lambda_{\mathrm{in}}$ [6, 7] | $t=50.00\text{ nm}$, $\lambda_{\mathrm{in}}\sim 111\text{ nm}$ | `50.00 nm`, `110.9 nm` | PASS |

---

## 2. 在线原型逐项测试与手算核对流程 / Live App Verification & Calculation Walkthrough

打开 **https://usc-masc534-stem-analytix.streamlit.app**，按顺序执行以下 6 步端到端测试：  
*Open https://usc-masc534-stem-analytix.streamlit.app and walk through these 6 end-to-end checks:*

### 测试 A：探针形成与极限退化 / Test A: Probe Formation & Asymptotic Limit (`1. Probe`)
- **[中文步骤]** 1) 默认 `Aberration-Corrected STEM (200 kV)` 下核对 $\lambda = 2.508\text{ pm}$，$\alpha_{\mathrm{opt}} = 17.4\text{ mrad}$，$d_{p,\min} = 0.1265\text{ nm}$；2) 切到 `Uncorrected Conventional FEG-STEM (200 kV)`，观察 $\alpha=22\text{ mrad}$ 时 $d_p$ 暴涨到 `12.779 nm`，最优角退回到 `5.2 mrad`（`0.357 nm`）；3) 把 $C_s$ 与 $C_c$ 拖到 `0`，确认绿虚线消失且曲线贴合红虚线 `0.6λ/α`。
- **[English Steps]** 1) Under `Aberration-Corrected STEM (200 kV)`, verify $\lambda = 2.508\text{ pm}$, $\alpha_{\mathrm{opt}} = 17.4\text{ mrad}$, $d_{p,\min} = 0.1265\text{ nm}$; 2) Switch to `Uncorrected Conventional FEG-STEM (200 kV)` and observe $d_p$ jumping to `12.779 nm` at `22 mrad` while $\alpha_{\mathrm{opt}}$ drops to `5.2 mrad` (`0.357 nm`); 3) Zero out $C_s$ and $C_c$ to confirm monotonic decay along `0.6λ/α` with no false interior minimum.

### 测试 B：弹性展宽 vs 非弹性离域计算示例 / Test B: Broadening vs. Delocalization (`2. Resolution` & `5. Map Sim`)
- **[中文步骤]** 在 `0. Sample Case Studies` 选 **`Thick Cu foil beam broadening regime (200 kV, 80 nm)`**（$Z=29, A=63.55, \rho=8.96, t=80\text{ nm}, E=931\text{ eV}$）：
  - 手算核对：$b_{90} = 0.20 \times 1.1637 \times (29/200) \times \sqrt{8.96/63.55} \times 80^{1.5} = 9.07\text{ nm}$；$d_{50} = 17.0 / 931^{0.75} = 0.101\text{ nm}$。
  - 预期现象：顶部出现单次散射失效黄色预警；切到 `5. Map Sim`，中间 EDS 图核壳边界彻底模糊且红线峰值跌破 0.6，右侧 EELS 图（$d_{\mathrm{eff}} = 0.17\text{ nm}$）仍保持清晰。
- **[English Steps]** Select **`Thick Cu foil beam broadening regime (200 kV, 80 nm)`** in `0. Sample Case Studies`:
  - Analytical check: $b_{90} = 0.20 \times 1.1637 \times (29/200) \times \sqrt{8.96/63.55} \times 80^{1.5} = 9.07\text{ nm}$; $d_{50} = 17.0 / 931^{0.75} = 0.101\text{ nm}$.
  - Expected UI behavior: Single-scattering warning triggers at the top; in `5. Map Sim`, the EDS map blurs strongly with peak intensity suppressed below 0.6 in the 1D line scan, while EELS ($d_{\mathrm{eff}} = 0.17\text{ nm}$) stays sharp.

### 测试 C：EDS 自吸收失效与剂量 `-1/2` 标度 / Test C: EDS Self-Absorption & Dose Scaling (`3. EDS Limits`)
- **[中文步骤]** 选 `Strontium Titanate (SrTiO3)`（$\mu/\rho = 2800\text{ cm}^2/\text{g}$），将 $t$ 调到 `100 nm`（默认 $I_A=250, I_B=750, B_A=80, N_{\mathrm{px}}=400$）：
  - 预期数值：$A_{\mathrm{abs}} = 0.817 < 0.90$（弹出吸收警示），未修正 $\zeta$ 浓度 `4.07 wt%` → 修正后 `4.98 wt%`。
  - 剂量缩放验证：把 `N_px` 从 `400` 降到 `100`（剂量减为 $1/4$），确认 `MMF` 严格放大 $2\times$（左图对数曲线斜率为 `-1/2`）。
- **[English Steps]** Choose `Strontium Titanate (SrTiO3)` ($\mu/\rho = 2800\text{ cm}^2/\text{g}$) at $t = 100\text{ nm}$:
  - Expected values: $A_{\mathrm{abs}} = 0.817 < 0.90$ triggers the thin-film breakdown warning, shifting $\zeta$-factor $C_A$ from `4.07 wt%` (raw) to `4.98 wt%` (corrected).
  - Dose scaling check: Reducing `N_px` from `400` to `100` ($4\times$ lower dose) doubles `MMF` cleanly along the `-1/2` log-log slope.

### 测试 D：EELS 测厚反演与边界拦截 / Test D: EELS Log-Ratio, Synthetic Recovery & Error Guard (`4. EELS Limits`)
- **[中文步骤]** 1) 把 $I_t$ 设到 `3.5e6`（$I_0=1.0\text{e6}$），确认 $t/\lambda_{\mathrm{in}} = 1.253 > 1.0$ 触发多重散射警告；2) 测试异常拦截：把 $I_t$ 设成小于 $I_0$（如 `5e5`），确认界面弹出红色错误提示而不崩溃；3) 拖动下方合成谱厚度到 `50 nm`，确认反演显示 `Recovered t = 50.00 nm`。
- **[English Steps]** 1) Set $I_t = 3.5\times 10^6$ ($I_0 = 10^6$) to verify $t/\lambda_{\mathrm{in}} = 1.253 > 1.0$ triggers the plural-scattering warning; 2) Test input guard by setting $I_t < I_0$ (`5e5`) and confirming a clean validation error message; 3) Slide synthetic thickness to `50 nm` and confirm exact `Recovered t = 50.00 nm`.

### 测试 E：低压等离激元离域对比 / Test E: Low-Voltage Plasmon Delocalization (`80 kV Si`)
- **[中文步骤]** 选第 3 个预设案例 `Low-voltage 80 kV Si`，对比 `E = 99 eV`（$d_{50}=0.482\text{ nm}$）与改为 `16.7 eV`（$d_{50}=1.832\text{ nm}$），直观展示等离激元成像离域模糊。
- **[English Steps]** Load `Low-voltage 80 kV Si` and compare `E = 99 eV` ($d_{50}=0.482\text{ nm}$) against `16.7 eV` ($d_{50}=1.832\text{ nm}$), demonstrating ~3.8× stronger plasmon delocalization.

### 测试 F：全量验证面板确认 / Test F: Full Validation Panel (`6. Validation`)
- **[中文/English]** 打开 `6. Validation`，确认 **8 项测试状态全为 `PASS`**，并检查假设边界与竞品对比表完整无误。 / Open `6. Validation` and confirm **all 8 checks show `PASS`**, along with model limitations and competing techniques.

---

## 3. 10 分钟双人 Walkthrough 视频中英文对照逐字稿 / Bilingual Two-Speaker 10-Minute Verbatim Script

- **分工 / Speakers:** **Eli Tachovsky (Speaker A)** & **Haixin Zhou (Speaker B)** — 总时长约 **9:50–10:15**（按正常学术语速 ~145 词/分钟设计，两人各承担约 5 分钟，轮流切屏/解说）。
- **演示方式 / Recording Tip:** 一人共享屏幕打开公网页面 `https://usc-masc534-stem-analytix.streamlit.app`，建议先开 `README.md` 顶部 10 秒介绍方程框架，再切到实时交互页面。

---

### Segment 1 (0:00 – 1:30) | 开场、科学痛点与产品定位 / Intro & Scientific Problem
- **画面操作 / Live Screen Action:** 停留在首页（`1. Probe`），鼠标依次扫过标题、左侧栏预设以及顶部 5 张 KPI 指标卡（`2.508 pm`, `0.136 nm`, `0.77 nm`, `0.542 nm`, `0.78 / 0.56 nm`）。

**[Speaker A — Eli | 0:00 – 0:50]**
- **English:**  
  "Hello everyone! Welcome to our USC MASC 534 Fall 2026 term project walkthrough. I'm Eli Tachovsky, and together with my teammate Haixin Zhou, we developed **STEM-AnalytiX**—an interactive computational tool for predicting the spatial resolution and detection limits of nanoscale EDS and EELS composition mapping in scanning transmission electron microscopy.  
  If you are a materials graduate student studying interfaces, precipitates, dopant segregation, or core–shell nanoparticles, you've probably heard that modern aberration-corrected STEM forms sub-angstrom electron probes. That leads to a very common misconception: people assume a 1-angstrom probe automatically gives a 1-angstrom elemental map. In practice, non-specialists often choose accelerating voltage, convergence semi-angle, foil thickness, and dwell time by habit—only to discover after hours of microscope time that their EDS map is blurred over several nanometers, or that their trace dopant falls below the noise floor."
- **中文对照：**  
  “大家好！欢迎来到我们 USC MASC 534 2026 年秋季学期的期末项目演示。我是 Eli Tachovsky，我和我的队友周海鑫（Haixin Zhou）一起开发了 **STEM-AnalytiX**——一个用于定量预测扫描透射电镜（STEM）中 EDS 和 EELS 纳米尺度成分成像空间分辨率与探测极限的交互式计算工具。  
  如果你正在研究界面、析出相、掺杂偏聚或核壳纳米颗粒，你一定听过现代球差校正 STEM 可以聚焦出亚埃级电子探针。但这很容易让人产生一个误区：以为 1 埃的探针就能拍出 1 埃分辨率的成分图。实际实验中，非专业用户常凭经验盲选加速电压、会聚角、样品厚度和驻留时间——结果花了几个小时机时，才发现 EDS 图糊了十几纳米，或者微量掺杂根本低于噪声极限。”

**[Speaker B — Haixin | 0:50 – 1:30]**
- **English:**  
  "Exactly, Eli. The core scientific question we address is: *How does STEM combine imaging and spectroscopy—specifically EDS and EELS—to map composition at the nanoscale, and what physical mechanisms set their spatial resolution and detection limits?*  
  As shown in our top summary bar, an elemental map's real performance is co-governed by four coupled physical stages: (1) probe formation, which sets the probe diameter $d_p$; (2) elastic Rutherford beam broadening $b_{90}$ inside the specimen; (3) quantum-mechanical inelastic delocalization $d_{50}$ in EELS; and (4) Poisson counting statistics under a finite electron dose budget $D_e$. Because characteristic X-rays and forward-scattered energy-loss electrons respond differently to these interactions, EDS and EELS maps of the exact same region behave very differently. Let's walk through the physics and live calculations module by module."
- **中文对照：**  
  “没错，Eli。我们围绕的核心科学问题是：*STEM 如何结合成像与能谱（EDS 和 EELS）实现纳米尺度成分分布测定，以及究竟有哪些物理机制决定了它们的空间分辨率和探测极限？*  
  就像页面顶部这 5 张 KPI 指标卡展示的，成分图的真实性能由四个耦合的物理过程共同决定：（1）决定几何探针尺寸 $d_p$ 的探针形成过程；（2）样品内部的弹性卢瑟福束展宽 $b_{90}$；（3）EELS 独有的量子力学非弹性散射离域 $d_{50}$；以及（4）有限电子剂量预算 $D_e$ 下的泊松计数统计极限。由于特征 X 射线与前向散射能量损失电子对这些作用的响应不同，同一区域的 EDS 和 EELS 图表现截然不同。下面我们逐模块演示背后的物理方程与实时计算。”

---

### Segment 2 (1:30 – 3:30) | Module 1：相对论波长与探针形成 / Probe Formation (`1. Probe`, Eqs. 1–2)
- **画面操作 / Live Screen Action:** 在 `1. Probe` 界面依次操作：① 指着公式和初始曲线 `α_opt = 17.4 mrad`；② 左侧 `Instrument Configuration` 切换到 `Uncorrected Conventional FEG-STEM (200 kV)`；③ 切回 `Aberration-Corrected STEM (200 kV)`；④ 把 `Cₛ` 和 `C_c` 归零演示纯衍射极限。

**[Speaker B — Haixin | 1:30 – 2:35]**
- **English:**  
  "Starting in **Module 1: Probe Formation**, Eq. (1) computes the relativistic de Broglie wavelength $\lambda$ from the accelerating voltage $V$. At $200\text{ keV}$, relativistic mass increase compresses $\lambda$ from the non-relativistic estimate down to **2.508 picometers**.  
  Equation (2) then sums four independent probe-broadening terms in quadrature: the diffraction disk $0.6\lambda/\alpha$, third-order spherical aberration $C_s\alpha^3$, chromatic aberration $C_c\alpha(\Delta E/E_0)$, and the finite demagnified source size $d_{\mathrm{src}}$.  
  Notice the fundamental trade-off plotted on this log-log graph. If you make the convergence semi-angle $\alpha$ too small, the red dashed diffraction term blows up as $1/\alpha$. If you push $\alpha$ too high, the green dotted spherical-aberration term explodes as $\alpha^3$. Balancing these competing trends yields a clear minimum—the optimal convergence semi-angle $\alpha_{\mathrm{opt}}$."
- **中文对照：**  
  “首先看 **Module 1：探针形成**。Eq. (1) 根据加速电压 $V$ 计算相对论电子德布罗意波长 $\lambda$——在 $200\text{ keV}$ 下，相对论效应将波长压缩到 **2.508 皮米**。  
  随后 Eq. (2) 将四个相互独立的展宽项做平方和开方：衍射艾里斑 $0.6\lambda/\alpha$、三阶球差项 $C_s\alpha^3$、色差项 $C_c\alpha(\Delta E/E_0)$，以及有限电子源尺寸 $d_{\mathrm{src}}$。  
  来看这张双对数曲线里的核心物理权衡：如果把会聚半角 $\alpha$ 缩得太小，红色虚线代表的衍射极限会按 $1/\alpha$ 急剧恶化；但如果把 $\alpha$ 开得太大，绿色点线代表的球差项会按 $\alpha^3$ 爆炸性增长。两者相平衡，就形成了一个明确的最优会聚半角 $\alpha_{\mathrm{opt}}$。”

**[Speaker A — Eli | 2:35 – 3:30]**
- **English:**  
  "Let's see how dramatic aberration correction is in real numbers. Right now on our probe-corrected 200 kV STEM preset—with $C_s$ reduced to 5 micrometers—the optimum angle is **17.4 mrad**, giving a sub-angstrom-class minimum probe size of **0.127 nm**.  
  Now watch what happens if I switch the microscope preset to an **Uncorrected Conventional FEG-STEM** where $C_s$ is **1.2 mm**. If an operator carelessly leaves $\alpha$ at 22 mrad, spherical aberration alone blows the probe up to **12.78 nm**! The tool immediately calculates that to minimize the probe on an uncorrected lens, you must close the condenser aperture down to **5.2 mrad**, yielding **0.357 nm**—nearly three times wider than the corrected system. And if we zero out $C_s$ and $C_c$ to test the analytical limit, the green optimum marker disappears and the curve tracks the pure diffraction limit $0.6\lambda/\alpha$ monotonically. Let's reset back to our 200 kV corrected preset and move to Module 2."
- **中文对照：**  
  “我们来看看球差校正前后的真实数值差距。在当前 `200 kV` 球差校正预设下（$C_s$ 降到 `5 微米`），最优会聚角是 **17.4 mrad**，最小探针达到 **0.127 nm**。  
  现在我把电镜切换到未校正的常规 FEG-STEM（$C_s = 1.2\text{ mm}$）：如果操作员没改聚光镜光阑，还把 $\alpha$ 留在 `22 mrad`，仅球差一项就会把探针撑爆到 **12.78 nm**！软件立刻算出了未校正镜头的最优工作点必须收紧到 **5.2 mrad**，此时最小探针为 **0.357 nm**，大约是校正后的三倍宽。如果再把 $C_s$ 和 $C_c$ 归零测试解析极限，绿线消失，总探针曲线严格贴合纯衍射极限 $0.6\lambda/\alpha$ 单调下降。现在切回 `200 kV` 校正预设，进入 Module 2。”

---

### Segment 3 (3:30 – 5:45) | Module 2 & 5：束展宽、量子离域与模拟成分图 / Spatial Resolution & 2D Map Sim (`2. Resolution`, `5. Map Sim`, Eqs. 3–4)
- **画面操作 / Live Screen Action:** ① 在 `0. Sample Case Studies` 选择 **`Thick Cu foil beam broadening regime (200 kV, 80 nm)`**；② 展示 `2. Resolution` 左右双图和顶部警告；③ 切到 `5. Map Sim` 看二维图和线扫描；④ 再加载 **`Low-voltage 80 kV Si`** 把 `E` 从 `99 eV` 改成 `16.7 eV`。

**[Speaker A — Eli | 3:30 – 4:40]**
- **English:**  
  "Now we answer why a 1.3-angstrom probe still fails to produce a 1.3-angstrom EDS map. Let's load our second reproducible case study: an **80 nm Copper foil at 200 kV**.  
  Look at the top banner: our probe size is still only **0.136 nm**, yet a yellow warning immediately flags that 80 nm of Cu exceeds the thin-foil single-scattering regime. Why? By **Eq. (3)**, Goldstein's elastic beam broadening $b_{90}$ scales linearly with atomic number $Z$ and with specimen thickness as $t^{3/2}$—here reaching **9.07 nm**! Because an EDS detector collects X-rays emitted anywhere inside that broadened scattering cone, our effective EDS resolution degrades from 0.14 nm all the way to **9.07 nm**.  
  By contrast, an on-axis EELS spectrometer rejects high-angle elastically scattered electrons. Its spatial resolution is governed instead by **Eq. (4)**: the median inelastic Coulomb delocalization length $d_{50} \approx C(E_0)/E^{3/4}$. For the high-energy $\mathrm{Cu}\ L_{2,3}$ edge at **931 eV**, $d_{50}$ is just **0.101 nm**, keeping effective EELS resolution at **0.169 nm**—more than 50 times sharper than EDS!"
- **中文对照：**  
  “现在来回答为什么 1.3 埃的探针依然拍不出 1.3 埃的 EDS 图。我们一键加载第二个典型案例：**200 kV 下的 80 nm 厚铜箔**。  
  看顶部提示栏：探针尺寸依然只有 **0.136 nm**，但黄色预警立刻提醒我们 80 nm 的铜已超出薄箔单次散射适用区。原因就在 **Eq. (3)**：Goldstein 弹性束展宽 $b_{90}$ 正比于原子序数 $Z$，且随样品厚度按 $t^{3/2}$ 剧增——在这里直接涨到了 **9.07 nm**！由于 EDS 探测器收集的是整个展宽散射锥内发出的全部 X 射线，有效 EDS 分辨率一下子恶化到 **9.07 nm**。  
  相反，轴上 EELS 谱仪可以通过收集孔径挡掉大角度弹性散射电子，它的分辨率转而由 **Eq. (4)** 的非弹性散射量子离域长度 $d_{50} \approx C(E_0)/E^{3/4}$ 决定。对于能量高达 **931 eV** 的 $\mathrm{Cu}\ L_{2,3}$ 边，$d_{50}$ 只有 **0.101 nm**，使 EELS 有效分辨率保持在 **0.169 nm**——比同一条件下的 EDS 锐利 50 多倍！”

**[Speaker B — Haixin | 4:40 – 5:45]**
- **English:**  
  "Let's visualize what that 50-fold gap looks like in **Module 5 (`5. Map Sim`)**. Here we convolve a sharp core–shell nanoparticle ground truth with each effective resolution and apply Poisson counting noise on a unified normalized composition scale. On the left is the ground truth; in the middle, the **9.07 nm** EDS PSF completely washes out the core–shell interface and suppresses the peak composition below 0.6 in the line profile; on the right, the **0.17 nm** EELS map recovers the sharp step edge almost identically to the ground truth.  
  Before moving on, let's check a crucial EELS caveat using our **80 kV Silicon** case study. At the Si $L_{2,3}$ core-loss edge (**99 eV**), $d_{50}$ is **0.482 nm**. But if we drop the energy loss down to the **16.7 eV** Si plasmon peak, $d_{50}$ jumps to **1.832 nm**—nearly four times worse! That demonstrates quantitatively why low-loss EELS maps are intrinsically blurred even with an aberration-corrected probe."
- **中文对照：**  
  “我们在 **Module 5 (`5. Map Sim`)** 中直观对比这 50 多倍的差距。软件用各自的有效分辨率去卷积一颗核壳纳米颗粒真值，并在统一成分色标下叠加泊松计数噪声。左边是真值，中间 **9.07 nm** 的 EDS 模拟图把核壳界面彻底糊平、线扫描峰值被压到 0.6 以下；而右边 **0.17 nm** 的 EELS 模拟图几乎无损还原了陡峭边界。  
  切换模块前，我们再用 **80 kV 硅** 案例看一个 EELS 的重要反例：在 Si $L_{2,3}$ 芯能级边（**99 eV**）时离域是 **0.482 nm**；但一旦把能量损失降到 **16.7 eV** 的等离激元峰，$d_{50}$ 会立刻暴涨到 **1.832 nm**——恶化近 4 倍！这定量说明了为什么用低能损做 EELS 成像即便探针极小也会发生显著模糊。”

---

### Segment 4 (5:45 – 7:45) | Modules 3 & 4：定量分析、吸收修正与探测极限 / Quantitative Spectroscopy & Rose Limits (`3. EDS Limits`, `4. EELS Limits`, Eqs. 5–9)
- **画面操作 / Live Screen Action:** ① 复位到 `200 kV` 校正预设，打开 `3. EDS Limits`，展示默认 Si 结果；② 将材料切换到 `SrTiO3`、厚度调到 `100 nm` 触发吸收警告，并把 `N_px` 从 `400` 降到 `100`；③ 切到 `4. EELS Limits`，先看默认 Si 结果，再把 `I_t` 调到 `3.5e6` 触发多重散射警告，勾选 `Override λ_in` 输 `150`，最后滑动合成谱厚度到 `50 nm`。

**[Speaker B — Haixin | 5:45 – 6:50]**
- **English:**  
  "Now let's switch to **Module 3 (`3. EDS Limits`)** to address quantitative composition and sensitivity. Under our 200 kV Si baseline with 400 integrated pixels (20 seconds total acquisition), the thin-film **Cliff–Lorimer ratio** in **Eq. (5)** gives **25.00 wt%**, closely matching the **$\zeta$-factor** result from **Eq. (6)** at **28.75 wt%**, because the X-ray self-absorption factor $A_{\mathrm{abs}}$ is **0.996**. Setting the Rose detectability criterion **$\mathrm{SNR} = 3$** in **Eq. (9)** gives a minimum mass fraction (**MMF**) of **3.65 wt%** and a minimum detectable mass (**MDM**) of **$1.23\times 10^{-21}\text{ g}$**—zeptogram sensitivity.  
  Now watch what happens if we analyze a soft X-ray line in **100 nm $\mathrm{SrTiO}_3$** ($\mu/\rho = 2800\text{ cm}^2/\text{g}$). On the right plot, $A_{\mathrm{abs}}$ drops to **0.817**—below the 90% thin-film limit—triggering a warning and boosting the absorption-corrected $\zeta$-factor concentration by over 22% relative to the raw value. Meanwhile, on the left log-log plot, MMF scales cleanly as $\tau^{-1/2}$: cutting `N_px` by a factor of four from 400 to 100 doubles the MMF."
- **中文对照：**  
  “接下来进入 **Module 3 (`3. EDS Limits`)** 看定量成分和探测灵敏度。在 200 kV 硅基准条件、积分 400 个像素（总采集 20 秒）下，**Eq. (5)** 的薄样品 **Cliff–Lorimer** 法算出 **25.00 wt%**，与 **Eq. (6)** 的 **$\zeta$-factor** 法（**28.75 wt%**）非常接近，因为此时自吸收因子 $A_{\mathrm{abs}}$ 高达 **0.996**。将 **Eq. (9)** 设为 Rose 探测判据 **$\mathrm{SNR}=3$**，得到最小质量分数 **MMF = 3.65 wt%**、最小可探测质量 **MDM = $1.23\times 10^{-21}\text{ g}$**，达到仄克量级。  
  但如果我们换成 **100 nm 厚的 $\mathrm{SrTiO}_3$** 软 X 射线（$\mu/\rho = 2800\text{ cm}^2/\text{g}$），右图 $A_{\mathrm{abs}}$ 跌破 90% 阈值降到 **0.817**，页面立刻报警，自吸收修正使 $\zeta$-factor 浓度比未修正值高出 22% 以上。同时左图双对数曲线严格遵循 $\tau^{-1/2}$ 标度律：把积分像素数从 400 降到 100（剂量减为 1/4），MMF 精确翻倍。”

**[Speaker A — Eli | 6:50 – 7:45]**
- **English:**  
  "Switching to **Module 4 (`4. EELS Limits`)**, **Eq. (7)** applies the log-ratio method to recover specimen thickness from the zero-loss peak $I_0$ and total spectrum $I_t$. For our Si input ($I_t/I_0 = 1.45$), Malis's dipole formula predicts an inelastic mean free path $\lambda_{\mathrm{in}} = 103.9\text{ nm}$, yielding $t/\lambda_{\mathrm{in}} = 0.372$ and thickness **38.6 nm**. **Eq. (8)** then divides the background-subtracted core-loss counts by the low-loss intensity and Bethe–hydrogenic cross section $\sigma_k$, giving an areal density of **113.4 at/nm²** (~**5.9 at%**) and an EELS MMF of **0.221 at%**.  
  If $I_t$ increases to $3.5\times 10^6$, $t/\lambda_{\mathrm{in}}$ reaches **1.25** and flags plural scattering, where Fourier-ratio deconvolution becomes mandatory. Users can also check **`Override λ_in`** to enter updated Iakoubovskii (2008) values like **150 nm** for Si, and verify Eq. (7) with our synthetic Poisson scattering distribution at the bottom—here recovering **50.00 nm** with zero error."
- **中文对照：**  
  “切到 **Module 4 (`4. EELS Limits`)**，**Eq. (7)** 利用总谱计数 $I_t$ 与零损失峰 $I_0$ 的对数比反演厚度。在当前 Si 输入（$I_t/I_0 = 1.45$）下，Malis 公式算出非弹性平均自由程 $\lambda_{\mathrm{in}} = 103.9\text{ nm}$，得到 $t/\lambda_{\mathrm{in}} = 0.372$、厚度 **38.6 nm**。接着 **Eq. (8)** 用扣背底后的芯能级边计数除以低损计数与氢化电离截面 $\sigma_k$，算出面密度 **113.4 at/nm²**（约 **5.9 at%**）及 EELS 探测极限 **0.221 at%**。  
  如果把 $I_t$ 调高到 $3.5\times 10^6$，$t/\lambda_{\mathrm{in}}$ 达到 **1.25** 触发多重散射警告，提示必须做傅里叶对数/比值退卷积。用户还可以勾选 **`Override λ_in`** 手动输入 Iakoubovskii (2008) 的 Si 修正值（约 **150 nm**），并用底部的泊松散射阶分布交互验证 Eq. (7)——这里设定 50 nm 真值，反演精确恢复 **50.00 nm**。”

---

### Segment 5 (7:45 – 9:00) | Module 6：解析极限与文献基准验证 / Quantitative Validation (`6. Validation` Top)
- **画面操作 / Live Screen Action:** 点击 **`6. Validation`**，高亮展示 8 行校验表和展开的 `Physical Validation Notes`。

**[Speaker A — Eli | 7:45 – 9:00]**
- **English:**  
  "To ensure STEM-AnalytiX is scientifically trustworthy rather than just a visual dashboard, **Module 6 (`6. Validation`)** runs eight automated checks against exact analytical asymptotes and primary literature [1–12]—and all eight pass.  
  First, for probe formation, we verify the CODATA relativistic wavelength at 200 keV (**2.5079 pm**, within 0.0014% of Williams & Carter), exact reduction to the $0.6\lambda/\alpha$ diffraction limit when $C_s = C_c = d_{\mathrm{src}} = 0$, and quantitative agreement with reported 200 kV probe sizes—**0.357 nm** uncorrected versus **0.127 nm** probe-corrected, matching Pennycook & Nellist [4] and Egerton & Watanabe [9].  
  Second, for spatial resolution, we confirm exact $t^{3/2}$ scaling ($8.000\times$ from 10 to 40 nm Si) and $E^{-3/4}$ delocalization (**2.058 nm** for the 16.7 eV Si plasmon versus **0.153 nm** for the 532 eV O-K edge [10]).  
  Third, for spectroscopy, we verify 0.0034% agreement between Cliff–Lorimer and $\zeta$-factor in the thin-film limit, realistic zeptogram EDS sensitivity (**1.82 wt%** MMF, **$6.1\times 10^{-22}\text{ g}$** MDM [3, 11]), and exact synthetic EELS thickness recovery alongside Malis's 200 keV Si mean free path (**110.9 nm** [6])."
- **中文对照：**  
  “为了保证 STEM-AnalytiX 是严谨可信的科学计算工具而非纯可视化面板，**Module 6 (`6. Validation`)** 内置了 8 项对照解析极限与一手文献 [1–12] 的自动化校验，全部通过（`PASS`）。  
  第一部分探针验证：核对了 200 keV 相对论波长（**2.5079 pm**，误差仅 0.0014%）、$C_s=C_c=d_{\mathrm{src}}=0$ 时精确退化为 $0.6\lambda/\alpha$，以及 200 kV 未校正（**0.357 nm**）与球差校正（**0.127 nm**）最优探针与经典文献 [4, 9] 的一致。  
  第二部分空间分辨率：验证了束展宽 $t^{3/2}$ 标度律（10 到 40 nm Si 严格放大 $8.000\times$）和 $E^{-3/4}$ 离域标度律（16.7 eV 等离激元 **2.058 nm** 对比 532 eV O-K 边 **0.153 nm** [10]）。  
  第三部分定量能谱：验证了薄样品极限下 Cliff–Lorimer 与 $\zeta$-factor 的 **0.0034%** 高精度一致、文献量级 EDS 灵敏度（**1.82 wt%** MMF、**$6.1\times 10^{-22}\text{ g}$** MDM [3, 11]），以及 EELS 合成谱零误差厚度反演与 Si 在 200 keV 下的 Malis 平均自由程（**110.9 nm** [6]）。”

---

### Segment 6 (9:00 – 10:00) | 模型局限、竞品对比与总结 / Limitations, Competing Techniques & Wrap-up (`6. Validation` Bottom)
- **画面操作 / Live Screen Action:** 向下滚动 `6. Validation`，停在 `Model Assumptions & Where Breakdown Occurs` 和 `Competing Nanoscale Characterization Techniques` 对比表。

**[Speaker B — Haixin | 9:00 – 9:40]**
- **English:**  
  "Finally, every simplified analytical model has clear breakdown boundaries that experimentalists must recognize. First, **Eq. (2)** sums probe terms in quadrature as Gaussians, neglecting fifth-order $C_5$ aberrations and non-Gaussian probe tails. Second, **Eq. (3)** assumes kinematic single scattering in an amorphous target; it underestimates tails in thick foils and ignores **electron channeling** along low-index crystalline zone axes, which can actually preserve atomic-column contrast deeper in crystals. Third, **Eq. (7)** breaks down when $t/\lambda_{\mathrm{in}} > 1$ due to plural scattering, and **Eq. (9)** does not explicitly bound beam-induced radiolysis or knock-on damage—meaning you cannot raise dose indefinitely to chase lower MMF.  
  Our comparison table also clarifies when to pick alternatives: **STEM-EELS** excels for light elements, bonding, and thin foils; **STEM-EDS** covers heavy elements broadly; **Atom Probe Tomography** reaches ~10 ppm isotropic 3D sensitivity at the cost of destructive needle prep; and **XPS/AES** gives surface chemical states within the top 1–10 nm."
- **中文对照：**  
  “最后，任何简化解析模型都有清晰的失效边界，实验人员必须心中有数。第一，**Eq. (2)** 将探针近似为独立高斯平方和，忽略了五阶球差 $C_5$ 与非高斯拖尾；第二，**Eq. (3)** 假设无定形/运动学单次散射，在厚样品中低估多重散射拖尾，且未计入低指数晶带轴下的**电子沟道效应**；第三，当 $t/\lambda_{\mathrm{in}} > 1$ 时 **Eq. (7)–(8)** 受多重散射影响需要退卷积，而 **Eq. (9)** 没有直接计入辐照分解或击出损伤——实际不能靠无限增大剂量去换更低的 MMF。  
  下方的竞品表也总结了不同技术的互补性：**STEM-EELS** 擅长轻元素、价态键合和薄样品高分辨；**STEM-EDS** 覆盖宽原子序数重元素；**三维原子探针（APT）** 可达 ~10 ppm 三维灵敏度但需要破坏性制针；**XPS/AES** 则专攻表面 1–10 nm 化学态。”

**[Speaker A — Eli | 9:40 – 10:00]**
- **English:**  
  "By uniting probe optics, scattering physics, counting statistics, and literature benchmarks into one transparent tool, STEM-AnalytiX helps experimentalists test microscope conditions quantitatively before entering the TEM room. Our full source code, AIP-style documentation, and live web app are linked in our GitHub repository `USC-MASC534-FA26-STEM-AnalytiX`. Thank you for watching!"
- **中文对照：**  
  “通过把探针光学、散射物理、计数统计与文献验证整合到同一个透明交互工具中，STEM-AnalytiX 能帮助实验研究人员在进电镜室之前就定量评估各组参数的效果。完整源码、AIP 论文格式文档与公网在线应用均已发布在 GitHub 仓库 `USC-MASC534-FA26-STEM-AnalytiX`。感谢大家观看！”
