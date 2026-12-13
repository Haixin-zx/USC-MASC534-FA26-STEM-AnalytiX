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

Aberration-corrected scanning transmission electron microscopes (STEMs) are routinely capable of forming sub-Å electron probes. However, the resolution and composition sensitivity of maps obtained from nanoscale-energy-dispersive X-ray spectroscopy (EDS) and electron energy-loss spectroscopy (EELS) are rarely commensurate with the geometric size of the STEM electron probe [1, 2]. **STEM-AnalytiX** is an interactive Python/Streamlit based computational framework for predicting the expected probe formation, elastic beam broadening, inelastic scattering delocalisation, quantitative elemental composition, and minimum mass fraction (MMF) and minimum detectable mass (MDM) obtained through counting statistics directly from the microscope and specimen parameters. **STEM-AnalytiX** is aimed for materials scientists and non-specialist experimentalists as a tool for quantifying the physical trade-off involved (e.g. accelerating voltage, convergence semi-angle, specimen thickness and electron dose budget) in a STEM experiment before the microscope is even turned on, and confirm the predicted results within the framework of analytical studies and published benchmarks.

---

## 2. Introduction: Physical Background

STEM-EDS records the intensity of the characteristic X-rays emitted from the sample after being ionized in an inner shell. STEM-EELS records the energy lost by the fast electrons traveling through the sample. Since the X-ray emission intensity and the energy loss of the forward scattered electrons have different dependence upon the elastic scattering and the range of Coulomb force, the spatial resolution and detecting sensitivity of the EDS and EELS images are quite different for a nano-object [1, 2]. Equations (1) - (9) described the physics-based model in STEM for probe formation, sample scattering, and quantification and counting statistics.

### 2.1 Electron Wavelength and Probe Formation

The relativistic de Broglie wavelength, $\lambda$ (in m), of an electron accelerated across voltage $V = E_0/e$ (in V, multiplied by $10^9$ to convert to nm), is given by [3]:

$$
\lambda = \frac{h}{\sqrt{2 m_0 e V \left(1 + \frac{eV}{2 m_0 c^2}\right)}} \tag{1}
$$

where $h$ is the Planck constant, $m_0$ is the electron rest mass, $e$ is the elementary charge, and $c$ is the speed of light. According to Egerton and Watanabe [4], the effective STEM probe diameter, $d_p$ (nm), is composed of aperture diffraction, spherical aberration $C_s$, chromatic aberration $C_c$, and source size $d_{\mathrm{src}}$:

$$
d_p^2 \approx \left(\frac{0.6\,\lambda}{\alpha}\right)^2 + \left(C_s\,\alpha^3\right)^2 + \left(C_c\,\alpha\,\frac{\Delta E}{E_0}\right)^2 + d_{\mathrm{src}}^2 \tag{2}
$$

where $\alpha$ is the probe convergence semi-angle in radians, $\Delta E$ is the energy spread of the electron gun (eV), and $E_0$ is the incident electron energy (eV). The probe semi-angle which minimises $d_p$ can be obtained (called the optimal convergence semi-angle, $\alpha_{\mathrm{opt}}$) by considering that the probe size is determined by the combination of diffraction (which depends on $\alpha$ as $\alpha^{-1}$) and lens aberration (which depends on $\alpha$ as $\alpha^3$, $\alpha$). Using a fifth-order aberration corrector to reduce these aberrations has been shown to increase the current in the diffraction-limited probe size by more than 500-fold as compared to an uncorrected column [5]. This allows HAADF-STEM imaging of 0.8–1.3 Å resolution at an acceleration voltage of 60–200 kV [6] as compared to 0.22 nm FWHM using the prior state-of-the-art 100 kV dedicated scanning transmission electron microscope [7] and 0.4 nm spatial resolution in energy dispersive X-ray spectroscopy (EDS) using a probe corrector [2].

### 2.2 Elastic Beam Broadening in the Specimen

During the flight of the probe through a foil of thickness $t$ (nm), atomic number $Z$, atomic weight $A$ ($\mathrm{g\,mol}^{-1}$) and mass density $\rho$ ($\mathrm{g\,cm}^{-3}$), the interaction cone is enlarged by elastic Rutherford scattering. For amorphous specimens the diameter containing 90% of the scattered beam current, according to the single scattering model of Goldstein [4, 8], is given by:

$$
b_{90} = 0.20\,F_r\,\frac{Z}{E_0}\left(\frac{\rho}{A}\right)^{1/2} t^{3/2} \tag{3}
$$

where $E_0$ is in keV, $b_{90}$ and $t$ are in nm, and $F_r=(1+E_0/511)/(1+E_0/1022)$ is the relativistic Rutherford kinematic factor [8]. Since the EDS signal is collected from X-rays generated anywhere within this broadened cone, the effective spatial resolution of EDS mapping may be reasonably approximated as $d_{\mathrm{eff,EDS}}=\sqrt{d_p^2+b_{90}^2}$ (geometric probe convergence also adds a $2\alpha t$ exit surface divergence contribution [9]).

### 2.3 Delocalization of Inelastic Scattering (EELS)

Use of apertures to collect on-axis EELS are subject to low sensitivity to $b_{90}$ because the high-angle elastically scattered electrons are rejected in thin samples. On the other hand, the inelastic Coulomb scattering excitation is quantum-mechanical delocalized over a $50\%$ median delocalization diameter $d_{50}$ [1, 4].

$$
d_{50} \approx \frac{C(E_0)}{E^{3/4}} \tag{4}
$$

where $E$ is the energy loss (eV) and for $E_0 = 200\text{ keV}$, $C$ is approximately $17\text{ nm}\cdot\text{eV}^{3/4}$. The value of $C$ is scaled for other incident beam voltages as $0.5\lambda / \theta_E^{3/4}$ [1]. While the 50%-excitation range, $d_{50}$, and the FWHM can differ by factors of up to 5 [10], the contribution to low-loss EELS from scattering at energy losses below 50 eV is a Lorentzian with exponential attenuation that has a point spread function with $1/r^2$ tail that extends far beyond the dimensions of the atoms [11, 12]. On the other hand, core loss excitations above 100–200 eV can be well localized, e.g. $d_{50} = 0.06\text{ nm}$ for the O $K$ edge loss in 200 keV EELS [9]. Thus, EELS provides a probe limited mapping $d_{\mathrm{eff,EELS}} = \sqrt{d_p^2 + d_{50}^2}$ [7].

### 2.4 EDS Quantification

In the special case where X-ray absorption by the sample matrix is negligible (where the sample has very low thickness relative to the X-ray absorption depth), the ratio of net counts in characteristic X-ray peaks is given by the Cliff-Lorimer ratio method [13]:

$$
\frac{C_A}{C_B} = k_{AB}\,\frac{I_A}{I_B} \tag{5}
$$

Due to the fact that the self-absorption of x-rays leads to the one of the largest systematical errors of quantification even for thin foils (and moreover, simultaneous determination of local thickness and density at each pixel requires some experimental errors, see [2]) Watanabe and Williams in [14] introduced zeta-factor method of determination of composition and mass thickness ($\rho t$ in $\mathrm{kg\,m}^{-2}$) of material simultaneously using pure elements as standard samples for calibrating total electron dose ($D_e = I_{\mathrm{beam}}\tau/e$) incoming into electron probe of x-ray microanalysis ($D_e$ — total charged particles used for x-ray generation, see formula (6)):

$$
\rho t = \frac{\zeta_A\,I_A}{C_A\,D_e\,A_{\mathrm{abs}}} \tag{6}
$$

with self-absorption transmission factor $A_{\mathrm{abs}} = [1 - \exp(-\chi\rho t)] / (\chi\rho t)$, where $\chi = (\mu/\rho)/\sin\theta_{\mathrm{TO}}$ incorporates the mass absorption coefficient $\mu/\rho$ and detector take-off angle $\theta_{\mathrm{TO}}$ [2, 14].

### 2.5 EELS Quantification

Specimen thickness $t$ is estimated from the log-ratio of total spectrum intensity $I_t$ to zero-loss peak intensity $I_0$ [15, 16]:

$$
\frac{t}{\lambda_{\mathrm{in}}} = \ln\left(\frac{I_t}{I_0}\right) \tag{7}
$$

where the inelastic mean free path $\lambda_{\mathrm{in}}$ is either calculated based on the dipole-parameterization as formulated by Malis *et al.* [15] with an accuracy of $\pm 20\%$ for 11 materials or based on available measurement data as reported by Iakoubovskii *et al.* [16, 17]. The latter demonstrates significant oscillations of $\lambda_{\mathrm{in}}$ with atomic number due to the occupation of outer $d$-shell orbitals, a correlation with the mass-density $\rho$ ($\lambda_{\mathrm{in}}\propto \rho^{-0.3}$) and a strong dependence on the collection angle $\beta$. The areal density $N_k$ of elements $k$ ($\mathrm{atoms/nm}^2$) can be then derived from the core-loss intensity $I_k(\beta,\Delta)$, the low-loss intensity $I_l(\beta,\Delta)$ and the partial ionization cross section $\sigma_k(\beta,\Delta)$ [18] as

$$
N_k = \frac{I_k(\beta,\Delta)}{I_l(\beta,\Delta)\,\sigma_k(\beta,\Delta)} \tag{8}
$$

At the $L_{2,3}$ edges of Ca–Co, the hydrogenic and Hartree-Slater partial cross sections agree within 10%, but differ by up to 50% at the Al–S and Ni–Zn edges. Experimental $k$-factors reach 5–10 rel% accuracy for energies less than about 50 eV, where the near-edge fine structure (ELNES) makes theoretical calculations difficult [19]. Relativistic corrections to the Dirac generalized oscillator strengths increase the cross sections by about 5% at an electron energy of 300 keV [20].

### 2.6 Counting Statistics and Detection Limits

If $S$ is the net number of counts and $B$ the background counts [18], with an uncertainty factor in the background extrapolation of $h$ ($h \approx 1$ for linear/local EDS background model, $h \approx 2\text{–}3$ for power law EELS background model):

$$
\mathrm{SNR} = \frac{S}{\sqrt{S + hB}} \tag{9}
$$

From the Rose detectability criterion ($\mathrm{SNR} = 3$) [21, 22], the MMF and MDM can be immediately evaluated [14, 21], where the minimal detectable signal is obtained as $S_{\min} = \frac{1}{2}\left(9 + \sqrt{81 + 36hB}\right)$ and $M_{\mathrm{min}} = \mathrm{MMF} \cdot \rho\,\pi\,(d_{\mathrm{eff}} / 2)^{2} t$. Since the signal level is proportional to $D_{e}$ while the shot noise is proportional to the square root of signal level plus background, the resulting SNR increases with square root of $D_{e}$ (or $\mathrm{MMF} \propto \tau^{-1/2}$) [21], enabling single Ni atom detection by EDS with $\mathrm{SNR} \simeq 3$ [21] at a current of 0.1 nA for a 1 s exposure in a 0.3 nm probe. For conventional low energy losses (below 3 keV) the MMF in EELS is comparable or even larger than in EDS. Even down to an atomic fraction of $10^{-4}$, the spectral features of interest can be retrieved with high significance by the MLS fitting [23, 24] to reference spectra. Conversely, for high energy losses such as Au $L$, the signal level is much lower so that EDS exhibits a much better MMF (0.6–0.8 at% over a 100 s exposure) [22, 23].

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

The user can select an instrument configuration (80/200/300 kV probe-corrected and uncorrected 200 kV FEG-STEM), a material configuration (Si, $\mathrm{TiO}_2$, Cu, $\mathrm{SrTiO}_3$, and Au), or a representative case study configuration from the `examples/sample_configs.json` file and set the corresponding physical inputs which are summarized in **Table I**.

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
**FIG. 1. (a)** The probe diameter $d_{p}(\alpha)$ for a 200 kV STEM computed from Eqs. (1)–(2) for an uncorrected (left) and probe-corrected STEM (right), with minimal spot sizes $d_{p,\mathrm{min}} = 0.36\text{ nm}$ and $0.13\text{ nm}$ at the optimal convergence angles $\alpha_{\mathrm{opt}} = 5.2\text{ mrad}$ and $17.4\text{ mrad}$, respectively. **(b)** The effective composition mapping resolution $d_{\mathrm{eff}}$ as a function of specimen thickness $t$ computed from Eqs. (3)–(4); $t^{3/2}$ elastic beam broadening limits the chemical resolution obtained from EDS maps of Cu and Si compared to the core-loss EELS maps.

![Counting-statistics detection limits and X-ray self-absorption](docs/images/fig2_detection_limits.png)  
**FIG. 2. (a)** Minimum mass fraction ($\mathrm{MMF}$ at $\mathrm{SNR}=3$) as a function of total acquisition time at $I_{\mathrm{beam}}=100\text{ pA}$, consistent with the predicted $\tau^{-1/2}$ shot-noise scaling of Eqs. (6) and (9). **(b)** X-ray self-absorption transmission factor, $A_{\mathrm{abs}}$, as a function of thickness for a take-off angle, $\theta_{\mathrm{TO}}=20^{\circ}$. Deviations from the 90% thin-film approximation are shown for oxide matrix material and soft X-rays.

![Simulated 2D core-shell nanoparticle EDS vs. EELS maps](docs/images/fig3_simulated_maps.png)  
**FIG. 3.** Simulated 2D composition images and center line scans for an 80 nm Cu foil, at 200 keV, using the predicted EDS and EELS effective resolutions ($d_{\mathrm{eff,EDS}} = 9.07\text{ nm}$ vs. $d_{\mathrm{eff,EELS}} = 0.16\text{ nm}$), respectively, assuming Poisson counting statistics. The interfacial composition profile is convoluted in EDS owing to the greater elastic scattering, in contrast with core-loss EELS.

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

1. **Equation 2 Quadrature Probe Approximation:** Under this model the intensity (signal) from the two sample columns is taken to be independent Gaussian functions, i.e. higher order aberrations (e.g. $C_5$, 3-fold astigmatism) and non-Gaussian aspects of the probe tails are neglected, which reduce contrast of the atomic column mapping.
2. **Equation 3 Elastic Channeling vs. Kinematic Scattering Beam Broadening:** The signal reduction with thickness described by Goldstein $t^{3/2}$ law, assuming in its derivation an amorphous sample, is applicable only for kinematic single scattering processes, and not when the convergence angle of the beam is finite [25]. For low index zone axes in crystalline materials, the electron beam experiences electron channeling effects resulting in oscillating intensity behavior with thickness. While the FWHM diameter of the beam can be described by multislice simulations as being only linear with increasing thickness instead of $t^{3/2}$, the intensity confined to the atomic columns remains at 59% intensity even for 70 nm thickness [2]. Electron channeling effects can also distort the apparent position of the Si dumbbells in silicon [26] ($1.28 \pm 0.09$ Å instead of $0.78$ Å), or increase the apparent concentration of Al in 1.5 nm GaN/AlGaN quantum wells by a factor of two or more, unless a thickness-dependent correction factor ($\zeta$ factor) to the EDS peak intensities is applied, taking multi-layer absorption effects into account [27].
3. **Plasmon Scattering and X-Ray Absorption in Thick Samples:** Precise quantitative measurements in STEM generally require sample thicknesses to be limited to $t/\lambda_{\mathrm{in}} < 0.2\text{–}0.5$, i.e. the so-called thin foil approximation [28]. At $t/\lambda_{\mathrm{in}} > 1$ plural inelastic scattering effects influence the collection efficiency and the shape of the EELS/EDS edge [16, 29], and require Fourier-log (ratio) deconvolution techniques [17, 28]. Uncorrected X-ray self-absorption in thick low-$Z$ samples or samples with large pores causes concentration errors of up to 10 at% [27].
4. **Radiation Effects on Sample:** While Equation 9 predicts the minimum detectable mass fraction to improve at higher dose ($\mathrm{MMF} \propto D_e^{-1/2}$), radiation damage effects such as knock-on displacement (for conductors), radiolysis (due to ionization) and electrostatic charging (for insulators) set a limit to the usable electron fluence on the sample [29, 30]. Low voltage STEM (10–60 kV) is emerging as a tool for single atom mapping using EDS and EELS with a reduced knock-on displacement effect [21], and special beam scanning (sparse/spot-scan) schemes reduce radiolytic diffusion effects [31, 32].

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

### AI Usage Acknowledgment & Live Deployment
ChatGPT was used solely for code debugging and troubleshooting the public Streamlit Community Cloud deployment ([https://usc-masc534-stem-analytix.streamlit.app](https://usc-masc534-stem-analytix.streamlit.app)). All physical principles, equations, units, numerical outputs, and primary literature citations were independently verified by the team.
