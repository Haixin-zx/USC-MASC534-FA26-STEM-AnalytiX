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

## 3. 10 分钟 Walkthrough 视频中英文对照分镜稿 / Bilingual 10-Minute Walkthrough Script

| 时间 / Time | 页面操作 / Live Action | 中文讲解要点 / Chinese Script Notes | English Presentation Script |
| :--- | :--- | :--- | :--- |
| **0:00–1:30** | 首页 KPI + 介绍痛点 | 说明为什么 1 Å 探针不等于 1 Å 成分图：最终由探针、弹性展宽、非弹性离域和计数统计共同决定。 | Introduce why a 1 Å STEM probe does not yield 1 Å elemental maps: resolution and sensitivity are co-governed by probe formation, elastic broadening, delocalization, and counting statistics. |
| **1:30–3:30** | `1. Probe` 切换未校正 vs 校正电镜 | 推导 Eqs. (1)–(2) 衍射 $\alpha^{-1}$ 与球差 $\alpha^3$ 的权衡：演示 `5.2 mrad (0.36 nm)` vs `17.4 mrad (0.13 nm)`。 | Walk through Eqs. (1)–(2): balance diffraction ($\propto \alpha^{-1}$) against spherical aberration ($\propto \alpha^3$), comparing `5.2 mrad (0.36 nm)` uncorrected vs. `17.4 mrad (0.13 nm)` $C_s$-corrected STEM. |
| **3:30–5:30** | `2. Resolution` + `5. Map Sim` 加载 `80 nm Cu` 与 `80 kV Si` | 讲解 Eqs. (3)–(4)：Cu 中 EDS 因 $b_{90}=9.07\text{ nm}$ 严重变糊而 EELS 仅 `0.17 nm`；再演示 16.7 eV 等离激元离域 `1.83 nm`。 | Contrast Eqs. (3)–(4): in `80 nm Cu`, EDS blurs to `9.07 nm` while core-loss EELS stays `0.17 nm` (shown live in `5. Map Sim`); then show low-loss plasmon delocalization (`1.83 nm` at `16.7 eV`). |
| **5:30–7:30** | `3. EDS Limits` (`SrTiO3 100 nm`) + `4. EELS Limits` | 讲解 Eqs. (5)–(9)：软 X 射线自吸收使 Cliff–Lorimer 失效、$\zeta$-factor 修正与 Rose $\mathrm{SNR}=3$ 的 $\tau^{-1/2}$ 极限；演示 EELS 测厚与合成谱反演。 | Demonstrate Eqs. (5)–(9): soft X-ray self-absorption ($A_{\mathrm{abs}}=0.817$) breaking Cliff–Lorimer, $\zeta$-factor recovery, $\tau^{-1/2}$ MMF scaling, EELS log-ratio thickness, and synthetic spectrum recovery. |
| **7:30–9:00** | `6. Validation` 上半部分 | 逐条展示 8 项解析极限与文献基准 [1–12]（全 `PASS`），说明工具的定量可信度。 | Walk through the 8 automated validation checks against analytical asymptotes and primary literature [1–12], establishing quantitative trustworthiness. |
| **9:00–10:00** | `6. Validation` 下半部分 | 讲清模型失效边界（$C_5$ 高阶像差、晶体沟道效应、$t/\lambda_{\mathrm{in}}>1$ 多重散射、电子束损伤）及对比 APT / XPS。 | Conclude with breakdown regimes ($C_5$, crystalline channeling, plural scattering at $t/\lambda_{\mathrm{in}}>1$, radiation damage) and trade-offs vs. APT and XPS/AES. |
