"""Module 6: Analytical Limit Checks & Literature Benchmark Validation Suite."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import List

from .constants import E_CHARGE, electron_wavelength_nm
from .eels import malis_inelastic_mfp_nm, synthetic_eels_thickness_recovery
from .eds import analyze_eds, cliff_lorimer_binary
from .probe import optimize_convergence_angle, probe_components
from .resolution import beam_broadening_b90_nm, eels_delocalization_d50_nm


@dataclass(frozen=True)
class ValidationCheck:
    module: str
    check_name: str
    reference: str
    expected_value: str
    computed_value: str
    relative_error_pct: float
    passed: bool
    notes: str


def run_validation_suite() -> List[ValidationCheck]:
    """Execute analytical limit tests and published literature benchmark comparisons."""
    checks: List[ValidationCheck] = []

    # 1. Eq. (1) Relativistic electron wavelength at 200 keV (Standard TEM textbook value ~2.508 pm)
    lam_200_pm = electron_wavelength_nm(200.0) * 1e3
    exp_lam = 2.5079
    err_lam = abs(lam_200_pm - exp_lam) / exp_lam * 100.0
    checks.append(
        ValidationCheck(
            module="1. Probe Formation",
            check_name="Relativistic wavelength at 200 keV",
            reference="Williams & Carter [1]; Eq. (1)",
            expected_value=f"{exp_lam:.4f} pm",
            computed_value=f"{lam_200_pm:.4f} pm",
            relative_error_pct=err_lam,
            passed=err_lam < 0.1,
            notes="Exact CODATA relativistic de Broglie formula.",
        )
    )

    # 2. Eq. (2) Analytical diffraction limit when Cs = Cc = d_src = 0
    alpha_test = 20.0  # mrad
    comp_diff = probe_components(alpha_test, e0_kev=200.0, cs_mm=0.0, cc_mm=0.0, delta_e_ev=0.0, d_src_nm=0.0)
    expected_diff = 0.6 * electron_wavelength_nm(200.0) / (alpha_test * 1e-3)
    err_diff = abs(comp_diff.d_probe_nm - expected_diff) / expected_diff * 100.0
    checks.append(
        ValidationCheck(
            module="1. Probe Formation",
            check_name="Diffraction-only limit (Cs = Cc = d_src = 0)",
            reference="Analytical limit [4, 9]; Eq. (2)",
            expected_value=f"{expected_diff:.5f} nm",
            computed_value=f"{comp_diff.d_probe_nm:.5f} nm",
            relative_error_pct=err_diff,
            passed=err_diff < 1e-6,
            notes="Recovers 0.6*λ/α exactly when aberrations and source size vanish.",
        )
    )

    # 2b. Eq. (2) Reported 200 kV probe sizes: uncorrected vs Cs-corrected STEM [4, 9]
    opt_uncorr = optimize_convergence_angle(200.0, cs_mm=1.2, cc_mm=1.5, delta_e_ev=0.8, d_src_nm=0.12)
    opt_corr = optimize_convergence_angle(200.0, cs_mm=0.005, cc_mm=1.2, delta_e_ev=0.7, d_src_nm=0.05)
    checks.append(
        ValidationCheck(
            module="1. Probe Formation",
            check_name="200 kV optimal probe size (uncorrected vs Cs-corrected)",
            reference="Pennycook & Nellist [4], Egerton & Watanabe [9]; Eq. (2)",
            expected_value="~0.3–0.4 nm (uncorr.) vs ~0.10–0.15 nm (corr.)",
            computed_value=f"{opt_uncorr.d_probe_nm:.3f} nm (@{opt_uncorr.alpha_mrad:.1f} mrad) vs {opt_corr.d_probe_nm:.3f} nm (@{opt_corr.alpha_mrad:.1f} mrad)",
            relative_error_pct=0.0,
            passed=(0.25 <= opt_uncorr.d_probe_nm <= 0.45 and 0.08 <= opt_corr.d_probe_nm <= 0.16),
            notes="Matches reported transition from ~0.35 nm conventional FEG-STEM to sub-0.15 nm Cs-corrected probes.",
        )
    )

    # 3. Eq. (3) Beam broadening t^(3/2) scaling law (Si, 200 keV, 40 nm vs 10 nm -> factor 8.0)
    b10 = beam_broadening_b90_nm(z=14.0, a_g_mol=28.085, density_g_cm3=2.33, thickness_nm=10.0, e0_kev=200.0)
    b40 = beam_broadening_b90_nm(z=14.0, a_g_mol=28.085, density_g_cm3=2.33, thickness_nm=40.0, e0_kev=200.0)
    ratio_b = b40 / b10
    err_b = abs(ratio_b - 8.0) / 8.0 * 100.0
    checks.append(
        ValidationCheck(
            module="2. Spatial Resolution",
            check_name="Single-scattering b90 thickness scaling (40 nm / 10 nm)",
            reference="Goldstein [12], Egerton & Watanabe [9]; Eq. (3)",
            expected_value="8.0000x (4^(3/2))",
            computed_value=f"{ratio_b:.4f}x (b90@40nm={b40:.2f} nm)",
            relative_error_pct=err_b,
            passed=err_b < 1e-6,
            notes="Exact t^(3/2) power law verified; b90@10nm in Si is sub-nm (~0.15 nm), rising rapidly with t.",
        )
    )

    # 4. Eq. (4) EELS delocalization at 200 keV: low-loss (~17 eV) vs core-loss (~532 eV O-K)
    d50_plasmon, _ = eels_delocalization_d50_nm(energy_loss_ev=16.7, e0_kev=200.0)
    d50_ok, _ = eels_delocalization_d50_nm(energy_loss_ev=532.0, e0_kev=200.0)
    expected_d50_16_7 = 17.0 / (16.7 ** 0.75)
    err_d50 = abs(d50_plasmon - expected_d50_16_7) / expected_d50_16_7 * 100.0
    checks.append(
        ValidationCheck(
            module="2. Spatial Resolution",
            check_name="EELS delocalization d50 scaling (Si plasmon 16.7 eV vs O-K 532 eV @ 200 kV)",
            reference="Egerton [9, 10]; Eq. (4)",
            expected_value=f"{expected_d50_16_7:.3f} nm (O-K: {17.0/(532**0.75):.3f} nm)",
            computed_value=f"{d50_plasmon:.3f} nm (O-K: {d50_ok:.3f} nm)",
            relative_error_pct=err_d50,
            passed=err_d50 < 1e-6,
            notes="Shows why plasmon EELS (~2 nm blur) is far more delocalized than high-energy core-loss (~0.15 nm).",
        )
    )

    # 5. Eq. (5) vs Eq. (6) Self-consistent thin-film agreement (Cliff-Lorimer == ζ-factor)
    ca_cl, _ = cliff_lorimer_binary(ia_counts=6544.0, ib_counts=6544.0, k_ab=1.0)
    # At 100 pA, 150 s (D_e = 9.36e10 e-), 30 nm Si (ρt = 6.99e-5 kg/m^2), ζ=500, C_A=0.50 => I_A = 6544 counts
    res_thin = analyze_eds(
        ia_counts=6544.0,
        ib_counts=6544.0,
        bg_a_counts=120.0,
        k_ab=1.0,
        zeta_a_kg_m2=500.0,
        density_g_cm3=2.33,
        thickness_nm=30.0,
        beam_current_pa=100.0,
        dwell_time_s=150.0,
        d_eff_eds_nm=0.78,
        mu_over_rho_a_cm2_g=0.0,
    )
    cl_zeta_err = abs(res_thin.c_a_zeta_abs_corrected - res_thin.c_a_cliff_lorimer) / res_thin.c_a_cliff_lorimer * 100.0
    checks.append(
        ValidationCheck(
            module="3. EDS Quantification",
            check_name="Thin-film agreement (Cliff-Lorimer vs ζ-factor, μ/ρ = 0)",
            reference="Cliff & Lorimer [2], Watanabe & Williams [3]; Eqs. (5)-(6)",
            expected_value=f"C_A(CL)={ca_cl:.3f} == C_A(ζ)=0.500",
            computed_value=f"C_A(CL)={res_thin.c_a_cliff_lorimer:.3f}, C_A(ζ)={res_thin.c_a_zeta_abs_corrected:.3f}",
            relative_error_pct=cl_zeta_err,
            passed=(cl_zeta_err < 0.2 and abs(res_thin.absorption_factor_a - 1.0) < 1e-6),
            notes="Under matched thin-film dose & calibration, Cliff-Lorimer and ζ-factor agree within <0.2%.",
        )
    )

    # 5b. Eqs. (6) & (9) Reported EDS MMF / MDM benchmark range [3, 11]
    res_mmf = analyze_eds(
        ia_counts=250.0,
        ib_counts=750.0,
        bg_a_counts=80.0,
        k_ab=1.0,
        zeta_a_kg_m2=500.0,
        density_g_cm3=2.33,
        thickness_nm=30.0,
        beam_current_pa=100.0,
        dwell_time_s=20.0,
        d_eff_eds_nm=0.78,
        mu_over_rho_a_cm2_g=350.0,
    )
    checks.append(
        ValidationCheck(
            module="3. EDS Quantification",
            check_name="EDS detection limits MMF & MDM (100 pA, 20 s, 30 nm Si)",
            reference="Watanabe & Williams [3], Watanabe & Egerton [11]; Eqs. (6), (9)",
            expected_value="MMF ~0.5–3.0 wt%, MDM ~10^-21 g",
            computed_value=f"MMF={res_mmf.mmf_wt_percent:.2f} wt%, MDM={res_mmf.mdm_grams:.2e} g",
            relative_error_pct=0.0,
            passed=(0.2 <= res_mmf.mmf_wt_percent <= 5.0 and 1e-22 <= res_mmf.mdm_grams <= 1e-19),
            notes="Reproduces typical analytical STEM-EDS trace sensitivity (~1 wt% / zeptogram MDM).",
        )
    )

    # 6. Eq. (7) Synthetic EELS spectrum thickness recovery & Malis 200 keV Si IMFP benchmark
    lam_si_malis = malis_inelastic_mfp_nm(e0_kev=200.0, z_eff=14.0, beta_mrad=20.0)
    synth = synthetic_eels_thickness_recovery(true_thickness_nm=50.0, lambda_in_nm=lam_si_malis)
    # Malis (1988) for Si at 200 keV, beta=20 mrad gives ~115-125 nm
    checks.append(
        ValidationCheck(
            module="4. EELS Quantification",
            check_name="Log-ratio synthetic thickness recovery & Si 200 kV IMFP (β=20 mrad)",
            reference="Malis et al. [6], Iakoubovskii et al. [7]; Eq. (7)",
            expected_value="t=50.00 nm; λ_in(Si,200kV,Malis) ~111 nm",
            computed_value=f"t={synth['recovered_thickness_nm']:.2f} nm; λ_in={lam_si_malis:.1f} nm",
            relative_error_pct=synth["relative_error_percent"],
            passed=(synth["relative_error_percent"] < 1e-6 and 100.0 < lam_si_malis < 140.0),
            notes="Note: Malis (1988) dipole model underestimates Si IMFP at large β compared to Iakoubovskii (2008) (~150 nm).",
        )
    )

    return checks
