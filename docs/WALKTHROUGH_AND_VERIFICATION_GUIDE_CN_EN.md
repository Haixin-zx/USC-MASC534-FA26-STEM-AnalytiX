# STEM-AnalytiX 物理验证、排查与 10 分钟视频录制指导（中英文双语 / Bilingual Verification & Walkthrough Guide）

- **公网在线版 / Live Public App:** https://usc-masc534-stem-analytix.streamlit.app
- **GitHub 仓库 / Repository:** https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX

---

## 第一部分：简体中文详细验证与答辩准备指导

### 1. 自动化验证（交付前必跑）

在仓库根目录执行以下命令，确保物理引擎与页面无回归异常：

```bash
cd /Volumes/personal_folder/NAS_Documents/GBZ/MLH0166/USC-MASC534-FA26-STEM-AnalytiX
python3 -m unittest discover -s tests -v
```
**预期结果**：`Ran 10 tests ... OK`（覆盖相对论波长、纯衍射极限、最优 $\alpha_{\mathrm{opt}}$ 极值、$b_{90} \propto t^{3/2}$、$d_{50} \propto E^{-3/4}$、Cliff–Lorimer 与 $\zeta$-factor 一致性、合成谱厚度反演、以及全部 8 项 Validation 检查）。

---

### 2. 线上/本地逐模块物理检验清单（确保界面计算 100% 可信）

打开 **https://usc-masc534-stem-analytix.streamlit.app**，按顺序执行以下 6 组验证动作：

#### 检验 1：探针形成与球差代价（Tab 1）
1. 选 `Uncorrected Conventional FEG-STEM (200 kV)`（$C_s = 1.2\text{ mm}$）：
   - **预期**：$\lambda = 2.508\text{ pm}$，$\alpha_{\mathrm{opt}} \approx 5.2\text{ mrad}$，$d_{p,\min} \approx 0.357\text{ nm}$；若强行把 $\alpha$ 拉到 `22 mrad`，探针会因 $C_s\alpha^3$ 暴涨至 `12.78 nm`。
2. 切回 `Aberration-Corrected STEM (200 kV)`（$C_s = 0.005\text{ mm}$）：
   - **预期**：$\alpha_{\mathrm{opt}} \approx 17.4\text{ mrad}$，$d_{p,\min} \approx 0.127\text{ nm}$（进入亚埃/近埃尺度）。
3. 把 $C_s$、$C_c$ 均设为 `0`：
   - **预期**：蓝色总探针曲线贴合红色衍射虚线 `0.6λ/α` 单调下降，顶部不再显示虚假的内部最优角。

#### 检验 2：为什么“探针小 ≠ 成分图清晰”（Tab 2 & Tab 5）
1. 在左侧 `0. Sample Case Studies` 选择 **`Thick Cu foil beam broadening regime (200 kV, 80 nm)`**：
   - **预期**：探针仍只有 `~0.14 nm`，但 $b_{90}$ 飙升到 **`~9.1 nm`**，顶部弹出**单次散射失效黄色预警**；
   - 切到 **Tab 5 (`5. Map Sim`)**：中间 EDS 图核壳纳米颗粒整颗模糊、一维红线峰值被压低并严重拖尾；右侧 EELS 图（$d_{\mathrm{eff}} \approx 0.16\text{ nm}$）依然锐利还原真值。
2. 在左侧选 **`Low-voltage 80 kV Si plasmon vs core-loss delocalization`**：
   - 先看 `E = 99 eV`（Si $L_{2,3}$），再把 `E` 改成 `16.7 eV`（Si 等离激元）：
   - **预期**：$d_{50} \propto E^{-3/4}$ 立刻暴涨到 **`> 1.5 nm`**，证明“低能损失 EELS 也会因为量子离域而变糊”。

#### 检验 3：EDS 自吸收与计数统计（Tab 3）
1. 选 `Strontium Titanate (SrTiO3)`（$(\mu/\rho)_A = 2800\text{ cm}^2/\text{g}$），将厚度 $t$ 拉到 `100 nm`：
   - **预期**：$A_{\mathrm{abs}}$ 跌破 `0.90` 并弹出吸收警告；$\zeta$-factor 修正后浓度显著高于未修正值，说明厚样品必须修正软 X 射线自吸收。
2. 保持条件不变，把 `Integrated Pixels (N_px)` 从 `100` 增至 `400`（总剂量扩大 4 倍）：
   - **预期**：`MMF (SNR = 3)` 严格按 $D_e^{-1/2}$ **减半**。

#### 检验 4：EELS 厚度反演与多重散射阈值（Tab 4）
1. 默认 `I_t = 1.45e6`, `I_0 = 1.00e6` → $t/\lambda_{\mathrm{in}} = 0.372$，$t \approx 38.6\text{ nm}$。
2. 把 `I_t` 提高到 `3.5e6` → $t/\lambda_{\mathrm{in}} = 1.253 > 1.0$，立刻弹出多重散射预警。
3. 勾选 `Override λ_in` 输入 `150`（Iakoubovskii 2008 对 Si 200 kV 基准）→ 厚度和 MMF 实时按比例更新。
4. 拖动下方合成谱厚度滑块到 `50 nm` → 确认柱状图标题 `Recovered t = 50.00 nm` 零误差。

#### 检验 5：文献校验面板（Tab 6）
- 打开 **`6. Validation`**：确认 **8 行校验状态全部为 `PASS`**。

---

### 3. 10 分钟 Walkthrough 视频分镜提纲（直接照着录，稳拿 20% 视频分）

课程明确要求：**不能只演示界面操作，必须面向材料研究生讲透物理机制与假设边界**。建议按以下节奏控制在 **9:30–10:00**：

| 时间段 | 画面操作 | 口头讲解重点 |
| :--- | :--- | :--- |
| **0:00–1:30** | 展示首页标题 + 顶部 KPI | 提出科学痛点：为什么 1 Å 探针拍出的 EDS/EELS 图往往只有几纳米分辨率？引出四大物理因素（探针、弹性展宽、非弹性离域、计数统计）。 |
| **1:30–3:30** | **Tab 1 (`1. Probe`)** 切换未校正 vs $C_s$ 校正 | 讲解 Eqs. (1)–(2)：衍射 $\alpha^{-1}$ 与球差 $\alpha^3$ 的权衡、$\alpha_{\mathrm{opt}}$ 的物理意义，对比 `5.2 mrad (0.36 nm)` vs `17.4 mrad (0.13 nm)`。 |
| **3:30–5:30** | **Tab 2 (`2. Resolution`) + Tab 5 (`5. Map Sim`)** 一键加载 `80 nm Cu` 案例 | 讲解 Eqs. (3)–(4)：EDS 受 $b_{90} \propto Z t^{3/2}/E_0$ 支配；EELS 避开高角弹性散射但受量子离域 $d_{50} \propto E^{-3/4}$ 限制（演示 `931 eV` vs `16.7 eV`），并用 Tab 5 二维核壳图直观收尾。 |
| **5:30–7:30** | **Tab 3 (`3. EDS Limits`) + Tab 4 (`4. EELS Limits`)** | 讲解 Eqs. (5)–(9)：Cliff–Lorimer 为何在厚样品/软 X 射线下因自吸收 $A_{\mathrm{abs}}$ 失效；$\zeta$-factor 与 Rose ($\mathrm{SNR}=3$) 如何定量算出 `MMF`/`MDM`；演示 EELS log-ratio 测厚、合成谱反演与 `t/λ > 1` 警告。 |
| **7:30–9:00** | **Tab 6 (`6. Validation`)** | 逐行说明 8 项解析极限与文献基准 [1–12] 验证结果（全 `PASS`），强调预测可信度。 |
| **9:00–10:00** | **Tab 6 下半部分（局限与竞品表）** | 讲清模型在何处失效（高阶像差 $C_5$、晶体电子沟道效应、$t > \lambda_{\mathrm{in}}$ 多重散射、电子束损伤上限），并对比 STEM-EELS / STEM-EDS / APT / XPS 的适用场景。 |

---

## Part II: English Verification & 10-Minute Walkthrough Script Guide

### 1. Automated Verification

Run the unit-test suite before final submission:
```bash
cd /Volumes/personal_folder/NAS_Documents/GBZ/MLH0166/USC-MASC534-FA26-STEM-AnalytiX
python3 -m unittest discover -s tests -v
```
Expected output: `Ran 10 tests ... OK` (testing Eqs. 1–9 scaling, asymptotic limits, synthetic EELS recovery, simulation shapes, and all 8 validation benchmarks).

---

### 2. Interactive Verification Checklist (on https://usc-masc534-stem-analytix.streamlit.app)

1. **Tab 1 (`1. Probe`):** Switch between `Uncorrected Conventional FEG-STEM (200 kV)` ($d_{p,\min} = 0.357\text{ nm}$ at $\alpha_{\mathrm{opt}} = 5.2\text{ mrad}$) and `Aberration-Corrected STEM (200 kV)` ($d_{p,\min} = 0.127\text{ nm}$ at $\alpha_{\mathrm{opt}} = 17.4\text{ mrad}$). Setting $C_s = C_c = 0$ removes the interior minimum and tracks the pure diffraction limit $0.6\lambda/\alpha$.
2. **Tab 2 (`2. Resolution`) & Tab 5 (`5. Map Sim`):** Load `Thick Cu foil beam broadening regime (200 kV, 80 nm)` from `0. Sample Case Studies`. Verify the single-scattering warning triggers, $b_{90} \approx 9.1\text{ nm}$ blurs the simulated EDS core–shell map while core-loss EELS remains sharp, and lowering EELS energy loss from `931 eV` to `16.7 eV` expands $d_{50}$ beyond `1.5 nm`.
3. **Tab 3 (`3. EDS Limits`):** Select `SrTiO3` and increase thickness to `100 nm` to observe $A_{\mathrm{abs}} < 0.90$ triggering the thin-film breakdown warning and diverging raw vs. absorption-corrected $\zeta$-factor composition. Increasing `N_px` by $4\times$ halves $\mathrm{MMF}$ ($\propto D_e^{-1/2}$).
4. **Tab 4 (`4. EELS Limits`):** Set $I_t = 3.5\times 10^6$ ($I_0 = 10^6$) to trigger the plural-scattering warning ($t/\lambda_{\mathrm{in}} > 1.0$), toggle `Override λ_in` to test `150 nm` (Iakoubovskii *et al.* 2008 for 200 kV Si), and slide synthetic thickness to confirm exact log-ratio recovery.
5. **Tab 6 (`6. Validation`):** Confirm all **8 benchmark checks report `PASS`**.

---

### 3. 10-Minute Walkthrough Video Script Outline (English Presentation Plan)

1. **0:00–1:30 — Scientific Motivation:** Why atomic-sized STEM probes do not guarantee atomic-resolution elemental maps; non-specialist parameter choices vs. quantitative prediction of spatial resolution and detection limits.
2. **1:30–3:30 — Probe Formation (`1. Probe`, Eqs. 1–2):** Relativistic wavelength $\lambda$, quadrature trade-off between diffraction ($\alpha^{-1}$) and spherical/chromatic aberrations ($\alpha^3, \alpha$), demonstrated live between uncorrected and $C_s$-corrected 200 kV presets.
3. **3:30–5:30 — Beam Broadening vs. Delocalization (`2. Resolution` & `5. Map Sim`, Eqs. 3–4):** Contrast $b_{90} \propto Z t^{3/2}/E_0$ in EDS with quantum delocalization $d_{50} \propto E^{-3/4}$ in EELS using the `80 nm Cu` case study and 2D core–shell simulation.
4. **5:30–7:30 — Quantitative Spectroscopy & Rose Limits (`3. EDS Limits` & `4. EELS Limits`, Eqs. 5–9):** Explain Cliff–Lorimer vs. $\zeta$-factor self-absorption ($A_{\mathrm{abs}}$), $\mathrm{MMF}/\mathrm{MDM}$ dose scaling ($\mathrm{SNR}=3$), EELS log-ratio thickness, and synthetic spectrum recovery.
5. **7:30–9:00 — Quantitative Validation (`6. Validation`):** Walk through the 8 analytical-limit and literature-benchmark checks [1–12].
6. **9:00–10:00 — Breakdown Regimes & Competing Techniques:** Discuss $C_5$/higher-order aberrations, crystalline electron channeling, plural scattering ($t/\lambda_{\mathrm{in}} > 1$), beam-damage caps, and when to choose STEM-EELS, STEM-EDS, APT, or XPS/AES.
