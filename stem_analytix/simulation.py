"""Module 5 (Optional / Lightweight): Simulated EDS & EELS Composition Mapping."""

from __future__ import annotations

from typing import Dict
import numpy as np
from scipy.ndimage import gaussian_filter


def simulate_interface_maps(
    d_eff_eds_nm: float,
    d_eff_eels_nm: float,
    fov_nm: float = 20.0,
    n_pixels: int = 80,
    interface_width_nm: float = 0.4,
    eds_peak_counts: float = 40.0,
    eels_peak_counts: float = 300.0,
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """Simulate a 2D sharp step-interface / core-shell precipitate map comparing EDS vs EELS.

    Uses Gaussian PSF approximation with FWHM ≈ d_eff (σ = d_eff / 2.3548) and Poisson counting statistics.
    """
    rng = np.random.default_rng(seed)
    pixel_nm = fov_nm / n_pixels
    coords = np.linspace(-fov_nm / 2.0, fov_nm / 2.0, n_pixels)
    xx, yy = np.meshgrid(coords, coords)
    r = np.sqrt(xx**2 + yy**2)

    # Ground-truth core-shell nanoparticle: radius 4.0 nm with smooth diffuse interface
    radius_nm = fov_nm * 0.22
    truth = 0.5 * (1.0 - np.tanh((r - radius_nm) / max(interface_width_nm, 0.05)))

    sigma_eds_px = (d_eff_eds_nm / 2.3548) / pixel_nm
    sigma_eels_px = (d_eff_eels_nm / 2.3548) / pixel_nm

    eds_ideal = gaussian_filter(truth, sigma=sigma_eds_px, mode="nearest")
    eels_ideal = gaussian_filter(truth, sigma=sigma_eels_px, mode="nearest")

    eds_noisy = rng.poisson(np.clip(eds_ideal * eds_peak_counts + 3.0, 0.0, None))
    eels_noisy = rng.poisson(np.clip(eels_ideal * eels_peak_counts + 20.0, 0.0, None))

    mid = n_pixels // 2
    return {
        "coords_nm": coords,
        "truth_2d": truth,
        "eds_ideal_2d": eds_ideal,
        "eels_ideal_2d": eels_ideal,
        "eds_noisy_2d": eds_noisy,
        "eels_noisy_2d": eels_noisy,
        "truth_profile": truth[mid, :],
        "eds_profile": (eds_noisy[mid, :] - 3.0) / max(eds_peak_counts, 1e-6),
        "eels_profile": (eels_noisy[mid, :] - 20.0) / max(eels_peak_counts, 1e-6),
    }
