"""Physical constants, relativistic helpers, and preset microscope/material data."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

# Exact CODATA / SI physical constants
H_PLANCK = 6.62607015e-34       # J*s
M_E = 9.1093837015e-31          # kg (electron rest mass)
E_CHARGE = 1.602176634e-19      # C
C_LIGHT = 299792458.0           # m/s
N_AVOGADRO = 6.02214076e23      # mol^-1
A_BOHR_M = 5.29177210903e-11    # m
E_REST_KEV = (M_E * C_LIGHT**2) / (E_CHARGE * 1e3)  # ~510.99895 keV


def electron_wavelength_nm(e0_kev: float) -> float:
    """Compute relativistic electron de Broglie wavelength in nm via Eq. (1).

    λ = h / sqrt(2 m0 e V (1 + e V / (2 m0 c^2)))
    """
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")
    v_volts = e0_kev * 1e3
    rel_term = 1.0 + (E_CHARGE * v_volts) / (2.0 * M_E * C_LIGHT**2)
    denom = math.sqrt(2.0 * M_E * E_CHARGE * v_volts * rel_term)
    return (H_PLANCK / denom) * 1e9


def lorentz_gamma(e0_kev: float) -> float:
    """Relativistic Lorentz factor γ = 1 + E0 / (m0 c^2)."""
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")
    return 1.0 + e0_kev / E_REST_KEV


def beta_over_c(e0_kev: float) -> float:
    """Dimensionless electron speed v / c = sqrt(1 - 1 / γ^2)."""
    gamma = lorentz_gamma(e0_kev)
    return math.sqrt(1.0 - 1.0 / (gamma**2))


def relativistic_factor_fr(e0_kev: float) -> float:
    """Relativistic correction factor F_r for Eq. (3) beam broadening.

    Derived from p*v = γ m0 v^2 = 2 E0 (1 + E0/(2 m0 c^2)) / (1 + E0/(m0 c^2)),
    so replacing non-relativistic E0 in Rutherford scattering gives F_r / E0 with
    F_r = (1 + E0 / 511) / (1 + E0 / 1022).
    """
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")
    return (1.0 + e0_kev / E_REST_KEV) / (1.0 + e0_kev / (2.0 * E_REST_KEV))


def relativistic_factor_malis(e0_kev: float) -> float:
    """Relativistic factor F in Malis et al. (1988) IMFP formula.

    F = (1 + E0 / 1022) / (1 + E0 / 511)^2
    """
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")
    return (1.0 + e0_kev / (2.0 * E_REST_KEV)) / ((1.0 + e0_kev / E_REST_KEV) ** 2)


@dataclass(frozen=True)
class MicroscopePreset:
    name: str
    e0_kev: float
    cs_mm: float
    cc_mm: float
    delta_e_ev: float
    d_src_nm: float
    beta_mrad: float
    beam_current_pa: float
    description: str


@dataclass(frozen=True)
class MaterialPreset:
    name: str
    formula: str
    z_eff: float
    a_eff_g_mol: float
    density_g_cm3: float
    edge_name: str
    edge_energy_ev: float
    xray_line: str
    xray_energy_kev: float
    k_factor_si: float        # Representative Cliff-Lorimer k_{X,Si}
    zeta_factor_kg_m2: float  # Representative zeta factor (kg/m^2 per count*electron proxy)
    mass_abs_coeff_cm2_g: float  # Self-absorption mass attenuation coeff (cm^2/g)
    notes: str


MICROSCOPE_PRESETS: Dict[str, MicroscopePreset] = {
    "Aberration-Corrected STEM (200 kV)": MicroscopePreset(
        name="Aberration-Corrected STEM (200 kV)",
        e0_kev=200.0,
        cs_mm=0.005,      # 5 um residual Cs
        cc_mm=1.2,
        delta_e_ev=0.7,   # Cold FEG / standard Schottky
        d_src_nm=0.05,
        beta_mrad=30.0,
        beam_current_pa=50.0,
        description="Modern probe-corrected 200 kV FEG-STEM (atomic-resolution analytical mode).",
    ),
    "Low-Voltage STEM (80 kV, Corrected)": MicroscopePreset(
        name="Low-Voltage STEM (80 kV, Corrected)",
        e0_kev=80.0,
        cs_mm=0.002,
        cc_mm=1.0,
        delta_e_ev=0.35,  # Monochromated / Cold-FEG
        d_src_nm=0.06,
        beta_mrad=35.0,
        beam_current_pa=30.0,
        description="80 kV aberration-corrected STEM for beam-sensitive 2D/organic/light-element samples.",
    ),
    "High-Voltage Analytical STEM (300 kV)": MicroscopePreset(
        name="High-Voltage Analytical STEM (300 kV)",
        e0_kev=300.0,
        cs_mm=0.005,
        cc_mm=1.4,
        delta_e_ev=0.8,
        d_src_nm=0.045,
        beta_mrad=25.0,
        beam_current_pa=80.0,
        description="300 kV probe-corrected STEM for reduced beam broadening in thicker foils.",
    ),
    "Uncorrected Conventional FEG-STEM (200 kV)": MicroscopePreset(
        name="Uncorrected Conventional FEG-STEM (200 kV)",
        e0_kev=200.0,
        cs_mm=1.2,        # Uncorrected objective lens
        cc_mm=1.5,
        delta_e_ev=0.8,
        d_src_nm=0.12,
        beta_mrad=15.0,
        beam_current_pa=100.0,
        description="Conventional uncorrected 200 kV FEG-STEM demonstrating spherical aberration limits.",
    ),
}


MATERIAL_PRESETS: Dict[str, MaterialPreset] = {
    "Silicon (Si)": MaterialPreset(
        name="Silicon (Si)",
        formula="Si",
        z_eff=14.0,
        a_eff_g_mol=28.085,
        density_g_cm3=2.33,
        edge_name="Si L2,3",
        edge_energy_ev=99.0,
        xray_line="Si Kα",
        xray_energy_kev=1.74,
        k_factor_si=1.00,
        zeta_factor_kg_m2=500.0,
        mass_abs_coeff_cm2_g=350.0,
        notes="Low-Z semiconductor standard; small beam broadening, low-loss EELS plasmon at ~16.7 eV.",
    ),
    "Titanium Dioxide (TiO2)": MaterialPreset(
        name="Titanium Dioxide (TiO2)",
        formula="TiO2",
        z_eff=12.67,
        a_eff_g_mol=26.62,
        density_g_cm3=4.23,
        edge_name="O K / Ti L2,3",
        edge_energy_ev=532.0,
        xray_line="Ti Kα",
        xray_energy_kev=4.51,
        k_factor_si=1.18,
        zeta_factor_kg_m2=420.0,
        mass_abs_coeff_cm2_g=120.0,
        notes="Oxide interface system; O K edge ideal for EELS, Ti Kα strong in EDS.",
    ),
    "Copper (Cu)": MaterialPreset(
        name="Copper (Cu)",
        formula="Cu",
        z_eff=29.0,
        a_eff_g_mol=63.546,
        density_g_cm3=8.96,
        edge_name="Cu L2,3",
        edge_energy_ev=931.0,
        xray_line="Cu Kα",
        xray_energy_kev=8.05,
        k_factor_si=1.56,
        zeta_factor_kg_m2=480.0,
        mass_abs_coeff_cm2_g=52.0,
        notes="Medium-Z dense metal; stronger beam broadening b90, core-loss EELS at 931 eV has short delocalization.",
    ),
    "Strontium Titanate (SrTiO3)": MaterialPreset(
        name="Strontium Titanate (SrTiO3)",
        formula="SrTiO3",
        z_eff=16.8,
        a_eff_g_mol=36.70,
        density_g_cm3=5.12,
        edge_name="Ti L2,3 / O K",
        edge_energy_ev=456.0,
        xray_line="Sr Lα / Ti Kα",
        xray_energy_kev=1.81,
        k_factor_si=1.35,
        zeta_factor_kg_m2=520.0,
        mass_abs_coeff_cm2_g=2800.0,
        notes="Classic atomic-resolution perovskite oxide; significant soft X-ray absorption for Sr L / O K.",
    ),
    "Gold (Au)": MaterialPreset(
        name="Gold (Au)",
        formula="Au",
        z_eff=79.0,
        a_eff_g_mol=196.97,
        density_g_cm3=19.32,
        edge_name="Au M4,5",
        edge_energy_ev=2206.0,
        xray_line="Au Lα",
        xray_energy_kev=9.71,
        k_factor_si=4.20,
        zeta_factor_kg_m2=950.0,
        mass_abs_coeff_cm2_g=128.0,
        notes="High-Z heavy element; severe elastic beam broadening with thickness; EDS M/L lines preferred over >2 keV EELS.",
    ),
}
