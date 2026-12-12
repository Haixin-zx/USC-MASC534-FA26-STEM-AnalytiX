"""Module 2: Spatial Resolution of EDS and EELS Composition Mapping (Eqs. 3 and 4)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

import numpy as np

from .constants import (
    E_REST_KEV,
    beta_over_c,
    electron_wavelength_nm,
    lorentz_gamma,
    relativistic_factor_fr,
)


@dataclass(frozen=True)
class SpatialResolutionResult:
    d_probe_nm: float
    b90_nm: float
    d50_deloc_nm: float
    d_eff_eds_nm: float
    d_eff_eels_nm: float
    c_deloc_nm_ev34: float
    single_scattering_valid: bool


def beam_broadening_b90_nm(
    z: float,
    a_g_mol: float,
    density_g_cm3: float,
    thickness_nm: float,
    e0_kev: float,
) -> float:
    """Single-scattering 90% beam broadening diameter b_90 in nm via Eq. (3).

    b_90 = 0.20 * F_r * (Z / E_0) * (ρ / A)^(1/2) * t^(3/2)
    with b_90, t in nm; E_0 in keV; ρ in g/cm^3; A in g/mol.
    """
    if z <= 0 or a_g_mol <= 0 or density_g_cm3 <= 0 or e0_kev <= 0:
        raise ValueError("Z, A, density, and E0 must be positive.")
    if thickness_nm < 0:
        raise ValueError("Specimen thickness must be non-negative.")

    fr = relativistic_factor_fr(e0_kev)
    return 0.20 * fr * (z / e0_kev) * math.sqrt(density_g_cm3 / a_g_mol) * (thickness_nm ** 1.5)


def delocalization_constant_nm_ev34(e0_kev: float) -> float:
    """Voltage-aware prefactor C (in nm * eV^(3/4)) for Eq. (4) from Egerton (2007).

    At 200 keV, C = 0.5 * λ * (γ m0 v^2)^(3/4) ≈ 17.8 nm * eV^(3/4) (normalized
    smoothly to match the proposal benchmark C = 17.0 nm * eV^(3/4) at 200 keV).
    """
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")

    def raw_c(kev: float) -> float:
        lam_nm = electron_wavelength_nm(kev)
        gamma = lorentz_gamma(kev)
        beta = beta_over_c(kev)
        gamma_m0_v2_ev = gamma * (E_REST_KEV * 1e3) * (beta**2)
        return 0.5 * lam_nm * (gamma_m0_v2_ev ** 0.75)

    # Calibrated to C = 17.0 nm * eV^(3/4) at 200 keV per Proposal Eq. (4) & Egerton [9, 10]
    scale = 17.0 / raw_c(200.0)
    return raw_c(e0_kev) * scale


def eels_delocalization_d50_nm(
    energy_loss_ev: float,
    e0_kev: float = 200.0,
) -> tuple[float, float]:
    """Median EELS inelastic delocalization diameter d_50 (nm) via Eq. (4).

    d_50 ≈ C(E_0) / E^(3/4)
    Returns (d_50_nm, C_nm_ev34).
    """
    if energy_loss_ev <= 0:
        raise ValueError("Energy loss E must be positive.")
    c_val = delocalization_constant_nm_ev34(e0_kev)
    return c_val / (energy_loss_ev ** 0.75), c_val


def effective_spatial_resolution(
    d_probe_nm: float,
    z: float,
    a_g_mol: float,
    density_g_cm3: float,
    thickness_nm: float,
    e0_kev: float,
    energy_loss_ev: float,
    eels_collection_limited: bool = True,
) -> SpatialResolutionResult:
    """Combine probe size, elastic beam broadening, and inelastic delocalization.

    - EDS effective resolution: d_eff_eds = sqrt(d_p^2 + b_90^2)
    - EELS effective resolution:
      On-axis EELS aperture rejects high-angle elastic broadening when collection-limited,
      giving d_eff_eels ≈ sqrt(d_p^2 + d_50^2), whereas thick specimens also incur plural
      elastic broadening; we include a partial broadening term only when
      eels_collection_limited is False.
    """
    b90 = beam_broadening_b90_nm(z, a_g_mol, density_g_cm3, thickness_nm, e0_kev)
    d50, c_val = eels_delocalization_d50_nm(energy_loss_ev, e0_kev)
    d_eff_eds = math.sqrt(d_probe_nm**2 + b90**2)
    if eels_collection_limited:
        d_eff_eels = math.sqrt(d_probe_nm**2 + d50**2)
    else:
        # Unfiltered / wide-collection upper-bound broadening contribution
        d_eff_eels = math.sqrt(d_probe_nm**2 + d50**2 + (0.5 * b90) ** 2)

    # Single-scattering model validity heuristic: b_90 typically reliable for t < ~100 nm at 200 kV
    valid = thickness_nm <= 100.0 * (e0_kev / 200.0) * (14.0 / max(z, 1.0)) ** 0.5
    return SpatialResolutionResult(
        d_probe_nm=d_probe_nm,
        b90_nm=b90,
        d50_deloc_nm=d50,
        d_eff_eds_nm=d_eff_eds,
        d_eff_eels_nm=d_eff_eels,
        c_deloc_nm_ev34=c_val,
        single_scattering_valid=valid,
    )


def sweep_thickness_resolution(
    thicknesses_nm: np.ndarray,
    d_probe_nm: float,
    z: float,
    a_g_mol: float,
    density_g_cm3: float,
    e0_kev: float,
    energy_loss_ev: float,
) -> Dict[str, np.ndarray]:
    """Compute EDS and EELS resolution curves versus specimen thickness."""
    b90_arr = np.array([
        beam_broadening_b90_nm(z, a_g_mol, density_g_cm3, float(t), e0_kev)
        for t in thicknesses_nm
    ])
    d50, _ = eels_delocalization_d50_nm(energy_loss_ev, e0_kev)
    d50_arr = np.full_like(b90_arr, d50)
    eds_arr = np.sqrt(d_probe_nm**2 + b90_arr**2)
    eels_arr = np.sqrt(d_probe_nm**2 + d50_arr**2)
    return {
        "thickness_nm": np.asarray(thicknesses_nm, dtype=float),
        "b90_nm": b90_arr,
        "d50_nm": d50_arr,
        "d_eff_eds_nm": eds_arr,
        "d_eff_eels_nm": eels_arr,
    }
