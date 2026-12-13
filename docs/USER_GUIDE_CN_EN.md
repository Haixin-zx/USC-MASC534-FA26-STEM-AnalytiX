# STEM-AnalytiX 详细使用说明（中英文双语 / Bilingual User Manual）

- **公网在线版 / Live Public Web App:** https://usc-masc534-stem-analytix.streamlit.app
- **GitHub 仓库 / Repository:** https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX
- **课程 / Course:** USC MASC 534 – Materials Characterization (Fall 2026)

---

## 第一部分：简体中文使用说明

### 1. 快速启动方式

#### 方式 A：直接在线使用（推荐，免安装）
打开浏览器访问 **https://usc-masc534-stem-analytix.streamlit.app** 即可直接交互使用。若页面长期未访问处于休眠状态，点击 `Yes, get this app back up!` 等待约 10–20 秒唤醒即可。

#### 方式 B：本地安装运行
```bash
git clone https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX.git
cd USC-MASC534-FA26-STEM-AnalytiX
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

---

### 2. 左侧边栏参数详解（全局控制区）

左侧边栏所有参数修改后，右侧顶部 5 张 KPI 指标卡和全部 6 个模块会实时联动重算：

#### `0. Sample Case Studies`（一键加载典型案例）
下拉选择以下 3 组可复现配置（源自 `examples/sample_configs.json`），一键同步电镜与样品参数：
1. **Atomic-resolution SrTiO3 interface (200 kV Cs-corrected, thin 15 nm)**：展示薄氧化物界面下亚纳米高分辨条件。
2. **Thick Cu foil beam broadening regime (200 kV, 80 nm)**：展示较厚金属样品中 EDS 束展宽急剧恶化、而 EELS 依然锐利的强对比。
3. **Low-voltage 80 kV Si plasmon vs core-loss delocalization**：展示 80 kV 低压条件下电子波长变长及低能损失离域效应。

#### `1. Microscope Preset`（电镜参数）
| 参数名 | 单位 | 物理含义与调节影响 |
| :--- | :--- | :--- |
| **Instrument Configuration** | — | 一键切换 4 种电镜：200 kV 球差校正 / 80 kV 低压校正 / 300 kV 高压校正 / 200 kV 未校正常规 FEG-STEM |
| **Accelerating Voltage $E_0$** | keV | 加速电压；升高 $E_0$ 会缩短电子波长 $\lambda$、压低弹性束展宽 $b_{90}$，但会加重轻元素的击出（knock-on）损伤 |
| **Spherical Aberration $C_s$** | mm | 物镜球差系数；未校正约 `1.2 mm`，球差校正后约 `0.002–0.005 mm` |
| **Chromatic Aberration $C_c$** | mm | 物镜色差系数；与能量展宽 $\Delta E / E_0$ 共同限制大角度或低压下的探针 |
| **Energy Spread $\Delta E$** | eV | 电子枪能量色散（Cold-FEG/单色器约 `0.35 eV`，Schottky 约 `0.7–0.8 eV`） |
| **Effective Source Size $d_{\mathrm{src}}$** | nm | 电子源几何缩影尺寸（与放大倍率/聚光镜设置相关） |
| **Probe Convergence Semi-Angle $\alpha$** | mrad | 探针会聚半角；太小受衍射限制，太大受球差 $C_s \alpha^3$ 限制 |
| **EELS Collection Semi-Angle $\beta$** | mrad | EELS 谱仪收集半角；影响 Malis 平均自由程 $\lambda_{\mathrm{in}}$ 与部分电离截面 $\sigma_k$ |
| **Probe Current $I_{\mathrm{beam}}$** | pA | 探针束流；增大束流提升计数与信噪比，但会成比例提高电子剂量与辐照损伤风险 |
| **Pixel Dwell Time $\tau$** | ms | 单像素驻留时间；决定单像素电子数 $D_e = I_{\mathrm{beam}}\tau/e$ |

#### `2. Specimen Preset`（样品参数）
| 参数名 | 单位 | 物理含义 |
| :--- | :--- | :--- |
| **Material System** | — | 内置 5 种标准材料：Si, TiO₂, Cu, SrTiO₃, Au（同步更新 $Z, A, \rho, E, k_{AB}, \zeta_A, \mu/\rho$） |
| **Effective Atomic Number $Z$** | — | 等效原子序数；越重弹性散射束展宽 $b_{90}$ 越严重 |
| **Effective Atomic Weight $A$** | g/mol | 等效摩尔质量 |
| **Density $\rho$** | g/cm³ | 材料密度 |
| **Specimen Thickness $t$** | nm | 样品厚度；EDS 展宽按 $t^{3/2}$ 增长，且当 $t$ 超过薄箔单次散射阈值时顶部会弹出黄色预警 |
| **EELS Edge Onset Energy $E$** | eV | 所测 EELS 能量损失边起始能量（如等离激元 ~16.7 eV，Si $L_{2,3}$ 99 eV，O $K$ 532 eV） |

---

### 3. 六大功能模块操作与读图说明

1. **Tab 1 (`1. Probe`) — 探针形成**：
   - 查看波长 $\lambda$、当前探针 $d_p$ 及各项（衍射/球差/色差/源尺寸）在总尺寸中的占比。
   - 对数图中的绿色虚线为最小探针对应的最优会聚角 $\alpha_{\mathrm{opt}}$；当 $C_s=C_c=0$ 时，探针随 $\alpha$ 单调减小并提示无内部极小值。
2. **Tab 2 (`2. Resolution`) — 空间分辨率对比**：
   - 左图对比 EDS（红线，$\sqrt{d_p^2 + b_{90}^2}$）与 EELS（绿线，$\sqrt{d_p^2 + d_{50}^2}$）随厚度的变化；
   - 右图展示 EELS 非弹性离域长度 $d_{50} \propto E^{-3/4}$ 随能量损失的变化（低损等离激元模糊大、高能芯能级接近探针极限）。
3. **Tab 3 (`3. EDS Limits`) — EDS 定量与探测极限**：
   - 设置积分像素数 `N_px`（对应总采集时间 $\tau_{\mathrm{total}}$）、特征峰净计数 $I_A, I_B$、背底 $B_A$、$k_{AB}$、$\zeta_A$、质量吸收系数 $(\mu/\rho)_A$ 与探测器出射角 $\theta_{\mathrm{TO}}$。
   - 对比 **Cliff–Lorimer** 与 **$\zeta$-factor（含自吸收修正 $A_{\mathrm{abs}}$）** 的浓度结果；当 $A_{\mathrm{abs}} < 0.90$ 时会提示薄样品近似失效。
   - 查看 $\mathrm{SNR}=3$ 下的最小质量分数 **MMF (wt%)** 与最小可探测质量 **MDM (g)** 随采集时间的 $-1/2$ 幂律下降曲线。
4. **Tab 4 (`4. EELS Limits`) — EELS 测厚、定量与探测极限**：
   - 输入总谱计数 $I_t$、零损失峰 $I_0$、扣背底边计数 $I_k$、低损积分窗 $I_l$ 与背底 $B_k$，计算 $t/\lambda_{\mathrm{in}}$、厚度 $t$、面密度 $N_k$（at/nm²）、估算原子百分比（at%）及 EELS MMF（at%）。
   - 支持勾选 **`Override λ_in`** 手动填入文献经验值（如 Iakoubovskii 2008 的 Si $\sim 150\text{ nm}$）；当 $t/\lambda_{\mathrm{in}} > 1.0$ 时触发多重散射警告。
   - 下方 **Synthetic Plural-Scattering Spectrum Recovery Check** 可拖动真实厚度生成泊松多重散射阶分布并反演验证 log-ratio 公式。
5. **Tab 5 (`5. Map Sim`) — 核壳纳米颗粒二维成像模拟**：
   - 调节视野（FOV）与 EDS/EELS 峰值计数，直观对比真值、EDS 模糊图与 EELS 清晰图（统一成分色标 `0–1.2`）以及中心一维线扫描轮廓。
6. **Tab 6 (`6. Validation`) — 自动化校验、模型边界与竞品对比**：
   - 实时运行 **8 项解析极限与文献基准校验**（全绿 `PASS`）；下方附带模型失效边界总结与 STEM-EELS / STEM-EDS / APT / XPS 对比表。

---

## Part II: English User Manual

### 1. Quick Start

#### Option A: Public Web App (Recommended, Zero Setup)
Open **https://usc-masc534-stem-analytix.streamlit.app** in any modern browser. If the app has gone to sleep due to inactivity, click `Yes, get this app back up!` and wait ~10–20 s.

#### Option B: Local Installation
```bash
git clone https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX.git
cd USC-MASC534-FA26-STEM-AnalytiX
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

---

### 2. Sidebar Controls (Global Microscope & Specimen Parameters)

All changes in the sidebar dynamically update the top 5 KPI metrics and all 6 module tabs:

- **`0. Sample Case Studies`**: One-click loader for three reproducible configurations from `examples/sample_configs.json`:
  1. *Atomic-resolution SrTiO₃ interface (200 kV $C_s$-corrected, thin 15 nm)*
  2. *Thick Cu foil beam broadening regime (200 kV, 80 nm)*
  3. *Low-voltage 80 kV Si plasmon vs. core-loss delocalization*
- **`1. Microscope Preset`**: Choose among 4 presets (200 kV probe-corrected, 80 kV corrected, 300 kV analytical, and 200 kV uncorrected conventional FEG-STEM) or tune $E_0$ (keV), $C_s$ (mm), $C_c$ (mm), $\Delta E$ (eV), $d_{\mathrm{src}}$ (nm), $\alpha$ (mrad), $\beta$ (mrad), $I_{\mathrm{beam}}$ (pA), and pixel dwell time $\tau$ (ms).
- **`2. Specimen Preset`**: Choose from 5 built-in materials (Si, TiO₂, Cu, SrTiO₃, Au) or customize $Z$, $A$ (g/mol), $\rho$ (g/cm³), thickness $t$ (nm), and EELS edge onset $E$ (eV). A warning banner appears automatically whenever $t$ exceeds the thin-foil single-scattering validity limit.

---

### 3. Module-by-Module Guide

1. **`1. Probe` (Module 1 — Probe Formation, Eqs. 1–2):** Computes relativistic wavelength $\lambda$, quadrature probe diameter $d_p$, individual aberration terms, and optimal convergence semi-angle $\alpha_{\mathrm{opt}}$ (green dashed marker). When $C_s = C_c = 0$, the tool reports monotonic diffraction-limited decay without a spurious interior minimum.
2. **`2. Resolution` (Module 2 — EDS vs. EELS Resolution, Eqs. 3–4):** Compares EDS elastic broadening $b_{90} \propto t^{3/2}$ against EELS inelastic delocalization $d_{50} \propto E^{-3/4}$ across thickness and energy loss.
3. **`3. EDS Limits` (Module 3 — Quantification & Rose Limits, Eqs. 5, 6, 9):** Inputs integrated pixel count $N_{\mathrm{px}}$ ($\tau_{\mathrm{total}} = N_{\mathrm{px}}\tau$), net counts $I_A, I_B$, background $B_A$, $k_{AB}$, $\zeta_A$ (kg/m²), $(\mu/\rho)_A$, take-off angle $\theta_{\mathrm{TO}}$, and background factor $h$. Compares Cliff–Lorimer vs. absorption-corrected $\zeta$-factor composition, flags $A_{\mathrm{abs}} < 0.90$, and plots $\mathrm{MMF}$ ($\mathrm{SNR}=3$) vs. acquisition time alongside $A_{\mathrm{abs}}(t)$.
4. **`4. EELS Limits` (Module 4 — Log-Ratio, Areal Density & MMF, Eqs. 7–9):** Computes $t/\lambda_{\mathrm{in}}$, specimen thickness $t$, partial cross section $\sigma_k(\beta,\Delta)$, areal density $N_k$, estimated atomic concentration (at%), and EELS MMF. Supports manual $\lambda_{\mathrm{in}}$ override (e.g., Iakoubovskii *et al.* 2008), warns when $t/\lambda_{\mathrm{in}} > 1.0$ (plural scattering), and verifies Eq. (7) via a synthetic Poisson scattering spectrum generator.
5. **`5. Map Sim` (Module 5 — 2D Core–Shell Composition Simulation):** Convolves a 2D core–shell nanoparticle ground truth with $d_{\mathrm{eff,EDS}}$ and $d_{\mathrm{eff,EELS}}$ plus Poisson shot noise on a shared normalized composition color scale (`0–1.2`), paired with a 1D line-scan profile.
6. **`6. Validation` (Module 6 — Benchmarks, Scope & Competing Methods):** Displays live pass/fail status for 8 analytical and literature checks, explicit model breakdown regimes, and a comparative table across STEM-EELS, STEM-EDS, APT, and XPS/AES.
