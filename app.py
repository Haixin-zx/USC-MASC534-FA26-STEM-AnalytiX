"""STEM-AnalytiX: Predicting Spatial Resolution and Detection Limits
for Nanoscale EDS and EELS Composition Mapping in STEM.

USC MASC 534 - Materials Characterization (Fall 2026)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from stem_analytix.constants import MATERIAL_PRESETS, MICROSCOPE_PRESETS, relativistic_factor_fr
from stem_analytix.eds import (
    absorption_path_factor,
    analyze_eds,
    sweep_eds_detection_limits,
)
from stem_analytix.eels import (
    analyze_eels,
    malis_inelastic_mfp_nm,
    synthetic_eels_thickness_recovery,
)
from stem_analytix.probe import (
    optimize_convergence_angle,
    probe_components,
    sweep_convergence_angle,
)
from stem_analytix.resolution import (
    eels_delocalization_d50_nm,
    effective_spatial_resolution,
    sweep_thickness_resolution,
)
from stem_analytix.simulation import simulate_interface_maps
from stem_analytix.validation import run_validation_suite

st.set_page_config(
    page_title="STEM-AnalytiX | USC MASC 534",
    page_icon="🔬",
    layout="wide",
)

st.html(
    """
<style>
[data-testid="stTabs"] [role="tablist"] {
    gap: 8px !important;
    background-color: #f0f2f6 !important;
    padding: 6px !important;
    border-radius: 12px !important;
    border: 1px solid #dce1e8 !important;
    flex-wrap: wrap !important;
}
[data-testid="stTabs"] [role="tablist"]::after {
    display: none !important;
}
[data-testid="stTab"] {
    height: auto !important;
    min-height: 44px !important;
    padding: 10px 18px !important;
    border-radius: 9px !important;
    background-color: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    color: #262730 !important;
    transition: all 0.15s ease-in-out !important;
}
[data-testid="stTab"] p {
    font-size: 15.5px !important;
    font-weight: 600 !important;
    margin: 0 !important;
}
[data-testid="stTab"]:hover {
    background-color: #fff5f5 !important;
    border-color: #ffb3b3 !important;
    color: #d9383a !important;
}
[data-testid="stTab"][aria-selected="true"],
[data-testid="stTab"][data-selected="true"] {
    background-color: #ff4b4b !important;
    border-color: #ff4b4b !important;
    color: #ffffff !important;
    box-shadow: 0 3px 10px rgba(255, 75, 75, 0.28) !important;
}
[data-testid="stTab"][aria-selected="true"] p,
[data-testid="stTab"][data-selected="true"] p {
    color: #ffffff !important;
    font-weight: 700 !important;
}
[data-testid="stTab"] .react-aria-SelectionIndicator {
    display: none !important;
}
</style>
"""
)

st.title("STEM-AnalytiX: Nanoscale EDS & EELS Resolution and Detection-Limit Predictor")
st.caption(
    "USC MASC 534 (Fall 2026) | Interactive Physics Engine for Probe Formation, "
    "Beam Broadening, Inelastic Delocalization, and Counting-Statistics Limits"
)

# ---------------------------------------------------------------------------
# Sidebar: Microscope & Specimen Controls (with reliable preset sync)
# ---------------------------------------------------------------------------
def _apply_scope_preset() -> None:
    s = MICROSCOPE_PRESETS[st.session_state["scope_key"]]
    st.session_state["e0_kev"] = float(s.e0_kev)
    st.session_state["cs_mm"] = float(s.cs_mm)
    st.session_state["cc_mm"] = float(s.cc_mm)
    st.session_state["delta_e_ev"] = float(s.delta_e_ev)
    st.session_state["d_src_nm"] = float(s.d_src_nm)
    st.session_state["beta_mrad"] = float(s.beta_mrad)
    st.session_state["beam_current_pa"] = float(s.beam_current_pa)


def _apply_mat_preset() -> None:
    m = MATERIAL_PRESETS[st.session_state["mat_key"]]
    st.session_state["z_eff"] = float(m.z_eff)
    st.session_state["a_eff"] = float(m.a_eff_g_mol)
    st.session_state["density"] = float(m.density_g_cm3)
    st.session_state["eels_edge_ev"] = float(m.edge_energy_ev)
    st.session_state["k_ab"] = float(m.k_factor_si)
    st.session_state["zeta_a"] = float(m.zeta_factor_kg_m2)
    st.session_state["mu_rho"] = float(m.mass_abs_coeff_cm2_g)


SAMPLE_CONFIGS_PATH = Path(__file__).parent / "examples" / "sample_configs.json"
if SAMPLE_CONFIGS_PATH.exists():
    SAMPLE_EXAMPLES = {
        item["name"]: item for item in json.loads(SAMPLE_CONFIGS_PATH.read_text(encoding="utf-8")).get("examples", [])
    }
else:
    SAMPLE_EXAMPLES = {}


def _apply_case_study() -> None:
    name = st.session_state.get("case_study_key", "Custom / Manual")
    if name not in SAMPLE_EXAMPLES:
        return
    ex = SAMPLE_EXAMPLES[name]
    mic = ex["microscope"]
    spec = ex["specimen"]
    if spec["material"] in MATERIAL_PRESETS:
        st.session_state["mat_key"] = spec["material"]
        _apply_mat_preset()
    st.session_state["e0_kev"] = float(mic["e0_kev"])
    st.session_state["cs_mm"] = float(mic["cs_mm"])
    st.session_state["cc_mm"] = float(mic["cc_mm"])
    st.session_state["delta_e_ev"] = float(mic["delta_e_ev"])
    st.session_state["d_src_nm"] = float(mic["d_src_nm"])
    st.session_state["alpha_mrad"] = float(mic["alpha_mrad"])
    st.session_state["beta_mrad"] = float(mic["beta_mrad"])
    st.session_state["beam_current_pa"] = float(mic["beam_current_pa"])
    st.session_state["dwell_time_ms"] = float(mic["dwell_time_s"]) * 1e3
    st.session_state["thickness_nm"] = float(spec["thickness_nm"])
    st.session_state["eels_edge_ev"] = float(spec["eels_edge_ev"])


if "scope_key" not in st.session_state:
    st.session_state["scope_key"] = list(MICROSCOPE_PRESETS.keys())[0]
    _apply_scope_preset()
    st.session_state["alpha_mrad"] = 22.0
    st.session_state["dwell_time_ms"] = 50.0

if "mat_key" not in st.session_state:
    st.session_state["mat_key"] = list(MATERIAL_PRESETS.keys())[0]
    _apply_mat_preset()
    st.session_state["thickness_nm"] = 30.0

with st.sidebar:
    if SAMPLE_EXAMPLES:
        st.header("0. Sample Case Studies")
        st.selectbox(
            "Load Reproducible Example",
            ["Custom / Manual", *SAMPLE_EXAMPLES.keys()],
            key="case_study_key",
            on_change=_apply_case_study,
        )
        st.divider()

    st.header("1. Microscope Preset")
    scope_key = st.selectbox(
        "Instrument Configuration",
        list(MICROSCOPE_PRESETS.keys()),
        key="scope_key",
        on_change=_apply_scope_preset,
    )
    scope = MICROSCOPE_PRESETS[scope_key]
    st.caption(scope.description)

    e0_kev = st.slider("Accelerating Voltage E₀ (keV)", 40.0, 300.0, step=10.0, key="e0_kev")
    cs_mm = st.number_input("Spherical Aberration Cₛ (mm)", 0.0, 5.0, step=0.005, format="%.4f", key="cs_mm")
    cc_mm = st.number_input("Chromatic Aberration C_c (mm)", 0.0, 5.0, step=0.1, format="%.2f", key="cc_mm")
    delta_e_ev = st.slider("Energy Spread ΔE (eV)", 0.05, 2.5, step=0.05, key="delta_e_ev")
    d_src_nm = st.slider("Effective Source Size d_src (nm)", 0.01, 0.50, step=0.01, key="d_src_nm")
    alpha_mrad = st.slider("Probe Convergence Semi-Angle α (mrad)", 2.0, 50.0, step=0.5, key="alpha_mrad")
    beta_mrad = st.slider("EELS Collection Semi-Angle β (mrad)", 5.0, 80.0, step=1.0, key="beta_mrad")
    beam_current_pa = st.slider("Probe Current I_beam (pA)", 5.0, 500.0, step=5.0, key="beam_current_pa")
    dwell_time_ms = st.slider("Pixel Dwell Time τ (ms)", 1.0, 500.0, step=1.0, key="dwell_time_ms")
    dwell_time_s = dwell_time_ms * 1e-3

    st.divider()
    st.header("2. Specimen Preset")
    mat_key = st.selectbox(
        "Material System",
        list(MATERIAL_PRESETS.keys()),
        key="mat_key",
        on_change=_apply_mat_preset,
    )
    mat = MATERIAL_PRESETS[mat_key]
    st.caption(mat.notes)

    z_eff = st.number_input("Effective Atomic Number Z", 1.0, 92.0, step=0.5, key="z_eff")
    a_eff = st.number_input("Effective Atomic Weight A (g/mol)", 1.0, 240.0, step=0.5, key="a_eff")
    density = st.number_input("Density ρ (g/cm³)", 0.2, 23.0, step=0.05, key="density")
    thickness_nm = st.slider("Specimen Thickness t (nm)", 2.0, 200.0, step=2.0, key="thickness_nm")
    eels_edge_ev = st.number_input("EELS Edge Onset Energy E (eV)", 5.0, 3000.0, step=10.0, key="eels_edge_ev")

# Core coupled calculations shared across tabs
probe_now = probe_components(alpha_mrad, e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)
probe_opt = optimize_convergence_angle(e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)
res_now = effective_spatial_resolution(
    d_probe_nm=probe_now.d_probe_nm,
    z=z_eff,
    a_g_mol=a_eff,
    density_g_cm3=density,
    thickness_nm=thickness_nm,
    e0_kev=e0_kev,
    energy_loss_ev=eels_edge_ev,
)

has_aberration_min = not (cs_mm == 0 and (cc_mm == 0 or delta_e_ev == 0))

# Top summary KPI row
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Wavelength λ", f"{probe_now.wavelength_nm * 1e3:.3f} pm", f"E₀ = {e0_kev:.0f} keV")
k2.metric(
    "Probe Size dₚ",
    f"{probe_now.d_probe_nm:.3f} nm",
    f"Opt α = {probe_opt.alpha_mrad:.1f} mrad" if has_aberration_min else "Diffraction-only (no min)",
)
k3.metric("Beam Broadening b₉₀", f"{res_now.b90_nm:.2f} nm", f"t = {thickness_nm:.0f} nm")
k4.metric("EELS Delocalization d₅₀", f"{res_now.d50_deloc_nm:.3f} nm", f"E = {eels_edge_ev:.0f} eV")
def _fmt_res(val: float) -> str:
    return f"{val:.1f}" if val >= 10.0 else f"{val:.2f}"


k5.metric(
    "EDS / EELS Res (nm)",
    f"{_fmt_res(res_now.d_eff_eds_nm)} / {_fmt_res(res_now.d_eff_eels_nm)}",
    "EELS sharper" if res_now.d_eff_eels_nm < res_now.d_eff_eds_nm else "EDS sharper",
)

if not res_now.single_scattering_valid:
    st.warning(
        f"Thickness t = {thickness_nm:.0f} nm exceeds the thin-foil single-scattering validity limit "
        f"for Z = {z_eff:.1f} at {e0_kev:.0f} keV. Eq. (3) b₉₀ underestimates plural scattering tails."
    )

tabs = st.tabs([
    "1. Probe",
    "2. Resolution",
    "3. EDS Limits",
    "4. EELS Limits",
    "5. Map Sim",
    "6. Validation",
])

# ===========================================================================
# TAB 1: Probe Formation (Eqs. 1 & 2)
# ===========================================================================
with tabs[0]:
    st.subheader("Module 1: Relativistic Wavelength & Probe Formation — Eqs. (1)–(2)")
    st.markdown(
        "**Physical principle:** `λ = h / √(2m₀eV(1 + eV / 2m₀c²))` and "
        "`dₚ² ≈ (0.6λ / α)² + (Cₛα³)² + (C_c α ΔE / E₀)² + d_src²`. "
        "Increasing convergence angle `α` shrinks diffraction blur `(∝ α⁻¹)` at the expense of spherical `(∝ α³)` "
        "and chromatic `(∝ α)` aberrations, creating an optimal angle `α_opt`."
    )

    alphas = np.linspace(2.0, 50.0, 200)
    sweep_p = sweep_convergence_angle(alphas, e0_kev, cs_mm, cc_mm, delta_e_ev, d_src_nm)

    fig_p = go.Figure()
    fig_p.add_trace(go.Scatter(x=alphas, y=sweep_p["d_probe_nm"], name="Total Probe dₚ", line=dict(width=3, color="#1f77b4")))
    fig_p.add_trace(go.Scatter(x=alphas, y=sweep_p["d_diff_nm"], name="Diffraction (0.6λ/α)", line=dict(dash="dash")))
    fig_p.add_trace(go.Scatter(x=alphas, y=sweep_p["d_cs_nm"], name="Spherical (Cₛα³)", line=dict(dash="dot")))
    fig_p.add_trace(go.Scatter(x=alphas, y=sweep_p["d_cc_nm"], name="Chromatic (C_c α ΔE/E₀)", line=dict(dash="dashdot")))
    fig_p.add_trace(go.Scatter(x=alphas, y=sweep_p["d_src_nm"], name="Source (d_src)", line=dict(color="gray")))
    if has_aberration_min and probe_opt.alpha_mrad <= 50.0:
        fig_p.add_vline(
            x=probe_opt.alpha_mrad,
            line_dash="dash",
            line_color="green",
            annotation_text=f"α_opt = {probe_opt.alpha_mrad:.1f} mrad",
            annotation_position="top left",
        )
    fig_p.add_vline(
        x=alpha_mrad,
        line_dash="solid",
        line_color="red",
        annotation_text=f"Current α = {alpha_mrad:.1f} mrad",
        annotation_position="top right",
    )
    fig_p.update_layout(
        xaxis_title="Convergence Semi-Angle α (mrad)",
        yaxis_title="Probe Contribution (nm)",
        yaxis_type="log",
        yaxis_range=[-2.0, 1.5],
        height=440,
        template="plotly_white",
    )
    st.plotly_chart(fig_p, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Current Probe Breakdown (`α = {:.1f} mrad`)**".format(alpha_mrad))
        st.dataframe(
            pd.DataFrame({
                "Term": ["Diffraction d_diff", "Spherical d_Cs", "Chromatic d_Cc", "Source d_src", "Total Probe dₚ"],
                "Value (nm)": [
                    round(probe_now.d_diff_nm, 4),
                    round(probe_now.d_cs_nm, 4),
                    round(probe_now.d_cc_nm, 4),
                    round(probe_now.d_src_nm, 4),
                    round(probe_now.d_probe_nm, 4),
                ],
            }),
            hide_index=True,
            width="stretch",
        )
    with c2:
        st.markdown("**Optimal Operating Point**")
        if has_aberration_min:
            st.info(
                f"Minimum probe size `dₚ,min = {probe_opt.d_probe_nm:.4f} nm` occurs at "
                f"`α_opt = {probe_opt.alpha_mrad:.2f} mrad`.\n\n"
                f"Notice: for uncorrected `Cₛ = 1.2 mm`, `α_opt` drops to ~8–10 mrad (`dₚ ~ 0.25–0.35 nm`), "
                f"whereas Cs-corrected systems push `α_opt > 20 mrad` for sub-Å probes."
            )
        else:
            st.info(
                "With `Cₛ = 0` and `C_c = 0` (or `ΔE = 0`), there is no aberration penalty at high α: "
                "probe size decreases monotonically as `√((0.6λ/α)² + d_src²)` and approaches `d_src`."
            )

# ===========================================================================
# TAB 2: Spatial Resolution (Eqs. 3 & 4)
# ===========================================================================
with tabs[1]:
    st.subheader("Module 2: Beam Broadening vs Inelastic Delocalization — Eqs. (3)–(4)")
    st.markdown(
        "**Why probe size ≠ map resolution:** EDS collects X-rays throughout the broadened cone "
        "`b₉₀ = 0.20 Fᵣ (Z/E₀)(ρ/A)^(1/2) t^(3/2)`, whereas on-axis EELS rejects high-angle elastic scatter "
        "but suffers quantum-mechanical inelastic delocalization `d₅₀ ≈ C(E₀) / E^(3/4)`."
    )

    t_grid = np.linspace(2.0, 150.0, 150)
    sweep_r = sweep_thickness_resolution(t_grid, probe_now.d_probe_nm, z_eff, a_eff, density, e0_kev, eels_edge_ev)

    e_grid = np.linspace(10.0, 2000.0, 200)
    d50_vs_e = np.array([eels_delocalization_d50_nm(float(e), e0_kev)[0] for e in e_grid])

    fig_r = make_subplots(
        rows=1,
        cols=2,
        horizontal_spacing=0.12,
        subplot_titles=(
            f"Effective Resolution vs Thickness ({mat.formula}, {e0_kev:.0f} keV)",
            f"EELS Delocalization d₅₀ vs Energy Loss ({e0_kev:.0f} keV)",
        ),
    )
    fig_r.add_trace(go.Scatter(x=t_grid, y=sweep_r["d_eff_eds_nm"], name="EDS d_eff = √(dₚ² + b₉₀²)", line=dict(width=3, color="#d62728")), row=1, col=1)
    fig_r.add_trace(go.Scatter(x=t_grid, y=sweep_r["d_eff_eels_nm"], name="EELS d_eff = √(dₚ² + d₅₀²)", line=dict(width=3, color="#2ca02c")), row=1, col=1)
    fig_r.add_trace(go.Scatter(x=t_grid, y=sweep_r["b90_nm"], name="b₉₀ alone", line=dict(dash="dot", color="#ff7f0e")), row=1, col=1)
    fig_r.add_hline(y=probe_now.d_probe_nm, line_dash="dash", line_color="gray", annotation_text="Probe dₚ", row=1, col=1)

    fig_r.add_trace(go.Scatter(x=e_grid, y=d50_vs_e, name="d₅₀(E) ∝ E^(-3/4)", line=dict(width=3, color="#9467bd")), row=1, col=2)
    fig_r.add_trace(
        go.Scatter(
            x=[eels_edge_ev],
            y=[res_now.d50_deloc_nm],
            mode="markers",
            marker=dict(size=11, color="red"),
            name=f"Selected edge ({eels_edge_ev:.0f} eV)",
        ),
        row=1,
        col=2,
    )
    fig_r.update_xaxes(title_text="Thickness t (nm)", row=1, col=1)
    fig_r.update_yaxes(title_text="Spatial Resolution (nm)", row=1, col=1)
    fig_r.update_xaxes(title_text="Energy Loss E (eV)", row=1, col=2)
    fig_r.update_yaxes(title_text="Delocalization d₅₀ (nm)", type="log", row=1, col=2)
    fig_r.update_layout(height=440, template="plotly_white")
    st.plotly_chart(fig_r, width="stretch")

    st.caption(
        f"Relativistic factor at {e0_kev:.0f} keV: `Fᵣ = {relativistic_factor_fr(e0_kev):.4f}`; "
        f"delocalization prefactor `C({e0_kev:.0f} keV) = {res_now.c_deloc_nm_ev34:.2f} nm·eV^(3/4)` "
        f"(calibrated to 17.0 nm·eV^(3/4) at 200 keV)."
    )

# ===========================================================================
# TAB 3: EDS Quantification & Detection Limits (Eqs. 5, 6, 9)
# ===========================================================================
with tabs[2]:
    st.subheader("Module 3: EDS Cliff–Lorimer vs ζ-Factor & Detection Limits — Eqs. (5), (6), (9)")

    col_in, col_out = st.columns([1, 2])
    with col_in:
        n_px_int = st.slider("Integrated Pixels / Frame Sum (N_px)", 1, 2500, 400, 25)
        tau_total_s = dwell_time_s * n_px_int
        st.caption(f"Total acquisition time τ_total = {tau_total_s:.2f} s ({n_px_int} px × {dwell_time_ms:.0f} ms)")
        ia_counts = st.number_input("Net Signal I_A (counts)", 1.0, 1e6, 250.0, step=25.0)
        ib_counts = st.number_input("Net Matrix Signal I_B (counts)", 1.0, 1e6, 750.0, step=50.0)
        bg_a_counts = st.number_input("Background B_A under peak (counts)", 1.0, 1e5, 80.0, step=10.0)
        k_ab = st.number_input("Cliff–Lorimer k_AB", 0.1, 20.0, step=0.05, key="k_ab")
        zeta_a = st.number_input("ζ_A factor (kg/m²)", 10.0, 3000.0, step=20.0, key="zeta_a")
        mu_rho = st.number_input("Mass Attenuation (μ/ρ)_A (cm²/g)", 0.0, 5000.0, step=20.0, key="mu_rho")
        takeoff_deg = st.slider("Detector Take-Off Angle θ_TO (deg)", 5.0, 45.0, 20.0, 1.0)
        h_bg_eds = st.slider("Background Fitting Factor h", 1.0, 4.0, 1.0, 0.25)

    eds_res = analyze_eds(
        ia_counts=ia_counts,
        ib_counts=ib_counts,
        bg_a_counts=bg_a_counts,
        k_ab=k_ab,
        zeta_a_kg_m2=zeta_a,
        density_g_cm3=density,
        thickness_nm=thickness_nm,
        beam_current_pa=beam_current_pa,
        dwell_time_s=tau_total_s,
        d_eff_eds_nm=res_now.d_eff_eds_nm,
        mu_over_rho_a_cm2_g=mu_rho,
        takeoff_angle_deg=takeoff_deg,
        h_bg=h_bg_eds,
    )

    with col_out:
        r1c1, r1c2 = st.columns(2)
        r1c1.metric("Cliff–Lorimer C_A", f"{eds_res.c_a_cliff_lorimer * 100:.2f} wt%")
        r1c2.metric(
            "ζ-factor C_A (Abs. Corr.)",
            f"{min(eds_res.c_a_zeta_abs_corrected, 1.0) * 100:.2f} wt%",
            f"Raw: {min(eds_res.c_a_zeta_raw, 1.0) * 100:.2f} wt% | A_abs = {eds_res.absorption_factor_a:.3f}",
        )
        r2c1, r2c2 = st.columns(2)
        r2c1.metric("MMF (SNR = 3)", f"{eds_res.mmf_wt_percent:.2f} wt%", f"SNR_obs = {eds_res.snr:.1f}")
        r2c2.metric("MDM (SNR = 3)", f"{eds_res.mdm_grams:.2e} g", f"D_e = {eds_res.electron_dose_electrons:.2e} e⁻")

        if not eds_res.thin_film_assumption_valid:
            st.warning(
                f"Self-absorption factor A_abs = {eds_res.absorption_factor_a:.3f} (< 0.90). "
                "Pure Cliff–Lorimer thin-film criterion breaks down; ζ-factor absorption correction is required."
            )

        dwell_grid = np.logspace(-1, 3, 120)  # 0.1 s to 1000 s total acquisition time
        bg_rate = bg_a_counts / (beam_current_pa * tau_total_s)
        lim_sweep = sweep_eds_detection_limits(
            dwell_grid, beam_current_pa, bg_rate, zeta_a, density,
            thickness_nm, res_now.d_eff_eds_nm, mu_rho, takeoff_deg, h_bg_eds
        )

        t_abs_grid = np.linspace(1.0, 200.0, 100)
        abs_curve = [absorption_path_factor(mu_rho, density, float(t), takeoff_deg) for t in t_abs_grid]

        fig_eds = make_subplots(
            rows=1, cols=2,
            horizontal_spacing=0.14,
            subplot_titles=("MMF (wt%) vs Acquisition Time", "X-Ray Self-Absorption vs Thickness"),
        )
        fig_eds.add_trace(go.Scatter(x=dwell_grid, y=lim_sweep["mmf_wt_percent"], name="MMF (wt%)", line=dict(width=3)), row=1, col=1)
        fig_eds.add_vline(x=tau_total_s, line_dash="dash", line_color="red", row=1, col=1)
        fig_eds.add_trace(go.Scatter(x=t_abs_grid, y=abs_curve, name="A_abs = (1-e^-χρt)/χρt", line=dict(width=3, color="#ff7f0e")), row=1, col=2)
        fig_eds.add_hline(y=0.90, line_dash="dot", line_color="gray", annotation_text="90% thin-film limit", row=1, col=2)
        fig_eds.update_xaxes(title_text="Total Acquisition Time τ_total (s)", type="log", row=1, col=1)
        fig_eds.update_yaxes(title_text="MMF (wt%)", type="log", row=1, col=1)
        fig_eds.update_xaxes(title_text="Thickness t (nm)", row=1, col=2)
        fig_eds.update_yaxes(title_text="Transmission Factor A_abs", range=[0, 1.05], row=1, col=2)
        fig_eds.update_layout(height=370, template="plotly_white", legend=dict(orientation="h", y=-0.22))
        st.plotly_chart(fig_eds, width="stretch")

# ===========================================================================
# TAB 4: EELS Quantification & Detection Limits (Eqs. 7, 8, 9)
# ===========================================================================
with tabs[3]:
    st.subheader("Module 4: EELS Log-Ratio Thickness, Areal Density & MMF — Eqs. (7)–(9)")

    c_e1, c_e2 = st.columns([1, 2])
    with c_e1:
        i_total = st.number_input("Total Spectrum I_t (counts)", 1e4, 1e8, 1.45e6, step=5e4, format="%.0f")
        i_zero = st.number_input("Zero-Loss Peak I₀ (counts)", 1e3, 1e8, 1.00e6, step=5e4, format="%.0f")
        ik_edge = st.number_input("Background-Subtracted Edge I_k (counts)", 10.0, 1e7, 4500.0, step=100.0)
        il_lowloss = st.number_input("Low-Loss Window I_l(β, Δ) (counts)", 1e3, 1e8, 1.15e6, step=5e4, format="%.0f")
        bg_edge = st.number_input("Extrapolated Edge Background B_k (counts)", 1.0, 1e6, 1200.0, step=50.0)
        delta_ev = st.slider("Integration Window Δ (eV)", 10.0, 150.0, 50.0, 5.0)
        use_custom_lam = st.checkbox("Override λ_in (e.g., Iakoubovskii 2008 value)", value=False)
        lam_malis_default = malis_inelastic_mfp_nm(e0_kev, z_eff, beta_mrad)
        custom_lam = st.number_input("Custom λ_in (nm)", 10.0, 400.0, float(lam_malis_default), step=5.0) if use_custom_lam else None
        h_bg_eels = st.slider("Power-Law Background Factor h (EELS)", 1.0, 5.0, 2.5, 0.25)

    if i_total < i_zero:
        st.error("Total intensity I_t must be ≥ Zero-loss intensity I₀.")
    else:
        eels_res = analyze_eels(
            i_total=i_total,
            i_zero_loss=i_zero,
            ik_edge_counts=ik_edge,
            il_lowloss_counts=il_lowloss,
            bg_edge_counts=bg_edge,
            e0_kev=e0_kev,
            z_eff=z_eff,
            a_eff_g_mol=a_eff,
            density_g_cm3=density,
            beta_mrad=beta_mrad,
            edge_energy_ev=eels_edge_ev,
            delta_ev=delta_ev,
            custom_lambda_nm=custom_lam,
            h_bg=h_bg_eels,
        )

        with c_e2:
            er1c1, er1c2 = st.columns(2)
            er1c1.metric("Relative Thickness t/λ_in", f"{eels_res.t_over_lambda:.3f}", f"λ_in = {eels_res.lambda_in_malis_nm:.1f} nm")
            er1c2.metric("Recovered Thickness t", f"{eels_res.thickness_nm:.1f} nm")
            er2c1, er2c2 = st.columns(2)
            er2c1.metric(
                "Areal Density N_k",
                f"{eels_res.areal_density_atoms_nm2:.2f} at/nm²",
                f"Est: {eels_res.atomic_fraction_est * 100:.2f} at% | σ_k = {eels_res.sigma_k_cm2:.2e} cm²",
            )
            er2c2.metric("EELS MMF (SNR = 3)", f"{eels_res.mmf_at_percent:.3f} at%", f"SNR_obs = {eels_res.snr:.1f}")

            if eels_res.plural_scattering_warning:
                st.warning(
                    f"t / λ_in = {eels_res.t_over_lambda:.2f} > 1.0: plural inelastic scattering dominates; "
                    "Fourier-log / Fourier-ratio deconvolution is required before Eq. (8) core-loss quantification."
                )

            # Synthetic spectrum thickness recovery interactive mini-experiment
            st.markdown("#### Synthetic Plural-Scattering Spectrum Recovery Check")
            t_synth = st.slider("True Synthetic Specimen Thickness (nm)", 5.0, 180.0, 50.0, 5.0)
            rec = synthetic_eels_thickness_recovery(t_synth, eels_res.lambda_in_malis_nm)
            n_orders = np.arange(0, 6)
            p_orders = [math.exp(-rec["t_over_lambda"]) * (rec["t_over_lambda"] ** n) / math.factorial(int(n)) for n in n_orders]

            fig_eels = go.Figure(
                data=[go.Bar(x=[f"n={n} (ZLP)" if n == 0 else f"n={n} plasmon" for n in n_orders], y=p_orders, marker_color="#1f77b4")]
            )
            fig_eels.update_layout(
                title=f"Poisson Scattering Order Distribution (t/λ = {rec['t_over_lambda']:.3f} → Recovered t = {rec['recovered_thickness_nm']:.2f} nm)",
                yaxis_title="Fractional Intensity P_n",
                height=320,
                template="plotly_white",
            )
            st.plotly_chart(fig_eels, width="stretch")

# ===========================================================================
# TAB 5: Simulated Composition Map (Module 5)
# ===========================================================================
with tabs[4]:
    st.subheader("Module 5: Simulated EDS vs EELS Nanoparticle Composition Map")
    st.markdown(
        "Convolves a 2D core–shell nanoparticle ground truth with the predicted effective spatial resolutions "
        f"(`d_eff,EDS = {res_now.d_eff_eds_nm:.2f} nm` vs `d_eff,EELS = {res_now.d_eff_eels_nm:.2f} nm`) "
        "and applies Poisson counting statistics."
    )

    c_s1, c_s2, c_s3 = st.columns(3)
    fov_nm = c_s1.slider("Field of View (nm)", 8.0, 40.0, 20.0, 2.0)
    eds_peak = c_s2.slider("EDS Peak Counts / Pixel", 5.0, 200.0, 35.0, 5.0)
    eels_peak = c_s3.slider("EELS Peak Counts / Pixel", 20.0, 1000.0, 250.0, 10.0)

    sim = simulate_interface_maps(
        d_eff_eds_nm=res_now.d_eff_eds_nm,
        d_eff_eels_nm=res_now.d_eff_eels_nm,
        fov_nm=fov_nm,
        eds_peak_counts=eds_peak,
        eels_peak_counts=eels_peak,
    )

    eds_norm_2d = (sim["eds_noisy_2d"] - 3.0) / max(eds_peak, 1e-6)
    eels_norm_2d = (sim["eels_noisy_2d"] - 20.0) / max(eels_peak, 1e-6)

    fig_sim = make_subplots(
        rows=1, cols=3,
        horizontal_spacing=0.06,
        subplot_titles=(
            "Ground Truth Core–Shell",
            f"Simulated EDS Map (d_eff = {res_now.d_eff_eds_nm:.2f} nm)",
            f"Simulated EELS Map (d_eff = {res_now.d_eff_eels_nm:.2f} nm)",
        ),
    )
    fig_sim.add_trace(go.Heatmap(z=sim["truth_2d"], x=sim["coords_nm"], y=sim["coords_nm"], colorscale="Viridis", zmin=0, zmax=1.2, showscale=False), row=1, col=1)
    fig_sim.add_trace(go.Heatmap(z=eds_norm_2d, x=sim["coords_nm"], y=sim["coords_nm"], colorscale="Viridis", zmin=0, zmax=1.2, showscale=False), row=1, col=2)
    fig_sim.add_trace(go.Heatmap(z=eels_norm_2d, x=sim["coords_nm"], y=sim["coords_nm"], colorscale="Viridis", zmin=0, zmax=1.2, showscale=True, colorbar=dict(title="Comp.")), row=1, col=3)
    fig_sim.update_yaxes(scaleanchor="x", scaleratio=1, row=1, col=1)
    fig_sim.update_yaxes(scaleanchor="x2", scaleratio=1, row=1, col=2)
    fig_sim.update_yaxes(scaleanchor="x3", scaleratio=1, row=1, col=3)
    fig_sim.update_xaxes(title_text="x (nm)")
    fig_sim.update_yaxes(title_text="y (nm)", row=1, col=1)
    fig_sim.update_layout(height=360, template="plotly_white")
    st.plotly_chart(fig_sim, width="stretch")

    fig_prof = go.Figure()
    fig_prof.add_trace(go.Scatter(x=sim["coords_nm"], y=sim["truth_profile"], name="Ground Truth", line=dict(width=3, color="black")))
    fig_prof.add_trace(go.Scatter(x=sim["coords_nm"], y=sim["eds_profile"], name="EDS Line Profile", line=dict(width=2, color="#d62728")))
    fig_prof.add_trace(go.Scatter(x=sim["coords_nm"], y=sim["eels_profile"], name="EELS Line Profile", line=dict(width=2, color="#2ca02c")))
    fig_prof.update_layout(
        title="Center Line-Scan Composition Profile",
        xaxis_title="Position x (nm)",
        yaxis_title="Normalized Composition",
        height=300,
        template="plotly_white",
    )
    st.plotly_chart(fig_prof, width="stretch")

# ===========================================================================
# TAB 6: Validation, Limitations & Competing Techniques (Module 6)
# ===========================================================================
with tabs[5]:
    st.subheader("Module 6: Analytical Limits, Literature Benchmarks & Model Scope")

    checks = run_validation_suite()
    df_val = pd.DataFrame([
        {
            "Module": c.module,
            "Benchmark Check": c.check_name,
            "Reference": c.reference,
            "Expected": c.expected_value,
            "Computed": c.computed_value,
            "Err (%)": f"{c.relative_error_pct:.4f}",
            "Status": "PASS" if c.passed else "FAIL",
        }
        for c in checks
    ])
    st.dataframe(df_val, hide_index=True, width="stretch")
    with st.expander("Physical Validation Notes"):
        for c in checks:
            st.markdown(f"- **{c.check_name}:** {c.notes}")

    st.markdown("### Model Assumptions & Where Breakdown Occurs")
    st.markdown(
        "- **Probe quadrature Eq. (2):** Treats diffraction, spherical, chromatic, and source contributions as independent Gaussian widths; ignores higher-order aberrations (`C₅`, non-round astigmatism) and wave-optical probe tails.\n"
        "- **Beam broadening Eq. (3):** Single-scattering Rutherford model (`b₉₀ ∝ t^(3/2)`) assumes amorphous/kinematic scattering; breaks down in thick foils (plural scattering) and along low-index zone axes where **electron channeling** preserves sub-nm probe localization.\n"
        "- **Delocalization Eq. (4):** Median `d₅₀` summarizes long-range dipole Coulomb tails; core-loss edges (`E > 200 eV`) approach atomic resolution while low-loss plasmons (`< 50 eV`) blur over several nanometers.\n"
        "- **EDS & EELS Quantification Eqs. (5)–(9):** Cliff–Lorimer neglects X-ray absorption and fluorescence; Malis IMFP underestimates `λ_in` at large `β` compared with Iakoubovskii (2008); Eq. (9) assumes shot-noise + parametric background error `h` without accounting for specimen drift or knock-on/radiolysis damage."
    )

    st.markdown("### Competing Nanoscale Characterization Techniques")
    st.dataframe(
        pd.DataFrame({
            "Technique": ["STEM-EELS", "STEM-EDS", "Atom Probe Tomography (APT)", "XPS / AES"],
            "Typical Spatial Resolution": ["0.1 – 1 nm (core-loss)", "0.2 – 5 nm (thickness limited)", "0.2 – 0.5 nm (3D)", "10 nm – 10 µm (surface)"],
            "Elemental Sensitivity": ["Excellent for light Z (Li–O), ELNES bonding", "Broad Z coverage (B–U), heavier Z favored", "~10 ppm isotropic 3D", "~0.1 – 1 at%, chemical state"],
            "Key Trade-off": ["Thin foil (< 100 nm) required; plural scattering", "Beam broadening & soft X-ray absorption", "Destructive needle prep; field-evaporation artifacts", "Surface-only (top ~1–10 nm), no buried interfaces"],
        }),
        hide_index=True,
        width="stretch",
    )
