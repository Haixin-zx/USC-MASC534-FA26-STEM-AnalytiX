"""Generate publication-style figures for README.md directly from the STEM-AnalytiX physics engine."""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from stem_analytix.constants import MATERIAL_PRESETS, MICROSCOPE_PRESETS
from stem_analytix.eds import absorption_path_factor, sweep_eds_detection_limits
from stem_analytix.probe import optimize_convergence_angle, sweep_convergence_angle
from stem_analytix.resolution import effective_spatial_resolution, sweep_thickness_resolution
from stem_analytix.simulation import simulate_interface_maps

OUT_DIR = ROOT / "docs" / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 8.5,
    "figure.dpi": 200,
})


def make_fig1() -> None:
    alphas = np.linspace(2.0, 45.0, 200)
    sc_corr = MICROSCOPE_PRESETS["Aberration-Corrected STEM (200 kV)"]
    sc_uncorr = MICROSCOPE_PRESETS["Uncorrected Conventional FEG-STEM (200 kV)"]

    sw_corr = sweep_convergence_angle(alphas, sc_corr.e0_kev, sc_corr.cs_mm, sc_corr.cc_mm, sc_corr.delta_e_ev, sc_corr.d_src_nm)
    sw_uncorr = sweep_convergence_angle(alphas, sc_uncorr.e0_kev, sc_uncorr.cs_mm, sc_uncorr.cc_mm, sc_uncorr.delta_e_ev, sc_uncorr.d_src_nm)
    opt_corr = optimize_convergence_angle(sc_corr.e0_kev, sc_corr.cs_mm, sc_corr.cc_mm, sc_corr.delta_e_ev, sc_corr.d_src_nm)
    opt_uncorr = optimize_convergence_angle(sc_uncorr.e0_kev, sc_uncorr.cs_mm, sc_uncorr.cc_mm, sc_uncorr.delta_e_ev, sc_uncorr.d_src_nm)

    t_grid = np.linspace(2.0, 120.0, 150)
    si = MATERIAL_PRESETS["Silicon (Si)"]
    cu = MATERIAL_PRESETS["Copper (Cu)"]
    r_si = sweep_thickness_resolution(t_grid, opt_corr.d_probe_nm, si.z_eff, si.a_eff_g_mol, si.density_g_cm3, 200.0, si.edge_energy_ev)
    r_cu = sweep_thickness_resolution(t_grid, opt_corr.d_probe_nm, cu.z_eff, cu.a_eff_g_mol, cu.density_g_cm3, 200.0, cu.edge_energy_ev)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
    ax1.loglog(alphas, sw_uncorr["d_probe_nm"], label=f"Uncorrected (Cs=1.2 mm; min {opt_uncorr.d_probe_nm:.2f} nm @ {opt_uncorr.alpha_mrad:.1f} mrad)", lw=2, color="#d62728")
    ax1.loglog(alphas, sw_corr["d_probe_nm"], label=f"Cs-Corrected (Cs=5 um; min {opt_corr.d_probe_nm:.2f} nm @ {opt_corr.alpha_mrad:.1f} mrad)", lw=2.2, color="#1f77b4")
    ax1.loglog(alphas, sw_corr["d_diff_nm"], "--", label="Diffraction limit (0.6λ/α)", lw=1.3, color="#555555")
    ax1.scatter([opt_uncorr.alpha_mrad, opt_corr.alpha_mrad], [opt_uncorr.d_probe_nm, opt_corr.d_probe_nm], color=["#d62728", "#1f77b4"], zorder=5)
    ax1.set_xlabel("Convergence Semi-Angle α (mrad)")
    ax1.set_ylabel("Probe Diameter d_p (nm)")
    ax1.set_title("(a) 200 kV STEM Probe Formation [Eqs. (1)–(2)]")
    ax1.grid(True, which="both", alpha=0.25)
    ax1.legend(loc="upper left")

    ax2.plot(t_grid, r_cu["d_eff_eds_nm"], label="Cu EDS (d_eff = √(d_p² + b90²))", lw=2.2, color="#d62728")
    ax2.plot(t_grid, r_si["d_eff_eds_nm"], label="Si EDS (d_eff = √(d_p² + b90²))", lw=2.2, color="#ff7f0e")
    ax2.plot(t_grid, r_si["d_eff_eels_nm"], "--", label="Si EELS (Si L2,3 99 eV)", lw=2, color="#2ca02c")
    ax2.plot(t_grid, r_cu["d_eff_eels_nm"], ":", label="Cu EELS (Cu L2,3 931 eV)", lw=2, color="#1f77b4")
    ax2.set_xlabel("Specimen Thickness t (nm)")
    ax2.set_ylabel("Effective Spatial Resolution d_eff (nm)")
    ax2.set_title("(b) EDS Beam Broadening vs. EELS Delocalization [Eqs. (3)–(4)]")
    ax2.grid(True, alpha=0.25)
    ax2.legend(loc="upper left")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig1_probe_and_resolution.png", bbox_inches="tight")
    plt.close(fig)


def make_fig2() -> None:
    tau_grid = np.logspace(-1, 3, 120)
    si = MATERIAL_PRESETS["Silicon (Si)"]
    sto = MATERIAL_PRESETS["Strontium Titanate (SrTiO3)"]
    cu = MATERIAL_PRESETS["Copper (Cu)"]

    lim_si = sweep_eds_detection_limits(tau_grid, 100.0, 4.0 / 100.0, si.zeta_factor_kg_m2, si.density_g_cm3, 30.0, 0.78, si.mass_abs_coeff_cm2_g)
    lim_cu = sweep_eds_detection_limits(tau_grid, 100.0, 4.0 / 100.0, cu.zeta_factor_kg_m2, cu.density_g_cm3, 80.0, 6.20, cu.mass_abs_coeff_cm2_g)

    t_grid = np.linspace(1.0, 200.0, 120)
    abs_si = [absorption_path_factor(si.mass_abs_coeff_cm2_g, si.density_g_cm3, float(t), 20.0) for t in t_grid]
    abs_sto = [absorption_path_factor(sto.mass_abs_coeff_cm2_g, sto.density_g_cm3, float(t), 20.0) for t in t_grid]
    abs_cu = [absorption_path_factor(cu.mass_abs_coeff_cm2_g, cu.density_g_cm3, float(t), 20.0) for t in t_grid]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
    ax1.loglog(tau_grid, lim_si["mmf_wt_percent"], label="30 nm Si (ζ = 500 kg/m²)", lw=2.2, color="#1f77b4")
    ax1.loglog(tau_grid, lim_cu["mmf_wt_percent"], label="80 nm Cu (ζ = 480 kg/m²)", lw=2.2, color="#2ca02c")
    ax1.set_xlabel("Total Acquisition Time τ_total (s) at I_beam = 100 pA")
    ax1.set_ylabel("Minimum Mass Fraction MMF (wt%, SNR = 3)")
    ax1.set_title("(a) Counting-Statistics Detection Limit Scaling [Eqs. (6), (9)]")
    ax1.grid(True, which="both", alpha=0.25)
    ax1.legend()

    ax2.plot(t_grid, abs_cu, label="Cu Kα (μ/ρ = 52 cm²/g)", lw=2, color="#2ca02c")
    ax2.plot(t_grid, abs_si, label="Si Kα (μ/ρ = 350 cm²/g)", lw=2, color="#1f77b4")
    ax2.plot(t_grid, abs_sto, label="SrTiO3 soft X-ray (μ/ρ = 2800 cm²/g)", lw=2, color="#d62728")
    ax2.axhline(0.90, ls="--", color="gray", lw=1.2, label="90% thin-film threshold")
    ax2.set_xlabel("Specimen Thickness t (nm)")
    ax2.set_ylabel("X-Ray Transmission Factor A_abs")
    ax2.set_ylim(0.0, 1.05)
    ax2.set_title("(b) Thin-Film Breakdown via Self-Absorption (θ_TO = 20°)")
    ax2.grid(True, alpha=0.25)
    ax2.legend()

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig2_detection_limits.png", bbox_inches="tight")
    plt.close(fig)


def make_fig3() -> None:
    cu = MATERIAL_PRESETS["Copper (Cu)"]
    opt = optimize_convergence_angle(200.0, 0.005, 1.2, 0.7, 0.05)
    res = effective_spatial_resolution(opt.d_probe_nm, cu.z_eff, cu.a_eff_g_mol, cu.density_g_cm3, 80.0, 200.0, cu.edge_energy_ev)
    sim = simulate_interface_maps(res.d_eff_eds_nm, res.d_eff_eels_nm, fov_nm=20.0, eds_peak_counts=35.0, eels_peak_counts=250.0)

    eds_norm = (sim["eds_noisy_2d"] - 3.0) / 35.0
    eels_norm = (sim["eels_noisy_2d"] - 20.0) / 250.0

    fig = plt.figure(figsize=(11.2, 6.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 0.95], hspace=0.35, wspace=0.25)
    extent = [sim["coords_nm"][0], sim["coords_nm"][-1], sim["coords_nm"][0], sim["coords_nm"][-1]]

    ax1 = fig.add_subplot(gs[0, 0])
    ax1.imshow(sim["truth_2d"], extent=extent, origin="lower", vmin=0, vmax=1.2, cmap="viridis")
    ax1.set_title("Ground Truth Core–Shell")
    ax1.set_xlabel("x (nm)")
    ax1.set_ylabel("y (nm)")

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.imshow(eds_norm, extent=extent, origin="lower", vmin=0, vmax=1.2, cmap="viridis")
    ax2.set_title(f"Simulated EDS (d_eff = {res.d_eff_eds_nm:.2f} nm)")
    ax2.set_xlabel("x (nm)")

    ax3 = fig.add_subplot(gs[0, 2])
    im = ax3.imshow(eels_norm, extent=extent, origin="lower", vmin=0, vmax=1.2, cmap="viridis")
    ax3.set_title(f"Simulated EELS (d_eff = {res.d_eff_eels_nm:.2f} nm)")
    ax3.set_xlabel("x (nm)")
    fig.colorbar(im, ax=ax3, fraction=0.046, pad=0.04, label="Norm. Comp.")

    ax_prof = fig.add_subplot(gs[1, :])
    ax_prof.plot(sim["coords_nm"], sim["truth_profile"], "k-", lw=2.2, label="Ground Truth")
    ax_prof.plot(sim["coords_nm"], sim["eds_profile"], "-", color="#d62728", lw=1.6, label=f"EDS Line Scan (d_eff = {res.d_eff_eds_nm:.2f} nm)")
    ax_prof.plot(sim["coords_nm"], sim["eels_profile"], "-", color="#2ca02c", lw=1.8, label=f"EELS Line Scan (d_eff = {res.d_eff_eels_nm:.2f} nm)")
    ax_prof.set_xlabel("Position x (nm)")
    ax_prof.set_ylabel("Normalized Composition")
    ax_prof.set_title("Center Line-Scan Composition Profile (80 nm Cu Foil at 200 keV)")
    ax_prof.grid(True, alpha=0.25)
    ax_prof.legend()

    fig.savefig(OUT_DIR / "fig3_simulated_maps.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    print("Generated figures in:", OUT_DIR)
