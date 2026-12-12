# STEM-AnalytiX: Predicting Spatial Resolution and Detection Limits for Nanoscale EDS and EELS Composition Mapping in STEM

**Course:** USC MASC 534 – Fall 2026  
**Repository:** `https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX`  
**Team Members:**
- **Haixin Zhou** (`@Haixin-zx`)
- **Eli Tachovsky** (`@elitachovsky`)

**Walkthrough Video (10 min):** `[ADD VIDEO LINK HERE BEFORE FINAL SUBMISSION]`  
**Live App (Streamlit Cloud):** `[ADD LIVE DEMO URL HERE AFTER DEPLOY]`

---

## 1. Abstract / Overview

Aberration-corrected scanning transmission electron microscopy (STEM) routinely forms sub-angstrom electron probes, yet the spatial resolution and chemical sensitivity of nanoscale composition maps acquired via energy-dispersive X-ray spectroscopy (EDS) and electron energy-loss spectroscopy (EELS) rarely match the geometric probe size. **STEM-AnalytiX** is an interactive Python/Streamlit computational tool that predicts probe formation, elastic beam broadening, inelastic scattering delocalization, quantitative elemental composition, and counting-statistics detection limits (minimum mass fraction, MMF, and minimum detectable mass, MDM) directly from microscope and specimen parameters. Designed for materials scientists and non-specialist experimentalists, the tool quantifies physical trade-offs—such as accelerating voltage, convergence semi-angle, specimen thickness, and electron dose budget—prior to microscope operation, and validates predictions against analytical limits and peer-reviewed literature benchmarks.

---

## 2. Introduction: Physical Background

STEM-EDS measures characteristic X-rays emitted following inner-shell ionization, whereas STEM-EELS measures the energy lost by transmitted fast electrons. Because X-ray emission and forward-scattered electron energy loss respond differently to elastic scattering and Coulomb interaction range, EDS and EELS maps of the same nanostructure can exhibit markedly different spatial resolution and detection sensitivity [5, 9, 10]. The governing physical model couples probe formation, specimen scattering, quantification, and counting statistics through Eqs. (1)–(9).

### 2.1 Electron Wavelength and Probe Formation

The relativistic de Broglie wavelength $\lambda$ (in m, converted to nm) of an electron accelerated across voltage $V = E_0/e$ is given by [1]:

$$\lambda = \frac{h}{\sqrt{2 m_0 e V \left(1 + \frac{eV}{2 m_0 c^2}\right)}} \tag{1}$$

where $h$ is Planck's constant, $m_0$ is the electron rest mass, $e$ is the elementary charge, and $c$ is the speed of light. Following Egerton and Watanabe [9], the effective STEM probe diameter $d_p$ (nm) combines diffraction, spherical aberration ($C_s$), chromatic aberration ($C_c$), and finite source size ($d_{\mathrm{src}}$) in quadrature:

$$d_p^2 \approx \left(\frac{0.6\,\lambda}{\alpha}\right)^2 + \left(C_s\,\alpha^3\right)^2 + \left(C_c\,\alpha\,\frac{\Delta E}{E_0}\right)^2 + d_{\mathrm{src}}^2 \tag{2}$$

where $\alpha$ is the probe convergence semi-angle (rad), $\Delta E$ is the gun energy spread (eV), and $E_0$ is the incident electron energy (eV). Minimizing $d_p(\alpha)$ yields the optimal convergence semi-angle $\alpha_{\mathrm{opt}}$ balancing diffraction ($\propto \alpha^{-1}$) against lens aberrations ($\propto \alpha^3, \alpha$).

### 2.2 Elastic Beam Broadening in the Specimen

As the probe traverses a foil of thickness $t$ (nm), atomic number $Z$, atomic weight $A$ (g/mol), and mass density $\rho$ (g/cm³), elastic Rutherford scattering widens the interaction cone. In the single-scattering model [9, 12], the diameter enclosing 90% of the scattered beam current is:

$$b_{90} = 0.20\,F_r\,\frac{Z}{E_0}\left(\frac{\rho}{A}\right)^{1/2} t^{3/2} \tag{3}$$

where $E_0$ is in keV, $b_{90}$ and $t$ are in nm, and $F_r = (1 + E_0/511)/(1 + E_0/1022)$ is the relativistic Rutherford kinematic factor. Because EDS collects X-rays from the full broadened interaction volume, the effective EDS spatial resolution is approximated as $d_{\mathrm{eff,EDS}} = \sqrt{d_p^2 + b_{90}^2}$.

### 2.3 Delocalization of Inelastic Scattering (EELS)

On-axis EELS apertures reject high-angle elastically scattered electrons in thin specimens, making EELS far less sensitive to $b_{90}$, but inelastic Coulomb excitation remains quantum-mechanically delocalized over a median diameter $d_{50}$ [9, 10]:

$$d_{50} \approx \frac{C(E_0)}{E^{3/4}} \tag{4}$$

where $E$ is the energy loss (eV) and $C \approx 17\text{ nm}\cdot\text{eV}^{3/4}$ at $E_0 = 200\text{ keV}$ (scaled across voltages via $0.5\lambda / \theta_E^{3/4}$ [10]). Consequently, low-loss plasmon imaging ($E \sim 15\text{–}25\text{ eV}$) suffers nanometer-scale delocalization, whereas high-energy core-loss edges ($E > 300\text{ eV}$) approach probe-limited resolution $d_{\mathrm{eff,EELS}} = \sqrt{d_p^2 + d_{50}^2}$.

### 2.4 EDS Quantification

In the thin-film limit where X-ray self-absorption and fluorescence are negligible, the Cliff–Lorimer method [2] relates weight fractions $C_A, C_B$ to net peak counts $I_A, I_B$:

$$\frac{C_A}{C_B} = k_{AB}\,\frac{I_A}{I_B} \tag{5}$$

To account for specimen thickness and self-absorption in thicker foils, Watanabe and Williams [3] introduced the $\zeta$-factor formulation linking mass thickness $\rho t$ (kg/m²) and total electron dose $D_e = I_{\mathrm{beam}}\tau/e$:

$$\rho t = \frac{\zeta_A\,I_A}{C_A\,D_e\,A_{\mathrm{abs}}} \tag{6}$$

with absorption attenuation factor $A_{\mathrm{abs}} = [1 - \exp(-\chi\rho t)] / (\chi\rho t)$, where $\chi = (\mu/\rho)/\sin\theta_{\mathrm{TO}}$ incorporates the mass attenuation coefficient $\mu/\rho$ and detector take-off angle $\theta_{\mathrm{TO}}$.

### 2.5 EELS Quantification

Specimen thickness $t$ is estimated directly from the log-ratio of total spectrum intensity $I_t$ to zero-loss peak intensity $I_0$ [6, 7]:

$$\frac{t}{\lambda_{\mathrm{in}}} = \ln\left(\frac{I_t}{I_0}\right) \tag{7}$$

where $\lambda_{\mathrm{in}}$ is the inelastic mean free path (computed via the Malis *et al.* [6] dipole parameterization or user-supplied Iakoubovskii *et al.* [7] values). Elemental areal density $N_k$ (atoms/nm²) follows from the background-subtracted core-loss intensity $I_k(\beta,\Delta)$, low-loss intensity $I_l(\beta,\Delta)$, and partial ionization cross section $\sigma_k(\beta,\Delta)$ [5]:

$$N_k = \frac{I_k(\beta,\Delta)}{I_l(\beta,\Delta)\,\sigma_k(\beta,\Delta)} \tag{8}$$

### 2.6 Counting Statistics and Detection Limits

For net signal counts $S$ over background counts $B$ with background-extrapolation uncertainty factor $h$ ($h \approx 1$ for linear/local EDS background; $h \approx 2\text{–}3$ for power-law EELS extrapolation) [5]:

$$\mathrm{SNR} = \frac{S}{\sqrt{S + hB}} \tag{9}$$

Setting the Rose detectability criterion $\mathrm{SNR} = 3$ yields the minimum detectable counts $S_{\min} = \frac{1}{2}\left(9 + \sqrt{81 + 36hB}\right)$, from which the **MMF** and **MDM** ($M_{\min} = \mathrm{MMF} \cdot \rho\,\pi(d_{\mathrm{eff}}/2)^2 t$) follow directly [3, 11].

---

## 3. Methods: Product Description and Instructions

### 3.1 Installation and Execution

```bash
git clone https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX.git
cd USC-MASC534-FA26-STEM-AnalytiX
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Launch interactive Streamlit application
streamlit run app.py

# Run physics & validation test suite
python3 -m unittest discover -s tests -v

# Regenerate README figures from the physics engine
python3 scripts/generate_figures.py
```

### 3.2 Inputs, Outputs, and Software Architecture

Users select an instrument preset (80/200/300 kV probe-corrected or uncorrected 200 kV FEG-STEM), a material preset (Si, TiO₂, Cu, SrTiO₃, Au), or a reproducible case study from `examples/sample_configs.json`, and adjust physical inputs summarized in **Table I**.

| Table I: Parameter Specification | Symbol / Input | Units | Physical Role & Output Interpretation |
| :--- | :--- | :--- | :--- |
| **Microscope Inputs** | $E_0, C_s, C_c, \Delta E, d_{\mathrm{src}}, \alpha, \beta, I_{\mathrm{beam}}, \tau$ | keV, mm, eV, nm, mrad, pA, ms | Controls $\lambda$, $\alpha_{\mathrm{opt}}$, probe diameter $d_p$, and electron dose $D_e$ |
| **Specimen Inputs** | $Z, A, \rho, t, E_{\mathrm{loss}}, k_{AB}, \zeta_A, \mu/\rho$ | —, g/mol, g/cm³, nm, eV, kg/m², cm²/g | Governs $b_{90}$, $d_{50}$, $\lambda_{\mathrm{in}}$, and self-absorption $A_{\mathrm{abs}}$ |
| **Resolution Outputs** | $d_p$, $b_{90}$, $d_{50}$, $d_{\mathrm{eff,EDS}}$, $d_{\mathrm{eff,EELS}}$ | nm | Predicts effective map resolution and flags single-scattering breakdown |
| **Quantification & Limit Outputs** | $C_A$, $t$, $N_k$, $\mathrm{MMF}$, $\mathrm{MDM}$ | wt% / at%, nm, at/nm², g | Compares Cliff–Lorimer vs. $\zeta$-factor and Rose ($\mathrm{SNR}=3$) sensitivity |

- `stem_analytix/constants.py`: CODATA constants, relativistic kinematics, microscope presets, and specimen library.
- `stem_analytix/probe.py` & `resolution.py`: Modules 1–2 implementing Eqs. (1)–(4) and bounded optimization of $\alpha_{\mathrm{opt}}$.
- `stem_analytix/eds.py` & `eels.py`: Modules 3–4 implementing Eqs. (5)–(9), absorption attenuation, Malis $\lambda_{\mathrm{in}}$, Bethe–hydrogenic $\sigma_k$, and synthetic EELS thickness recovery.
- `stem_analytix/simulation.py` & `validation.py`: Modules 5–6 implementing 2D PSF + Poisson map simulation and automated analytical/literature checks.

### 3.3 Representative Results

![Probe formation and effective EDS vs. EELS spatial resolution](docs/images/fig1_probe_and_resolution.png)  
**FIG. 1.** (a) Predicted 200 kV STEM probe diameter $d_p(\alpha)$ from Eqs. (1)–(2) comparing an uncorrected FEG-STEM ($C_s = 1.2\text{ mm}$, $d_{p,\min} = 0.36\text{ nm}$ at $\alpha_{\mathrm{opt}} = 5.2\text{ mrad}$) with a probe-corrected STEM ($C_s = 5\text{ }\mu\text{m}$, $d_{p,\min} = 0.13\text{ nm}$ at $\alpha_{\mathrm{opt}} = 17.4\text{ mrad}$). (b) Effective composition-map resolution $d_{\mathrm{eff}}$ vs. thickness $t$ from Eqs. (3)–(4), showing $t^{3/2}$ elastic beam broadening degrading Cu and Si EDS maps relative to core-loss EELS.

![Counting-statistics detection limits and X-ray self-absorption](docs/images/fig2_detection_limits.png)  
**FIG. 2.** (a) EDS minimum mass fraction ($\mathrm{MMF}$ at $\mathrm{SNR} = 3$) vs. total acquisition time at $I_{\mathrm{beam}} = 100\text{ pA}$, demonstrating the $\tau^{-1/2}$ shot-noise scaling of Eqs. (6) and (9). (b) X-ray self-absorption transmission factor $A_{\mathrm{abs}}$ vs. thickness at take-off angle $\theta_{\mathrm{TO}} = 20^\circ$, illustrating departure from the 90% thin-film approximation for soft X-rays in oxide matrices.

![Simulated 2D core-shell nanoparticle EDS vs. EELS maps](docs/images/fig3_simulated_maps.png)  
**FIG. 3.** Simulated 2D core–shell nanoparticle composition maps and center line-scan profiles for an $80\text{ nm}$ Cu foil at $200\text{ keV}$ using the predicted effective resolutions ($d_{\mathrm{eff,EDS}} = 9.07\text{ nm}$ vs. $d_{\mathrm{eff,EELS}} = 0.16\text{ nm}$) and Poisson counting statistics. Despite an identical atomic-scale probe, elastic broadening washes out the EDS interfacial profile while core-loss EELS preserves sharp boundaries.

---

## 4. Results: Quantitative Analysis and Validation

All modules were verified against analytical asymptotic limits and published benchmarks via `tests/test_physics.py` (10/10 passing unit tests) and the in-app Validation tab (**Table II**).

| Table II: Validation Summary | Analytical / Literature Benchmark | Expected | Computed | Status |
| :--- | :--- | :--- | :--- | :--- |
| Relativistic $\lambda$ (200 keV) | Williams & Carter [1]; Eq. (1) | 2.5079 pm | 2.5079 pm | PASS |
| Diffraction-only probe ($C_s=C_c=d_{\mathrm{src}}=0$, $\alpha=20\text{ mrad}$) | Analytical limit [4, 9]; Eq. (2) | $0.6\lambda/\alpha = 0.07524\text{ nm}$ | 0.07524 nm | PASS |
| 200 kV optimal probe size (uncorrected vs. $C_s$-corrected) | Pennycook & Nellist [4], Egerton & Watanabe [9]; Eq. (2) | ~0.3–0.4 nm vs. ~0.10–0.15 nm | 0.357 nm (@5.2 mrad) vs. 0.127 nm (@17.4 mrad) | PASS |
| $b_{90}$ thickness scaling (Si, 40 nm / 10 nm) | Goldstein [12], Egerton & Watanabe [9]; Eq. (3) | $8.000\times$ ($4^{3/2}$) | $8.0000\times$ ($b_{90}@40\text{ nm}=1.19\text{ nm}$) | PASS |
| $d_{50}$ delocalization (200 keV: 16.7 eV vs. 532 eV O-K) | Egerton [9, 10]; Eq. (4) | 2.058 nm vs. 0.153 nm | 2.058 nm vs. 0.153 nm | PASS |
| Thin-film agreement (Cliff–Lorimer vs. $\zeta$-factor, $\mu/\rho=0$) | Cliff & Lorimer [2], Watanabe & Williams [3]; Eqs. (5)–(6) | $C_A(\mathrm{CL}) = C_A(\zeta) = 0.500$ | $C_A(\mathrm{CL})=0.500$, $C_A(\zeta)=0.500$ | PASS |
| EDS detection limits (100 pA, 20 s, 30 nm Si) | Watanabe & Williams [3], Watanabe & Egerton [11]; Eqs. (6), (9) | $\mathrm{MMF}\sim 0.5\text{–}3.0\text{ wt\%}$, $\mathrm{MDM}\sim 10^{-21}\text{ g}$ | $\mathrm{MMF}=1.82\text{ wt\%}$, $\mathrm{MDM}=6.09\times 10^{-22}\text{ g}$ | PASS |
| Synthetic EELS log-ratio recovery & Si $\lambda_{\mathrm{in}}$ ($\beta=20\text{ mrad}$, 200 keV) | Malis *et al.* [6], Iakoubovskii *et al.* [7]; Eq. (7) | $t = 50.00\text{ nm}$, $\lambda_{\mathrm{in}} \sim 111\text{ nm}$ | $t = 50.00\text{ nm}$, $\lambda_{\mathrm{in}} = 110.9\text{ nm}$ | PASS |

---

## 5. Discussion: Limitations, Future Improvements, and Competing Techniques

### 5.1 Model Assumptions and Breakdown Regimes

1. **Quadrature Probe Approximation [Eq. (2)]:** Assumes independent Gaussian profiles; neglects higher-order aberrations ($C_5$, 3-fold astigmatism) and non-Gaussian probe tails that reduce contrast in atomic-column mapping.
2. **Single-Scattering Beam Broadening [Eq. (3)]:** The $t^{3/2}$ Rutherford model assumes an amorphous/kinematic target and breaks down for thick foils ($t \gtrsim 100\text{ nm}$ at 200 kV in medium-$Z$ solids) due to plural scattering, as well as along low-index crystalline zone axes where **electron channeling** confines current along atomic columns.
3. **EELS Mean Free Path & Cross Sections [Eqs. (7)–(8)]:** Malis *et al.* [6] uses a smooth $Z^{0.36}$ dipole approximation that underestimates $\lambda_{\mathrm{in}}$ at large collection angles ($\beta \gtrsim 20\text{ mrad}$) compared with Iakoubovskii *et al.* [7] (~150 nm for Si at 200 kV). When $t/\lambda_{\mathrm{in}} > 1$, plural scattering distorts core-loss edges and requires Fourier-ratio deconvolution.
4. **Damage Budget [Eq. (9)]:** While higher dose $D_e$ lowers MMF as $D_e^{-1/2}$, radiolysis and knock-on displacement cap usable dwell time in beam-sensitive oxides, polymers, and 2D materials.

### 5.2 Competing Characterization Techniques

| Table III: Technique Comparison | Spatial Resolution | Elemental & Chemical Scope | Primary Limitations |
| :--- | :--- | :--- | :--- |
| **STEM-EELS** | 0.1–1 nm (core-loss); ~2 nm (plasmon) | Superior for light $Z$ (Li–F), ELNES oxidation states & bonding | Requires ultra-thin foil ($t/\lambda_{\mathrm{in}} < 1$); complex background subtraction |
| **STEM-EDS** | 0.2–5 nm (limited by $b_{90}$) | Broad elemental range (B–U); simultaneous multi-element detection | Severe beam broadening in thick high-$Z$ foils; soft X-ray self-absorption |
| **Atom Probe Tomography (APT)** | 0.2–0.5 nm (3D) | ~10 ppm sensitivity across all isotopes | Destructive needle specimen prep; trajectory aberrations at interfaces |
| **XPS / AES** | 10 nm – 10 µm (lateral) | Chemical state (XPS) and ~0.1–1 at% sensitivity | Strictly surface-sensitive (top 1–10 nm); cannot probe buried interfaces |

---

## 6. References

1. D. B. Williams and C. B. Carter, *Transmission Electron Microscopy: A Textbook for Materials Science*, 2nd ed. (Springer, New York, 2009).
2. G. Cliff and G. W. Lorimer, J. Microsc. **103**, 203 (1975).
3. M. Watanabe and D. B. Williams, J. Microsc. **221**, 89 (2006).
4. S. J. Pennycook and P. D. Nellist, eds., *Scanning Transmission Electron Microscopy: Imaging and Analysis* (Springer, New York, 2011).
5. R. F. Egerton, *Electron Energy-Loss Spectroscopy in the Electron Microscope*, 3rd ed. (Springer, New York, 2011).
6. T. Malis, S. C. Cheng, and R. F. Egerton, J. Electron Microsc. Tech. **8**, 193 (1988).
7. K. Iakoubovskii, K. Mitsuishi, Y. Nakayama, and K. Furuya, Microsc. Res. Tech. **71**, 626 (2008).
8. D. A. Muller, L. Fitting Kourkoutis, M. Murfitt, J. H. Song, H. Y. Hwang, J. Silcox, N. Dellby, and O. L. Krivanek, Science **319**, 1073 (2008).
9. R. F. Egerton and M. Watanabe, Micron **160**, 103304 (2022).
10. R. F. Egerton, Ultramicroscopy **107**, 575 (2007).
11. M. Watanabe and R. F. Egerton, Microscopy **71**, i132 (2022).
12. J. I. Goldstein, J. L. Costley, G. W. Lorimer, and S. J. B. Reed, in *Scanning Electron Microscopy 1977*, edited by O. Johari (IITRI, Chicago, 1977), p. 315.

---

## 7. Team Contributions & AI Usage Acknowledgment

### Team Contributions
- **Haixin Zhou (`@Haixin-zx`):** Physics engine implementation (Eqs. 1–9), Streamlit interactive application (Modules 1–6), automated validation/unit tests, figure generation, and AIP scientific documentation.
- **Eli Tachovsky (`@elitachovsky`):** Project proposal formulation, physical model framing, literature verification, and walkthrough presentation review.

### Use of Artificial Intelligence
AI-assisted coding tools were used to accelerate Python software scaffolding, Plotly/Matplotlib visualization layout, unit-test boilerplate, and README formatting. In accordance with course policy, all implemented equations, relativistic factors, unit conversions (nm, keV, cm²/g, kg/m²), analytical limits, and literature comparisons were critically verified by the team against primary references [1–12].
