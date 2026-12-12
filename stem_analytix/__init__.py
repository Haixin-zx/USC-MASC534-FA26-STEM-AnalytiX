"""STEM-AnalytiX physics package."""

from .constants import (
    MATERIAL_PRESETS,
    MICROSCOPE_PRESETS,
    electron_wavelength_nm,
    relativistic_factor_fr,
)
from .probe import optimize_convergence_angle, probe_components, sweep_convergence_angle
from .resolution import (
    beam_broadening_b90_nm,
    eels_delocalization_d50_nm,
    effective_spatial_resolution,
    sweep_thickness_resolution,
)
from .eds import analyze_eds, cliff_lorimer_binary, sweep_eds_detection_limits
from .eels import analyze_eels, malis_inelastic_mfp_nm, synthetic_eels_thickness_recovery
from .simulation import simulate_interface_maps
from .validation import run_validation_suite

__all__ = [
    "MATERIAL_PRESETS",
    "MICROSCOPE_PRESETS",
    "electron_wavelength_nm",
    "relativistic_factor_fr",
    "optimize_convergence_angle",
    "probe_components",
    "sweep_convergence_angle",
    "beam_broadening_b90_nm",
    "eels_delocalization_d50_nm",
    "effective_spatial_resolution",
    "sweep_thickness_resolution",
    "analyze_eds",
    "cliff_lorimer_binary",
    "sweep_eds_detection_limits",
    "analyze_eels",
    "malis_inelastic_mfp_nm",
    "synthetic_eels_thickness_recovery",
    "simulate_interface_maps",
    "run_validation_suite",
]
