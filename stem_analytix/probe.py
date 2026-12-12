"""Module 1: STEM Probe Formation Physics (Eqs. 1 and 2)."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

import numpy as np
from scipy.optimize import minimize_scalar

from .constants import electron_wavelength_nm


@dataclass(frozen=True)
class ProbeComponents:
    alpha_mrad: float
    wavelength_nm: float
    d_diff_nm: float
    d_cs_nm: float
    d_cc_nm: float
    d_src_nm: float
    d_probe_nm: float


def probe_components(
    alpha_mrad: float,
    e0_kev: float,
    cs_mm: float,
    cc_mm: float,
    delta_e_ev: float,
    d_src_nm: float,
) -> ProbeComponents:
    """Compute probe diameter components and total probe size in nm via Eqs. (1) and (2).

    Eq. (2): d_p^2 = (0.6 λ / α)^2 + (C_s α^3)^2 + (C_c α ΔE / E_0)^2 + d_src^2
    Units:
      - λ in nm
      - α in rad (input in mrad)
      - C_s, C_c in mm -> converted to nm (1 mm = 1e6 nm)
      - ΔE in eV, E_0 in keV -> converted to eV
      - d_src in nm
    """
    if alpha_mrad <= 0:
        raise ValueError("Convergence semi-angle alpha_mrad must be positive.")
    if e0_kev <= 0:
        raise ValueError("Accelerating energy e0_kev must be positive.")
    if cs_mm < 0 or cc_mm < 0 or delta_e_ev < 0 or d_src_nm < 0:
        raise ValueError("Aberration coefficients, energy spread, and source size must be non-negative.")

    lam_nm = electron_wavelength_nm(e0_kev)
    alpha_rad = alpha_mrad * 1e-3
    cs_nm = cs_mm * 1e6
    cc_nm = cc_mm * 1e6
    e0_ev = e0_kev * 1e3

    d_diff = 0.6 * lam_nm / alpha_rad
    d_cs = cs_nm * (alpha_rad**3)
    d_cc = cc_nm * alpha_rad * (delta_e_ev / e0_ev)
    d_probe = math.sqrt(d_diff**2 + d_cs**2 + d_cc**2 + d_src_nm**2)

    return ProbeComponents(
        alpha_mrad=alpha_mrad,
        wavelength_nm=lam_nm,
        d_diff_nm=d_diff,
        d_cs_nm=d_cs,
        d_cc_nm=d_cc,
        d_src_nm=d_src_nm,
        d_probe_nm=d_probe,
    )


def optimize_convergence_angle(
    e0_kev: float,
    cs_mm: float,
    cc_mm: float,
    delta_e_ev: float,
    d_src_nm: float,
    alpha_bounds_mrad: tuple[float, float] = (0.5, 100.0),
) -> ProbeComponents:
    """Find convergence semi-angle α_opt (mrad) minimizing total probe diameter d_p."""
    # Pure diffraction limit analytical edge case (Cs = Cc = 0): upper bound minimizes d_diff
    if cs_mm == 0 and (cc_mm == 0 or delta_e_ev == 0):
        return probe_components(alpha_bounds_mrad[1], e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)

    def objective(alpha_mrad: float) -> float:
        return probe_components(alpha_mrad, e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm).d_probe_nm

    res = minimize_scalar(objective, bounds=alpha_bounds_mrad, method="bounded")
    return probe_components(float(res.x), e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)


def sweep_convergence_angle(
    alphas_mrad: np.ndarray,
    e0_kev: float,
    cs_mm: float,
    cc_mm: float,
    delta_e_ev: float,
    d_src_nm: float,
) -> Dict[str, np.ndarray]:
    """Evaluate all probe terms over an array of convergence semi-angles."""
    comps = [
        probe_components(float(a), e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)
        for a in alphas_mrad
    ]
    return {
        "alpha_mrad": np.asarray(alphas_mrad, dtype=float),
        "d_diff_nm": np.array([c.d_diff_nm for c in comps]),
        "d_cs_nm": np.array([c.d_cs_nm for c in comps]),
        "d_cc_nm": np.array([c.d_cc_nm for c in comps]),
        "d_src_nm": np.array([c.d_src_nm for c in comps]),
        "d_probe_nm": np.array([c.d_probe_nm for c in comps]),
    }
