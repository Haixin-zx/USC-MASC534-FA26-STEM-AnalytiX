"""Module 4: EELS Quantification & Detection Limits (Eqs. 7, 8, and 9)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

import numpy as np

from .constants import N_AVOGADRO, relativistic_factor_malis
from .eds import eds_snr, min_detectable_signal_snr3


@dataclass(frozen=True)
class EelsQuantResult:
    lambda_in_malis_nm: float
    t_over_lambda: float
    thickness_nm: float
    sigma_k_cm2: float
    areal_density_atoms_nm2: float
    atomic_fraction_est: float
    snr: float
    mmf_atomic_fraction: float
    mmf_at_percent: float
    plural_scattering_warning: bool


def malis_inelastic_mfp_nm(e0_kev: float, z_eff: float, beta_mrad: float) -> float:
    """Inelastic mean free path λ_in (nm) via Malis, Cheng & Egerton (1988).

    λ_in = 106 * F * (E_0 / E_m) / ln(2 * β * E_0 / E_m)
    where E_m = 7.6 * Z_eff^0.36 (eV), E_0 in keV, β in mrad.
    """
    if e0_kev <= 0 or z_eff <= 0 or beta_mrad <= 0:
        raise ValueError("E0, Z_eff, and collection angle beta must be positive.")
    f_rel = relativistic_factor_malis(e0_kev)
    e_m = 7.6 * (z_eff ** 0.36)
    arg = (2.0 * beta_mrad * e0_kev) / e_m
    if arg <= 1.0:
        raise ValueError("2 * beta * E0 / E_m must exceed 1.0 for Malis log argument.")
    return 106.0 * f_rel * (e0_kev / e_m) / math.log(arg)


def log_ratio_thickness_nm(i_total: float, i_zero_loss: float, lambda_in_nm: float) -> tuple[float, float]:
    """Compute relative thickness t/λ_in and absolute thickness t (nm) via Eq. (7).

    t / λ_in = ln(I_t / I_0)
    """
    if i_zero_loss <= 0 or i_total < i_zero_loss or lambda_in_nm <= 0:
        raise ValueError("Require I_t >= I_0 > 0 and lambda_in_nm > 0.")
    t_over_lam = math.log(i_total / i_zero_loss)
    return t_over_lam, t_over_lam * lambda_in_nm


def hydrogenic_partial_cross_section_cm2(
    edge_energy_ev: float,
    delta_ev: float,
    beta_mrad: float,
    e0_kev: float,
    oscillator_strength_proxy: float = 1.0,
) -> float:
    """Compact Bethe-hydrogenic scaling estimate for partial ionization cross section σ_k(β, Δ) in cm^2.

    Follows Egerton (2011) Ch. 3 dipole Bethe scaling:
      σ_k(β, Δ) ∝ (1 / (E_0 * E_k)) * ln(1 + (β / θ_E)^2) * [1 - (E_k / (E_k + Δ))^s]
    Calibrated to order 10^-20 cm^2 for K/L edges at 200 keV (e.g. O K ~ 1.5e-20 cm^2 at Δ=50 eV, β=30 mrad).
    For exact Hartree-Slater edges, users may override σ_k directly in the UI.
    """
    if edge_energy_ev <= 0 or delta_ev <= 0 or beta_mrad <= 0 or e0_kev <= 0:
        raise ValueError("Edge energy, integration window Δ, β, and E0 must be positive.")
    theta_e_mrad = (edge_energy_ev / (2.0 * e0_kev * 1e3)) * 1e3  # approximate θ_E in mrad
    angular_factor = math.log(1.0 + (beta_mrad / max(theta_e_mrad, 1e-4)) ** 2)
    window_factor = 1.0 - (edge_energy_ev / (edge_energy_ev + delta_ev)) ** 2.2
    # Empirical Bethe normalization factor yielding realistic ~10^-21 to 10^-19 cm^2 core-loss cross sections
    sigma_cm2 = 1.2e-15 * oscillator_strength_proxy * (1.0 / (e0_kev * edge_energy_ev)) * angular_factor * window_factor
    return sigma_cm2


def eels_areal_density_atoms_nm2(
    ik_counts: float,
    il_counts: float,
    sigma_k_cm2: float,
) -> float:
    """Areal atomic density N_k (atoms / nm^2) via Eq. (8): N_k = I_k(β, Δ) / (I_l(β, Δ) * σ_k(β, Δ))."""
    if ik_counts < 0 or il_counts <= 0 or sigma_k_cm2 <= 0:
        raise ValueError("Require I_k >= 0, I_l > 0, and sigma_k > 0.")
    sigma_nm2 = sigma_k_cm2 * 1e14  # 1 cm^2 = 1e14 nm^2
    return ik_counts / (il_counts * sigma_nm2)


def analyze_eels(
    i_total: float,
    i_zero_loss: float,
    ik_edge_counts: float,
    il_lowloss_counts: float,
    bg_edge_counts: float,
    e0_kev: float,
    z_eff: float,
    a_eff_g_mol: float,
    density_g_cm3: float,
    beta_mrad: float,
    edge_energy_ev: float,
    delta_ev: float = 50.0,
    custom_lambda_nm: float | None = None,
    custom_sigma_cm2: float | None = None,
    h_bg: float = 2.0,
) -> EelsQuantResult:
    """Full EELS log-ratio thickness, areal density, atomic fraction, and MMF (SNR=3)."""
    lam_malis = malis_inelastic_mfp_nm(e0_kev, z_eff, beta_mrad)
    lam_used = custom_lambda_nm if (custom_lambda_nm and custom_lambda_nm > 0) else lam_malis
    t_over_lam, thickness_nm = log_ratio_thickness_nm(i_total, i_zero_loss, lam_used)

    sigma_cm2 = (
        custom_sigma_cm2
        if (custom_sigma_cm2 and custom_sigma_cm2 > 0)
        else hydrogenic_partial_cross_section_cm2(edge_energy_ev, delta_ev, beta_mrad, e0_kev)
    )
    nk_nm2 = eels_areal_density_atoms_nm2(ik_edge_counts, il_lowloss_counts, sigma_cm2)

    # Total matrix atomic areal density N_total (atoms / nm^2) = (ρ N_A / A) * t
    n_vol_atoms_cm3 = (density_g_cm3 * N_AVOGADRO) / a_eff_g_mol
    n_total_atoms_nm2 = n_vol_atoms_cm3 * (thickness_nm * 1e-7) * 1e-14
    atomic_frac = (nk_nm2 / n_total_atoms_nm2) if n_total_atoms_nm2 > 0 else 0.0

    snr = eds_snr(ik_edge_counts, bg_edge_counts, h_bg=h_bg)
    s_min = min_detectable_signal_snr3(bg_edge_counts, h_bg=h_bg, target_snr=3.0)
    nk_min = eels_areal_density_atoms_nm2(s_min, il_lowloss_counts, sigma_cm2)
    mmf_at = min(1.0, (nk_min / n_total_atoms_nm2) if n_total_atoms_nm2 > 0 else 1.0)

    return EelsQuantResult(
        lambda_in_malis_nm=lam_used,
        t_over_lambda=t_over_lam,
        thickness_nm=thickness_nm,
        sigma_k_cm2=sigma_cm2,
        areal_density_atoms_nm2=nk_nm2,
        atomic_fraction_est=atomic_frac,
        snr=snr,
        mmf_atomic_fraction=mmf_at,
        mmf_at_percent=mmf_at * 100.0,
        plural_scattering_warning=(t_over_lam > 1.0),
    )


def synthetic_eels_thickness_recovery(
    true_thickness_nm: float,
    lambda_in_nm: float,
    incident_counts: float = 1e6,
) -> Dict[str, float]:
    """Generate a synthetic Poisson-governed zero-loss + plasmon spectrum and recover t via Eq. (7)."""
    if true_thickness_nm < 0 or lambda_in_nm <= 0 or incident_counts <= 0:
        raise ValueError("Invalid synthetic EELS inputs.")
    t_over_lam = true_thickness_nm / lambda_in_nm
    # Poisson plural scattering probability P_n = (t/λ)^n exp(-t/λ) / n!
    i0 = incident_counts * math.exp(-t_over_lam)
    i_total = incident_counts
    _, recovered_t = log_ratio_thickness_nm(i_total, i0, lambda_in_nm)
    return {
        "true_thickness_nm": true_thickness_nm,
        "lambda_in_nm": lambda_in_nm,
        "t_over_lambda": t_over_lam,
        "i_zero_loss": i0,
        "i_total": i_total,
        "recovered_thickness_nm": recovered_t,
        "relative_error_percent": abs(recovered_t - true_thickness_nm) / max(true_thickness_nm, 1e-12) * 100.0,
    }
