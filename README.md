# STEM-AnalytiX: Predicting Spatial Resolution and Detection Limits for Nanoscale EDS and EELS Composition Mapping in STEM

**Course:** USC MASC 534 – Fall 2026  
**Repository:** `https://github.com/Haixin-zx/USC-MASC534-FA26-STEM-AnalytiX`  
**Live Public App:** https://usc-masc534-stem-analytix.streamlit.app  
**Team Members:**
- **Haixin Zhou** (`@Haixin-zx`)
- **Eli Tachovsky** (`@elitachovsky`)

**Walkthrough Video (10 min):** `[ADD VIDEO LINK HERE BEFORE FINAL SUBMISSION]`

---

## 1. Abstract / Overview

Aberration-corrected scanning transmission electron microscopy (STEM) routinely forms sub-angstrom electron probes, yet the spatial resolution and chemical sensitivity of nanoscale composition maps acquired via energy-dispersive X-ray spectroscopy (EDS) and electron energy-loss spectroscopy (EELS) rarely match the geometric probe size [1, 2]. **STEM-AnalytiX** is an interactive Python/Streamlit computational tool that predicts probe formation, elastic beam broadening, inelastic scattering delocalization, quantitative elemental composition, and counting-statistics detection limits (minimum mass fraction, MMF, and minimum detectable mass, MDM) directly from microscope and specimen parameters. Designed for materials scientists and non-specialist experimentalists, the tool quantifies physical trade-offs—such as accelerating voltage, convergence semi-angle, specimen thickness, and electron dose budget—prior to microscope operation, and validates predictions against analytical limits and peer-reviewed literature benchmarks.

---

## 2. Introduction: Physical Background

STEM-EDS measures characteristic X-rays emitted following inner-shell ionization, whereas STEM-EELS measures the energy lost by transmitted fast electrons. Because X-ray emission and forward-scattered electron energy loss respond differently to elastic scattering and Coulomb interaction range, EDS and EELS maps of the same nanostructure can exhibit markedly different spatial resolution and detection sensitivity [1, 2]. The governing physical model couples probe formation, specimen scattering, quantification, and counting statistics through Eqs. (1)–(9).

### 2.1 Electron Wavelength and Probe Formation

The relativistic de Broglie wavelength $\lambda$ (in m, converted to nm) of an electron accelerated across voltage $V = E_0/e$ is given by [3]:

$$\lambda = \frac{h}{\sqrt{2 m_0 e V \left(1 + \frac{eV}{2 m_0 c^2}\right)}} \tag{1}$$

where $h$ is Planck's constant, $m_0$ is the electron rest mass, $e$ is the elementary charge, and $c$ is the speed of light. Following Egerton and Watanabe [4], the effective STEM probe diameter $d_p$ (nm) combines aperture diffraction, spherical aberration ($C_s$), chromatic aberration ($C_c$), and finite source size ($d_{\mathrm{src}}$) in quadrature:

$$d_p^2 \approx \left(\frac{0.6\,\lambda}{\alpha}\right)^2 + \left(C_s\,\alpha^3\right)^2 + \left(C_c\,\alpha\,\frac{\Delta E}{E_0}\right)^2 + d_{\mathrm{src}}^2 \tag{2}$$

where $\alpha$ is the probe convergence semi-angle (rad), $\Delta E$ is the gun energy spread (eV), and $E_0$ is the incident electron energy (eV). Minimizing $d_p(\alpha)$ yields the optimal convergence semi-angle $\alpha_{\mathrm{opt}}$ balancing diffraction ($\propto \alpha^{-1}$) against lens aberrations ($\propto \alpha^3, \alpha$). Experimentally, fifth-order aberration correction delivers over $500\times$ higher probe current than an uncorrected column at equal probe size [5], enabling 0.8–1.3 Å HAADF resolution at 60–200 kV [6] compared with ~0.22 nm FWHM on earlier uncorrected 100 kV dedicated STEM instruments [7] and ~0.4 nm practical EDS spatial resolution in probe-corrected columns [2].

### 2.2 Elastic Beam Broadening in the Specimen

As the probe traverses a foil of thickness $t$ (nm), atomic number $Z$, atomic weight $A$ (g/mol), and mass density $\rho$ (g/cm³), elastic Rutherford scattering widens the interaction cone. In the Goldstein single-scattering model for amorphous specimens [4, 8], the diameter enclosing 90% of the scattered beam current is:

$$b_{90} = 0.20\,F_r\,\frac{Z}{E_0}\left(\frac{\rho}{A}\right)^{1/2} t^{3/2} \tag{3}$$

where $E_0$ is in keV, $b_{90}$ and $t$ are in nm, and $F_r = (1 + E_0/511)/(1 + E_0/1022)$ is the relativistic Rutherford kinematic factor. Because EDS collects X-rays emitted throughout the broadened cone, the effective EDS spatial resolution is approximated as $d_{\mathrm{eff,EDS}} = \sqrt{d_p^2 + b_{90}^2}$ (note that geometric probe convergence adds a $2\alpha t$ divergence contribution at the exit surface [9]).

### 2.3 Delocalization of Inelastic Scattering (EELS)

On-axis EELS apertures reject high-angle elastically scattered electrons in thin specimens, making EELS far less sensitive to $b_{90}$, but inelastic Coulomb excitation remains quantum-mechanically delocalized over a median diameter $d_{50}$ [1, 4]:

$$d_{50} \approx \frac{C(E_0)}{E^{3/4}} \tag{4}$$

where $E$ is the energy loss (eV) and $C \approx 17\text{ nm}\cdot\text{eV}^{3/4}$ at $E_0 = 200\text{ keV}$ (scaled across voltages via $0.5\lambda / \theta_E^{3/4}$ [1]). While $d_{50}$ measures the 50%-excitation range and FWHM can differ by up to a factor of 5 [10], low-loss scattering below 50 eV exhibits an exponentially attenuated Lorentzian point-spread function with $1/r^2$ tails extending well beyond atomic dimensions [11, 12]. In contrast, core-loss excitations above 100–200 eV remain tightly localized—for example, $d_{50} \approx 0.06\text{ nm}$ for the O $K$ edge at 200 keV [9]—allowing probe-limited mapping $d_{\mathrm{eff,EELS}} = \sqrt{d_p^2 + d_{50}^2}$ [7].

### 2.4 EDS Quantification

In the thin-film limit where X-ray self-absorption and fluorescence are negligible, the Cliff–Lorimer ratio method [13] relates weight fractions $C_A, C_B$ to net characteristic peak counts $I_A, I_B$:

$$\frac{C_A}{C_B} = k_{AB}\,\frac{I_A}{I_B} \tag{5}$$

Because X-ray self-absorption is one of the most severe quantification errors even in thin foils—and obtaining independent local thickness and density at every pixel adds experimental error [2]—Watanabe and Williams [14] formulated the $\zeta$-factor method using pure-element standards to determine composition and mass thickness $\rho t$ (kg/m²) concurrently from the total incident electron dose $D_e = I_{\mathrm{beam}}\tau/e$:

$$\rho t = \frac{\zeta_A\,I_A}{C_A\,D_e\,A_{\mathrm{abs}}} \tag{6}$$

with self-absorption transmission factor $A_{\mathrm{abs}} = [1 - \exp(-\chi\rho t)] / (\chi\rho t)$, where $\chi = (\mu/\rho)/\sin\theta_{\mathrm{TO}}$ incorporates the mass absorption coefficient $\mu/\rho$ and detector take-off angle $\theta_{\mathrm{TO}}$ [2, 14].

### 2.5 EELS Quantification

Specimen thickness $t$ is estimated from the log-ratio of total spectrum intensity $I_t$ to zero-loss peak intensity $I_0$ [15, 16]:

$$\frac{t}{\lambda_{\mathrm{in}}} = \ln\left(\frac{I_t}{I_0}\right) \tag{7}$$

where the inelastic mean free path $\lambda_{\mathrm{in}}$ is evaluated via the Malis *et al.* [15] dipole parameterization ($\pm 20\%$ accuracy across 11 materials) or user-supplied Iakoubovskii *et al.* [16, 17] measurements, which reveal atomic-number oscillations tied to outer $d$-shell occupancy, a mass-density scaling $\lambda_{\mathrm{in}} \propto \rho^{-0.3}$, and strong collection-angle ($\beta$) dependence. Elemental areal density $N_k$ (atoms/nm²) follows from the background-subtracted core-loss intensity $I_k(\beta,\Delta)$, low-loss intensity $I_l(\beta,\Delta)$, and partial ionization cross section $\sigma_k(\beta,\Delta)$ [18]:

$$N_k = \frac{I_k(\beta,\Delta)}{I_l(\beta,\Delta)\,\sigma_k(\beta,\Delta)} \tag{8}$$

Hydrogenic and Hartree–Slater partial cross-sections agree within ~10% for Ca–Co $L_{2,3}$ edges but diverge by up to 50% for Al–S and Ni–Zn, while experimental $k$-factors achieve ~5–10 rel% accuracy for windows below ~50 eV where near-edge fine structure (ELNES) complicates theory [19]; relativistic Dirac generalized oscillator strengths add ~5% corrections at 300 keV [20].

### 2.6 Counting Statistics and Detection Limits

For net signal counts $S$ over background counts $B$ with background-extrapolation uncertainty factor $h$ ($h \approx 1$ for linear/local EDS background; $h \approx 2\text{–}3$ for power-law EELS extrapolation) [18]:

$$\mathrm{SNR} = \frac{S}{\sqrt{S + hB}} \tag{9}$$

Setting the Rose detectability criterion ($\mathrm{SNR} = 3$) [21, 22] yields $S_{\min} = \frac{1}{2}\left(9 + \sqrt{81 + 36hB}\right)$, from which the **MMF** and **MDM** ($M_{\min} = \mathrm{MMF} \cdot \rho\,\pi(d_{\mathrm{eff}}/2)^2 t$) follow directly [14, 21]. Because signal scales linearly with $D_e$ while shot noise scales as $\sqrt{S + hB}$, $\mathrm{SNR}$ improves as $D_e^{1/2}$ ($\mathrm{MMF} \propto \tau^{-1/2}$), enabling single Ni atom EDS detection ($\mathrm{SNR} \sim 3$) at 0.1 nA and 1 s in a 0.3 nm probe [21]. For conventional edges (<3 keV), EELS MMFs rival or exceed EDS—reaching ~$10\times$ higher sensitivity for $Z \le 10$ and ~$10^{-4}$ atomic fraction via reference-spectra MLS fitting—whereas at high energy losses (e.g., Au $L$), EDS achieves superior MMF (0.6–0.8 at% over 100 s) [22, 23].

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
| Relativistic $\lambda$ (200 keV) | Williams & Carter [3]; Eq. (1) | 2.5079 pm | 2.5079 pm | PASS |
| Diffraction-only probe ($C_s=C_c=d_{\mathrm{src}}=0$, $\alpha=20\text{ mrad}$) | Analytical limit [4, 24]; Eq. (2) | $0.6\lambda/\alpha = 0.07524\text{ nm}$ | 0.07524 nm | PASS |
| 200 kV optimal probe size (uncorrected vs. $C_s$-corrected) | Pennycook & Nellist [24], Egerton & Watanabe [4]; Eq. (2) | ~0.3–0.4 nm vs. ~0.10–0.15 nm | 0.357 nm (@5.2 mrad) vs. 0.127 nm (@17.4 mrad) | PASS |
| $b_{90}$ thickness scaling (Si, 40 nm / 10 nm) | Goldstein [8], Egerton & Watanabe [4]; Eq. (3) | $8.000\times$ ($4^{3/2}$) | $8.0000\times$ ($b_{90}@40\text{ nm}=1.19\text{ nm}$) | PASS |
| $d_{50}$ delocalization (200 keV: 16.7 eV vs. 532 eV O-K) | Egerton [1, 4]; Eq. (4) | 2.058 nm vs. 0.153 nm | 2.058 nm vs. 0.153 nm | PASS |
| Thin-film agreement (Cliff–Lorimer vs. $\zeta$-factor, $\mu/\rho=0$) | Cliff & Lorimer [13], Watanabe & Williams [14]; Eqs. (5)–(6) | $C_A(\mathrm{CL}) = C_A(\zeta) = 0.500$ | $C_A(\mathrm{CL})=0.500$, $C_A(\zeta)=0.500$ | PASS |
| EDS detection limits (100 pA, 20 s, 30 nm Si) | Watanabe & Williams [14], Watanabe & Egerton [2]; Eqs. (6), (9) | $\mathrm{MMF}\sim 0.5\text{–}3.0\text{ wt\%}$, $\mathrm{MDM}\sim 10^{-21}\text{ g}$ | $\mathrm{MMF}=1.82\text{ wt\%}$, $\mathrm{MDM}=6.09\times 10^{-22}\text{ g}$ | PASS |
| Synthetic EELS log-ratio recovery & Si $\lambda_{\mathrm{in}}$ ($\beta=20\text{ mrad}$, 200 keV) | Malis *et al.* [15], Iakoubovskii *et al.* [16]; Eq. (7) | $t = 50.00\text{ nm}$, $\lambda_{\mathrm{in}} \sim 111\text{ nm}$ | $t = 50.00\text{ nm}$, $\lambda_{\mathrm{in}} = 110.9\text{ nm}$ | PASS |

---

## 5. Discussion: Limitations, Future Improvements, and Competing Techniques

### 5.1 Model Assumptions and Breakdown Regimes

1. **Quadrature Probe Approximation [Eq. (2)]:** Assumes independent Gaussian profiles; neglects higher-order aberrations ($C_5$, 3-fold astigmatism) and non-Gaussian probe tails that reduce contrast in atomic-column mapping.
2. **Elastic Channeling vs. Kinematic Broadening [Eq. (3)]:** The $t^{3/2}$ Goldstein model assumes kinematic single scattering in an amorphous target and neglects convergence-angle spreading [25]. Along low-index crystalline zone axes, **electron channeling** induces oscillatory depth-dependent intensity variations: multislice beam diameters grow approximately linearly with thickness rather than as $t^{3/2}$, keeping 59% intensity confined along atomic columns up to ~70 nm [2], while antisymmetric orbital excitation can distort apparent Si dumbbell spacing ($1.28 \pm 0.09\text{ Å}$ vs. true $0.78\text{ Å}$) [26] and cause $\ge 2\times$ overestimation of Al in ~1.5 nm GaN/AlGaN quantum wells unless calibrated $\zeta$-factors with multilayer absorption correction ($\pm 0.25\text{ at\%}$) are applied [27].
3. **Plural Scattering & Thick-Foil Absorption [Eqs. (6)–(8)]:** Quantitative STEM generally requires $t/\lambda_{\mathrm{in}} < 0.2\text{–}0.5$ [28]. Above $t/\lambda_{\mathrm{in}} \sim 1$, plural inelastic scattering degrades collection efficiency and distorts core-loss edges [16, 29], requiring Fourier-log/ratio deconvolution, while uncompensated X-ray self-absorption in thick low-$Z$ or porous foils can introduce errors up to 10 at%.
4. **Dose-Limited Resolution & Beam Damage [Eq. (9)]:** While Eq. (9) predicts monotonically improving $\mathrm{MMF} \propto D_e^{-1/2}$ with higher dose, **knock-on displacement** (dominant in conductors), **radiolysis**, and **electrostatic charging** (dominant in insulators) impose a hard ceiling on usable fluence [29, 30]. Low-voltage STEM (10–60 kV) suppresses knock-on displacement for single-atom EDS/EELS [21], and sparse/spot-scan strategies mitigate radical-mediated radiolytic diffusion [31, 32].

### 5.2 Competing Characterization Techniques

| Table III: Technique Comparison | Spatial Resolution | Elemental & Chemical Scope | Primary Limitations |
| :--- | :--- | :--- | :--- |
| **STEM-EELS** | 0.1 nm lateral (core-loss); >1 nm (<50 eV plasmon) [11, 33] | Up to 80% collection efficiency; ~10× better than EDS for $Z \le 10$ (~$10^{-4}$ at. frac. via MLS); ELNES bonding [23, 34] | Requires ultra-thin foil ($t/\lambda_{\mathrm{in}} < 1$); degraded MMF at high energy loss (>3 keV) [22] |
| **STEM-EDS** | ~0.4–1 nm lateral (probe-corrected thin foil; degrades with $b_{90}$) [2, 35] | Broad $Z$ coverage (B–U); 0.6–0.8 at% MMF (Au $L\alpha$, 100 s) [22] | Low collection efficiency (<1%) [34]; severe $t^{3/2}$ beam broadening and soft X-ray self-absorption |
| **Atom Probe Tomography (APT)** | 0.2–0.7 nm isotropic 3D (optimal metals 0.2–0.3 nm) [35, 36] | 30–80% detection efficiency; tens of ppm (~100 ppb in $10^9$-atom sets) equal across all isotopes (H, Li, C) [35, 37] | Destructive needle prep; tiny analyzed volume (~100×100 nm³, $10^6\text{ nm}^3$); trajectory/magnification artifacts [34, 37] |
| **XPS / AES** | ≥1 µm lateral (X-ray source/optics limited) [38] | Chemical shift & oxidation state (XPS); ~0.1–1 at% | Strictly surface-sensitive (top 1–10 nm); cannot probe buried interfaces without sputter/fracture [34] |

---

## 6. References

1. R. F. Egerton, Ultramicroscopy **107**, 575–586 (2007). [https://doi.org/10.1016/j.ultramic.2006.11.005](https://doi.org/10.1016/j.ultramic.2006.11.005)
2. M. Watanabe and R. F. Egerton, Microscopy **71**, i132–i147 (2022). [https://doi.org/10.1093/jmicro/dfab026](https://doi.org/10.1093/jmicro/dfab026)
3. D. B. Williams and C. B. Carter, *Transmission Electron Microscopy: A Textbook for Materials Science*, 2nd ed. (Springer, New York, 2009).
4. R. F. Egerton and M. Watanabe, Micron **160**, 103304 (2022). [https://doi.org/10.1016/j.micron.2022.103304](https://doi.org/10.1016/j.micron.2022.103304)
5. S. J. Pennycook and C. Colliex, MRS Bull. **37**, 13–18 (2012). [https://doi.org/10.1557/mrs.2011.332](https://doi.org/10.1557/mrs.2011.332)
6. K. W. Sohlberg, T. J. Pennycook, W. Zhou, and S. J. Pennycook, Phys. Chem. Chem. Phys. **17**, 3982–4006 (2015). [https://doi.org/10.1039/c4cp04232h](https://doi.org/10.1039/c4cp04232h)
7. N. D. Browning and S. J. Pennycook, J. Microsc. **180**, 230–237 (1995). [https://doi.org/10.1111/j.1365-2818.1995.tb03682.x](https://doi.org/10.1111/j.1365-2818.1995.tb03682.x)
8. J. I. Goldstein, J. L. Costley, G. W. Lorimer, and S. J. B. Reed, in *Scanning Electron Microscopy 1977*, edited by O. Johari (IITRI, Chicago, 1977), p. 315.
9. R. F. Egerton and Y. Zhu, Microscopy **72**, 66–77 (2022). [https://doi.org/10.1093/jmicro/dfac022](https://doi.org/10.1093/jmicro/dfac022)
10. M. P. Oxley, A. R. Lupini, and S. J. Pennycook, Rep. Prog. Phys. **80**, 026101 (2016). [https://doi.org/10.1088/1361-6633/80/2/026101](https://doi.org/10.1088/1361-6633/80/2/026101)
11. R. F. Egerton, Ultramicroscopy **180**, 115–124 (2017). [https://doi.org/10.1016/j.ultramic.2017.02.007](https://doi.org/10.1016/j.ultramic.2017.02.007)
12. R. F. Egerton, Microscopy **67**, i52–i59 (2017). [https://doi.org/10.1093/jmicro/dfx089](https://doi.org/10.1093/jmicro/dfx089)
13. G. Cliff and G. W. Lorimer, J. Microsc. **103**, 203 (1975).
14. M. Watanabe and D. B. Williams, J. Microsc. **221**, 89–109 (2006). [https://doi.org/10.1111/j.1365-2818.2006.01549.x](https://doi.org/10.1111/j.1365-2818.2006.01549.x)
15. T. Malis, S. C. Cheng, and R. F. Egerton, J. Electron Microsc. Tech. **8**, 193–200 (1988). [https://doi.org/10.1002/jemt.1060080206](https://doi.org/10.1002/jemt.1060080206)
16. K. V. Iakoubovskii, K. Mitsuishi, Y. Nakayama, and K. Furuya, Phys. Rev. B **77**, 104102 (2008). [https://doi.org/10.1103/physrevb.77.104102](https://doi.org/10.1103/physrevb.77.104102)
17. K. V. Iakoubovskii, K. Mitsuishi, Y. Nakayama, and K. Furuya, Microsc. Res. Tech. **71**, 626–631 (2008). [https://doi.org/10.1002/jemt.20597](https://doi.org/10.1002/jemt.20597)
18. R. F. Egerton, *Electron Energy-Loss Spectroscopy in the Electron Microscope*, 3rd ed. (Springer, New York, 2011).
19. F. Hofer, Microsc. Microanal. Microstruct. **2**, 215–230 (1991). [https://doi.org/10.1051/mmm:0199100202-3021500](https://doi.org/10.1051/mmm:0199100202-3021500)
20. Z. Zhang, I. Lobato, H. G. Brown, D. Lamoen, D. Jannis, J. Verbeeck, S. Van Aert, and P. D. Nellist, Ultramicroscopy **269**, 114083 (2024). [https://doi.org/10.1016/j.ultramic.2024.114083](https://doi.org/10.1016/j.ultramic.2024.114083)
21. M. Watanabe and R. F. Egerton, Microsc. Microanal. **23**, 380–381 (2017). [https://doi.org/10.1017/s1431927617002586](https://doi.org/10.1017/s1431927617002586)
22. M. Watanabe, A. Campos-Quirós, G. Guzzinati *et al.*, Microsc. Microanal. **32**, ozag053.337 (2026). [https://doi.org/10.1093/mam/ozag053.337](https://doi.org/10.1093/mam/ozag053.337)
23. R. D. Leapman and J. A. Hunt, Microsc. Microanal. Microstruct. **2**, 231–244 (1991). [https://doi.org/10.1051/mmm:0199100202-3023100](https://doi.org/10.1051/mmm:0199100202-3023100)
24. S. J. Pennycook and P. D. Nellist, eds., *Scanning Transmission Electron Microscopy: Imaging and Analysis* (Springer, New York, 2011).
25. R. J. Wu, A. Mittal, M. L. Odlyzko, and K. A. Mkhoyan, Microsc. Microanal. **23**, 794–808 (2017). [https://doi.org/10.1017/s143192761700068x](https://doi.org/10.1017/s143192761700068x)
26. R. Hovden, H. L. Xin, and D. A. Muller, Phys. Rev. B **86**, 195415 (2012). [https://doi.org/10.1103/physrevb.86.195415](https://doi.org/10.1103/physrevb.86.195415)
27. F. Castioni, P. Quéméré, S. Cuesta *et al.*, Ultramicroscopy **277**, 114222 (2025). [https://doi.org/10.1016/j.ultramic.2025.114222](https://doi.org/10.1016/j.ultramic.2025.114222)
28. C. Ophus, Annu. Rev. Mater. Res. **53**, 105–141 (2023). [https://doi.org/10.1146/annurev-matsci-080921-092646](https://doi.org/10.1146/annurev-matsci-080921-092646)
29. R. F. Egerton, Micron **119**, 72–87 (2019). [https://doi.org/10.1016/j.micron.2019.01.005](https://doi.org/10.1016/j.micron.2019.01.005)
30. R. F. Egerton, Micron **194**, 103819 (2025). [https://doi.org/10.1016/j.micron.2025.103819](https://doi.org/10.1016/j.micron.2025.103819)
31. D. Nicholls, J. Lee, H. Amari, A. Stevens, L. B. Mehdi, and N. D. Browning, Nanoscale **12**, 21248–21254 (2020). [https://doi.org/10.1039/d0nr04589f](https://doi.org/10.1039/d0nr04589f)
32. J. Cho, A. Saha, S. S. Nia *et al.*, Microsc. Microanal. **32**, ozag053.639 (2026). [https://doi.org/10.1093/mam/ozag053.639](https://doi.org/10.1093/mam/ozag053.639)
33. C. Colliex, Eur. Phys. J. Appl. Phys. **97**, 38 (2022). [https://doi.org/10.1051/epjap/2022220012](https://doi.org/10.1051/epjap/2022220012)
34. H. Vahidi, K. Syed, H. Guo *et al.*, Crystals **11**, 878 (2021). [https://doi.org/10.3390/cryst11080878](https://doi.org/10.3390/cryst11080878)
35. T. F. Kelly and M. K. Miller, Rev. Sci. Instrum. **78**, 031101 (2007). [https://doi.org/10.1063/1.2709758](https://doi.org/10.1063/1.2709758)
36. B. Gault, F. De Geuser, C. Freysoldt, B. Klaes, and F. Vurpillot, Microsc. Microanal. **32**, ozag064 (2026). [https://doi.org/10.1093/mam/ozag064](https://doi.org/10.1093/mam/ozag064)
37. B. Gault, A. N. Chiaramonti, O. Cojocaru-Mirédin *et al.*, in *Atom Probe Tomography* (Elsevier, 2021), pp. 1341–1418. [https://doi.org/10.1016/b978-0-443-21710-4.00015-x](https://doi.org/10.1016/b978-0-443-21710-4.00015-x)
38. Y. Chen, R. Jin, Y. Heffes *et al.*, Phys. Rev. Lett. **135**, 157002 (2025). [https://doi.org/10.1103/t1rs-7kr2](https://doi.org/10.1103/t1rs-7kr2)

---

## 7. Team Contributions & AI Usage Acknowledgment

### Team Contributions
- **Haixin Zhou (`@Haixin-zx`):**
- **Eli Tachovsky (`@elitachovsky`):**
