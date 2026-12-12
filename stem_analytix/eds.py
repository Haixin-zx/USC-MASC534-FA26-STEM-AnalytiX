"""Module 3: EDS Quantification & Detection Limits (Eqs. 5, 6, and 9)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

import numpy as np

from .constants import E_CHARGE


@dataclass(frozen=True)
class EdsQuantResult:
    c_a_cliff_lorimer: float
    c_b_cliff_lorimer: float
    c_a_zeta_raw: float
    c_a_zeta_abs_corrected: float
    absorption_factor_a: float
    electron_dose_electrons: float
    snr: float
    min_signal_counts_snr3: float
    mmf_wt_fraction: float
    mmf_wt_percent: float
    mdm_grams: float
    thin_film_assumption_valid: bool


def electron_dose_from_probe(beam_current_pa: float, dwell_time_s: float) -> float:
    """Total incident electrons D_e = I_beam * tau / e."""
    if beam_current_pa <= 0 or dwell_time_s <= 0:
        raise ValueError("Beam current and dwell time must be positive.")
    i_amps = beam_current_pa * 1e-12
    return (i_amps * dwell_time_s) / E_CHARGE


def cliff_lorimer_binary(ia_counts: float, ib_counts: float, k_ab: float) -> tuple[float, float]:
    """Binary Cliff-Lorimer thin-film ratio Eq. (5): C_A / C_B = k_AB (I_A / I_B), C_A + C_B = 1."""
    if ia_counts < 0 or ib_counts <= 0 or k_ab <= 0:
        raise ValueError("Counts must be non-negative (I_B > 0) and k_AB > 0.")
    ratio = k_ab * (ia_counts / ib_counts)
    ca = ratio / (1.0 + ratio)
    cb = 1.0 - ca
    return ca, cb


def absorption_path_factor(
    mu_over_rho_cm2_g: float,
    density_g_cm3: float,
    thickness_nm: float,
    takeoff_angle_deg: float = 20.0,
) -> float:
    """Thin-film self-absorption correction factor A_i = (1 - exp(-χ ρ t)) / (χ ρ t).

    Where χ = (μ/ρ) / sin(θ_takeoff) in cm^2/g, ρ in g/cm^3, and t converted to cm.
    Factor approaches 1.0 in the thin-film limit and drops below 1.0 as absorption grows.
    """
    if mu_over_rho_cm2_g < 0 or density_g_cm3 <= 0 or thickness_nm < 0:
        raise ValueError("Invalid absorption inputs.")
    if not (0.0 < takeoff_angle_deg <= 90.0):
        raise ValueError("Take-off angle must be in (0, 90] degrees.")
    if thickness_nm == 0 or mu_over_rho_cm2_g == 0:
        return 1.0
    t_cm = thickness_nm * 1e-7
    chi = mu_over_rho_cm2_g / math.sin(math.radians(takeoff_angle_deg))
    x = chi * density_g_cm3 * t_cm
    if x < 1e-6:
        return 1.0 - 0.5 * x
    return (1.0 - math.exp(-x)) / x


def eds_snr(signal_counts: float, background_counts: float, h_bg: float = 1.0) -> float:
    """Signal-to-noise ratio Eq. (9): SNR = S / sqrt(S + h B)."""
    if signal_counts < 0 or background_counts < 0 or h_bg < 0:
        raise ValueError("Signal, background, and h_bg must be non-negative.")
    denom = math.sqrt(signal_counts + h_bg * background_counts)
    return 0.0 if denom == 0 else signal_counts / denom


def min_detectable_signal_snr3(background_counts: float, h_bg: float = 1.0, target_snr: float = 3.0) -> float:
    """Solve S / sqrt(S + h B) = target_snr analytically for minimum detectable counts S_min.

    S^2 - target_snr^2 * S - target_snr^2 * h_bg * B = 0
    """
    if background_counts < 0 or h_bg < 0 or target_snr <= 0:
        raise ValueError("Invalid SNR detection parameters.")
    k2 = target_snr**2
    return 0.5 * (k2 + math.sqrt(k2**2 + 4.0 * k2 * h_bg * background_counts))


def analyze_eds(
    ia_counts: float,
    ib_counts: float,
    bg_a_counts: float,
    k_ab: float,
    zeta_a_kg_m2: float,
    density_g_cm3: float,
    thickness_nm: float,
    beam_current_pa: float,
    dwell_time_s: float,
    d_eff_eds_nm: float,
    mu_over_rho_a_cm2_g: float,
    takeoff_angle_deg: float = 20.0,
    h_bg: float = 1.0,
) -> EdsQuantResult:
    """Evaluate Cliff-Lorimer, ζ-factor (with absorption), MMF, and MDM (SNR=3).

    Uses Watanabe & Williams (2006) Eq. (6) directly in SI units:
      ρ t = ζ_A * I_A / (C_A * D_e * A_abs)
    where ρt is in kg/m^2, D_e = I_beam * τ / e is total incident electrons,
    and ζ_A is in kg/m^2 (typically ~400–1000 kg/m^2).
    """
    if thickness_nm <= 0 or density_g_cm3 <= 0 or zeta_a_kg_m2 <= 0 or d_eff_eds_nm <= 0:
        raise ValueError("Thickness, density, zeta_A, and interaction diameter must be positive.")

    ca_cl, cb_cl = cliff_lorimer_binary(ia_counts, ib_counts, k_ab)
    d_e = electron_dose_from_probe(beam_current_pa, dwell_time_s)

    # Mass thickness ρt in kg/m^2: ρ (g/cm^3) * 1e3 = kg/m^3; t (nm) * 1e-9 = m => ρt_kg_m2 = ρ * t * 1e-6
    rho_t_kg_m2 = (density_g_cm3 * 1e3) * (thickness_nm * 1e-9)

    abs_factor = absorption_path_factor(mu_over_rho_a_cm2_g, density_g_cm3, thickness_nm, takeoff_angle_deg)
    ca_zeta_raw = (zeta_a_kg_m2 * ia_counts) / (rho_t_kg_m2 * d_e)
    # With self-absorption correction: measured intensity I_A is attenuated by abs_factor
    ca_zeta_corr = ca_zeta_raw / max(abs_factor, 1e-9)

    snr = eds_snr(ia_counts, bg_a_counts, h_bg=h_bg)
    s_min = min_detectable_signal_snr3(bg_a_counts, h_bg=h_bg, target_snr=3.0)

    # MMF from Eq. (6) & SNR=3: C_min = (ζ_A * S_min) / (ρt * D_e * A_abs)
    mmf = min(1.0, (zeta_a_kg_m2 * s_min) / (rho_t_kg_m2 * d_e * max(abs_factor, 1e-9)))

    # MDM = MMF * excited interaction mass in grams: M_excited = ρ (g/cm^3) * [π (d_eff/2)^2 * t] (cm^3)
    area_cm2 = math.pi * ((d_eff_eds_nm * 1e-7) / 2.0) ** 2
    vol_cm3 = area_cm2 * (thickness_nm * 1e-7)
    excited_mass_g = density_g_cm3 * vol_cm3
    mdm_g = mmf * excited_mass_g

    return EdsQuantResult(
        c_a_cliff_lorimer=ca_cl,
        c_b_cliff_lorimer=cb_cl,
        c_a_zeta_raw=ca_zeta_raw,
        c_a_zeta_abs_corrected=ca_zeta_corr,
        absorption_factor_a=abs_factor,
        electron_dose_electrons=d_e,
        snr=snr,
        min_signal_counts_snr3=s_min,
        mmf_wt_fraction=mmf,
        mmf_wt_percent=mmf * 100.0,
        mdm_grams=mdm_g,
        thin_film_assumption_valid=(abs_factor >= 0.90),
    )


def sweep_eds_detection_limits(
    dwell_times_s: np.ndarray,
    beam_current_pa: float,
    bg_rate_cps_per_pa: float,
    zeta_a_kg_m2: float,
    density_g_cm3: float,
    thickness_nm: float,
    d_eff_eds_nm: float,
    mu_over_rho_a_cm2_g: float,
    takeoff_angle_deg: float = 20.0,
    h_bg: float = 1.0,
) -> Dict[str, np.ndarray]:
    """Compute MMF (%) and MDM (g) versus total acquisition time / electron dose."""
    d_e_arr = np.array([electron_dose_from_probe(beam_current_pa, float(tau)) for tau in dwell_times_s])
    bg_counts = bg_rate_cps_per_pa * beam_current_pa * dwell_times_s
    s_min_arr = np.array([min_detectable_signal_snr3(float(b), h_bg=h_bg) for b in bg_counts])

    rho_t_kg_m2 = (density_g_cm3 * 1e3) * (thickness_nm * 1e-9)
    abs_factor = absorption_path_factor(mu_over_rho_a_cm2_g, density_g_cm3, thickness_nm, takeoff_angle_deg)
    mmf_arr = np.minimum(
        1.0,
        (zeta_a_kg_m2 * s_min_arr) / (rho_t_kg_m2 * d_e_arr * max(abs_factor, 1e-9)),
    )

    area_cm2 = math.pi * ((d_eff_eds_nm * 1e-7) / 2.0) ** 2
    excited_mass_g = density_g_cm3 * area_cm2 * (thickness_nm * 1e-7)
    mdm_arr = mmf_arr * excited_mass_g

    return {
        "dwell_time_s": np.asarray(dwell_times_s, dtype=float),
        "electron_dose": d_e_arr,
        "mmf_wt_percent": mmf_arr * 100.0,
        "mdm_grams": mdm_arr,
    }
