# STEM-AnalytiX 使用说明与计算示例（中英文对照 / Bilingual User Manual & Worked Examples）

- **公网在线版 / Live Public App:** https://usc-masc534-stem-analytix.streamlit.app
- **GitHub 仓库 / Repository:** https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX
- **课程 / Course:** USC MASC 534 – Materials Characterization (Fall 2026)

---

## 1. 启动方式 / Quick Start

| 项目 / Item | 中文说明 | English Instructions |
| :--- | :--- | :--- |
| **公网访问 / Web App** | 直接打开 https://usc-masc534-stem-analytix.streamlit.app；若页面休眠，点击 `Yes, get this app back up!` 等待 10–20 秒。 | Open https://usc-masc534-stem-analytix.streamlit.app directly. If asleep, click `Yes, get this app back up!` and wait 10–20 s. |
| **本地运行 / Local Run** | `git clone https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX.git`<br>`cd USC-MASC534-FA26-STEM-AnalytiX && pip install -r requirements.txt`<br>`streamlit run app.py` | `git clone https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX.git`<br>`cd USC-MASC534-FA26-STEM-AnalytiX && pip install -r requirements.txt`<br>`streamlit run app.py` |
| **单测验证 / Unit Tests** | `python3 -m unittest discover -s tests -v`（应返回 10/10 PASS） | `python3 -m unittest discover -s tests -v` (expected: 10/10 PASS) |

---

## 2. 侧边栏全局参数说明 / Sidebar Parameter Reference

左侧边栏的任意调整都会实时更新顶部 5 张 KPI 指标卡和全部 6 个模块标签页。  
*Every change in the sidebar dynamically updates the top 5 KPI cards and all 6 module tabs.*

### 2.1 `0. Sample Case Studies`（可复现案例库 / Reproducible Presets）

| 选项 / Preset | 中文用途 | English Purpose |
| :--- | :--- | :--- |
| `Atomic-resolution SrTiO3 interface (200 kV, 15 nm)` | 薄氧化物界面：探针主导高分辨对比 | Thin oxide interface: sub-nm resolution benchmark |
| `Thick Cu foil beam broadening regime (200 kV, 80 nm)` | 厚铜箔：触发弹性展宽预警与 EDS 模糊对比 | Thick Cu foil: triggers single-scattering warning & EDS blur |
| `Low-voltage 80 kV Si plasmon vs core-loss delocalization` | 80 kV 低压 Si：用于对比低损等离激元 vs 芯能级离域 | Low-voltage 80 kV Si: plasmon vs. core-loss delocalization |

### 2.2 `1. Microscope Preset` & `2. Specimen Preset`（电镜与样品参数表 / Microscope & Specimen Parameters）

| 参数 / Parameter | 单位 / Unit | 中文说明 | English Description |
| :--- | :--- | :--- | :--- |
| $E_0$ (Accelerating Voltage) | keV | 加速电压；决定波长 $\lambda$ 与束展宽 $b_{90}$ | Accelerating energy; governs $\lambda$ and broadening $b_{90}$ |
| $C_s$ (Spherical Aberration) | mm | 物镜球差系数；未校正 `1.2 mm`，校正后 `0.002–0.005 mm` | Spherical aberration ($1.2\text{ mm}$ uncorr., $0.002\text{–}0.005\text{ mm}$ corr.) |
| $C_c$ (Chromatic Aberration) | mm | 物镜色差系数；与 $\Delta E/E_0$ 共同影响探针尺寸 | Chromatic aberration coupling with $\Delta E/E_0$ |
| $\Delta E$ (Energy Spread) | eV | 电子源能量色散（Cold-FEG ~0.35 eV，Schottky ~0.7–0.8 eV） | Gun energy spread (~0.35 eV monochromated/Cold-FEG, ~0.7–0.8 eV Schottky) |
| $d_{\mathrm{src}}$ (Source Size) | nm | 电子源几何缩影尺寸 | Effective demagnified source diameter |
| $\alpha$ (Convergence Angle) | mrad | 探针会聚半角；过小受衍射限制，过大受 $C_s\alpha^3$ 限制 | Probe convergence semi-angle balancing diffraction vs. aberrations |
| $\beta$ (EELS Collection Angle) | mrad | EELS 收集半角；影响 $\lambda_{\mathrm{in}}$ 与部分截面 $\sigma_k$ | EELS collection semi-angle governing $\lambda_{\mathrm{in}}$ and $\sigma_k$ |
| $I_{\mathrm{beam}}, \tau$ | pA, ms | 探针束流与单像素驻留时间；决定剂量 $D_e = I_{\mathrm{beam}}\tau/e$ | Beam current & pixel dwell time setting dose $D_e = I_{\mathrm{beam}}\tau/e$ |
| $Z, A, \rho, t$ | —, g/mol, g/cm³, nm | 样品等效原子序数、摩尔质量、密度与厚度 | Effective atomic number, atomic weight, mass density, and thickness |
| $E$ (EELS Edge Onset) | eV | 所测 EELS 能量损失起始能量（等离激元 ~16.7 eV，Si $L$ 99 eV） | EELS energy-loss onset (e.g., 16.7 eV plasmon, 99 eV Si $L_{2,3}$) |

---

## 3. 六大模块操作指南 / Module-by-Module Guide

| 模块 / Tab | 中文操作与读图要点 | English Usage & Output Interpretation |
| :--- | :--- | :--- |
| **`1. Probe`** | 对比 `Uncorrected` 与 `Cs-Corrected` 预设；绿虚线为 $\alpha_{\mathrm{opt}}$，红实线为当前 $\alpha$。若 $C_s=C_c=0$，曲线单调逼近 $d_{\mathrm{src}}$。 | Compare `Uncorrected` vs. `Cs-Corrected` presets; green dashed line marks $\alpha_{\mathrm{opt}}$, red solid line marks current $\alpha$. When $C_s=C_c=0$, $d_p$ decays monotonically toward $d_{\mathrm{src}}$. |
| **`2. Resolution`** | 左图对比 EDS（$\sqrt{d_p^2+b_{90}^2}$）与 EELS（$\sqrt{d_p^2+d_{50}^2}$）随厚度变化；右图看 $d_{50} \propto E^{-3/4}$。 | Left plot compares EDS vs. EELS resolution vs. thickness $t$; right plot shows EELS delocalization $d_{50} \propto E^{-3/4}$ across energy loss $E$. |
| **`3. EDS Limits`** | 设积分像素 `N_px`（$\tau_{\mathrm{total}}=N_{\mathrm{px}}\tau$）、净计数 $I_A, I_B$ 与背底 $B_A$；比较 Cliff–Lorimer 与含吸收 $A_{\mathrm{abs}}$ 的 $\zeta$-factor，查看 $\mathrm{SNR}=3$ 的 MMF/MDM。 | Set integrated pixels `N_px` ($\tau_{\mathrm{total}}=N_{\mathrm{px}}\tau$), net counts $I_A, I_B$, and background $B_A$; compare Cliff–Lorimer vs. absorption-corrected $\zeta$-factor and Rose ($\mathrm{SNR}=3$) MMF/MDM curves. |
| **`4. EELS Limits`** | 输入 $I_t, I_0, I_k, I_l, B_k$ 反演厚度 $t$、面密度 $N_k$、浓度 $\mathrm{at\%}$ 与 EELS MMF；支持勾选 `Override λ_in`，并用下方合成谱测试 log-ratio 反演。 | Input $I_t, I_0, I_k, I_l, B_k$ to compute $t$, $N_k$, estimated at%, and EELS MMF; supports `Override λ_in` (e.g., Iakoubovskii 2008) and synthetic Poisson spectrum recovery. |
| **`5. Map Sim`** | 统一成分色标 `0–1.2` 对比核壳真值、EDS 模糊图与 EELS 清晰图，以及中心一维线扫描轮廓。 | Normalized `0–1.2` composition maps comparing ground truth, EDS map, and EELS map alongside a 1D center line-scan profile. |
| **`6. Validation`** | 实时查看 8 项解析极限与文献基准校验（全部 `PASS`）、模型失效边界与竞品技术对比表。 | Live table of 8 analytical & literature checks (`PASS`), explicit model breakdown regimes, and competing-technique comparison. |

---

## 4. 详细计算与测试示例演示 / Detailed Worked Calculation & Test Examples

以下全部示例均基于实际物理引擎精确算得，你可在网页端直接复现对照。  
*All worked examples below are computed directly by `stem_analytix` and can be reproduced step-by-step in the live app.*

### 示例 1：默认基准计算（200 kV 球差校正 STEM + 30 nm Si）/ Example 1: Default 200 kV Cs-Corrected STEM on 30 nm Si

- **输入参数 / Inputs:** `Aberration-Corrected STEM (200 kV)` ($E_0 = 200\text{ keV}, C_s = 0.005\text{ mm}, C_c = 1.2\text{ mm}, \Delta E = 0.7\text{ eV}, d_{\mathrm{src}} = 0.05\text{ nm}, \alpha = 22.0\text{ mrad}, \beta = 30.0\text{ mrad}, I_{\mathrm{beam}} = 50\text{ pA}, \tau = 50\text{ ms}$) + `Silicon (Si)` ($Z=14, A=28.085, \rho=2.33\text{ g/cm}^3, t=30\text{ nm}, E=99\text{ eV}$).
- **分步计算与界面核对 / Step-by-Step Calculation & UI Check:**
  1. **Eq. (1) 电子波长 / Wavelength:**  
     $$\lambda = \frac{h}{\sqrt{2m_0 e V(1 + eV/2m_0c^2)}} = 2.5079\text{ pm} \quad (\text{KPI: } 2.508\text{ pm})$$
  2. **Eq. (2) 探针各项 / Probe Quadrature:**  
     - $d_{\mathrm{diff}} = 0.6 \times 0.0025079 / 0.022 = 0.0684\text{ nm}$
     - $d_{C_s} = 5\times 10^3\text{ nm} \times 0.022^3 = 0.0532\text{ nm}$
     - $d_{C_c} = 1.2\times 10^6\text{ nm} \times 0.022 \times (0.7 / 200000) = 0.0924\text{ nm}$
     - $d_p = \sqrt{0.0684^2 + 0.0532^2 + 0.0924^2 + 0.05^2} = 0.1362\text{ nm}$ (Optimum: $d_{p,\min} = 0.1265\text{ nm}$ at $\alpha_{\mathrm{opt}} = 17.43\text{ mrad}$)
  3. **Eqs. (3)–(4) 空间分辨率 / Effective Spatial Resolution:**  
     - $F_r(200\text{ keV}) = (1 + 200/511)/(1 + 200/1022) = 1.1637$
     - $b_{90} = 0.20 \times 1.1637 \times (14/200) \times \sqrt{2.33/28.085} \times 30^{1.5} = 0.771\text{ nm}$
     - $d_{50} = 17.0 / 99^{0.75} = 0.542\text{ nm}$
     - $d_{\mathrm{eff,EDS}} = \sqrt{0.1362^2 + 0.771^2} = 0.783\text{ nm}$ vs. $d_{\mathrm{eff,EELS}} = \sqrt{0.1362^2 + 0.542^2} = 0.559\text{ nm}$
  4. **Tab 3 EDS 定量与极限 / EDS Quant & Limits** ($N_{\mathrm{px}}=400 \Rightarrow \tau_{\mathrm{total}}=20\text{ s}, D_e = 6.24\times 10^9\text{ e}^-, I_A=250, I_B=750, B_A=80, k_{AB}=1.0, \zeta_A=500\text{ kg/m}^2, \mu/\rho=350\text{ cm}^2/\text{g}$):  
     - Cliff–Lorimer: $C_A = 250 / (250 + 750) = 25.00\text{ wt\%}$
     - Absorption factor: $A_{\mathrm{abs}} = 0.9964 \Rightarrow \zeta\text{-factor } C_A = 28.75\text{ wt\%}$ ($\mathrm{Raw}: 28.65\text{ wt\%}$)
     - Rose limit ($\mathrm{SNR}=3$): $S_{\min} = 31.83\text{ counts} \Rightarrow \mathrm{MMF} = 3.65\text{ wt\%},\ \mathrm{MDM} = 1.23\times 10^{-21}\text{ g}$
  5. **Tab 4 EELS 定量与极限 / EELS Quant & Limits** ($I_t=1.45\times 10^6, I_0=1.00\times 10^6, I_k=4500, I_l=1.15\times 10^6, B_k=1200, \Delta=50\text{ eV}, h=2.5$):  
     - Malis $\lambda_{\mathrm{in}} = 103.9\text{ nm}$, $t/\lambda_{\mathrm{in}} = \ln(1.45) = 0.372 \Rightarrow t = 38.6\text{ nm}$
     - $\sigma_k = 3.45\times 10^{-19}\text{ cm}^2 \Rightarrow N_k = 113.44\text{ at/nm}^2$ (`Est: 5.88 at%`), $\mathrm{MMF} = 0.221\text{ at\%}$

---

### 示例 2：厚铜箔 vs 薄界面对比测试（200 kV, 80 nm Cu）/ Example 2: Thick Cu Foil Test (200 kV, 80 nm)

- **操作 / Action:** 在 `0. Sample Case Studies` 选择 **`Thick Cu foil beam broadening regime (200 kV, 80 nm)`**。
- **中文预期结果：** 探针仍仅 `0.136 nm`，但 $b_{90}$ 飙升至 **`9.07 nm`**，顶部弹出单次散射失效黄色预警；而 `Cu L2,3` ($931\text{ eV}$) 离域仅 **`0.101 nm`**，EELS 有效分辨率保持 **`0.169 nm`**。切到 **`5. Map Sim`** 可见 EDS 核壳图像严重模糊拖尾，EELS 仍边界锐利。
- **English Expected Output:** Probe stays `0.136 nm`, while $b_{90}$ surges to **`9.07 nm`** (triggering the single-scattering warning). Meanwhile `Cu L2,3` ($931\text{ eV}$) has $d_{50} = 0.101\text{ nm}$, keeping $d_{\mathrm{eff,EELS}} = 0.169\text{ nm}$. In **`5. Map Sim`**, the EDS map blurs severely whereas EELS preserves sharp core–shell edges.

---

### 示例 3：未校正球差对比与软 X 射线自吸收测试 / Example 3: Uncorrected Lens & Soft X-Ray Absorption Test

1. **球差对比 / Spherical Aberration Test:** 切换至 `Uncorrected Conventional FEG-STEM (200 kV)`（$C_s = 1.2\text{ mm}$）：
   - 在 $\alpha = 22\text{ mrad}$ 时球差项使 $d_p$ 恶化至 **`12.779 nm`**；软件求得最优会聚角降至 **`α_opt = 5.18 mrad`**（$d_{p,\min} = 0.3572\text{ nm}$）。
   - *At $\alpha=22\text{ mrad}$, $C_s\alpha^3$ inflates $d_p$ to `12.779 nm`; optimizing $\alpha$ lowers it to **`5.18 mrad`** ($d_{p,\min} = 0.3572\text{ nm}$).*
2. **自吸收修正测试 / Self-Absorption Test:** 选 `Strontium Titanate (SrTiO3)`（$\mu/\rho = 2800\text{ cm}^2/\text{g}$），设 $t = 100\text{ nm}$：
   - **Tab 3** 显示 $A_{\mathrm{abs}} = 0.817 < 0.90$ 并触发薄样品假设失效警告；未修正 `ζ` 浓度为 `4.07 wt%`，自吸收修正后提升至 `4.98 wt%`（相对校正约 `+22%`）。
   - *In Tab 3, $A_{\mathrm{abs}} = 0.817 < 0.90$ triggers the thin-film breakdown warning, raising the $\zeta$-factor estimate from `4.07 wt%` (raw) to `4.98 wt%` (absorption-corrected, `+22%` correction).*
3. **低压 EELS 离域测试 / Low-Voltage Delocalization Test:** 选案例 `Low-voltage 80 kV Si`，对比 `E = 99 eV` ($d_{50} = 0.482\text{ nm}$) 与等离激元 `E = 16.7 eV` ($d_{50} = 1.832\text{ nm}$)，验证低能损失导致的空间模糊。
   - *Under the `80 kV Si` case, lowering $E$ from `99 eV` ($d_{50} = 0.482\text{ nm}$) to the `16.7 eV` plasmon ($d_{50} = 1.832\text{ nm}$) demonstrates ~3.8× worse inelastic blur.*
