"""Unit and physical-limit tests for STEM-AnalytiX."""

from __future__ import annotations

import math
import unittest

from stem_analytix.constants import electron_wavelength_nm, relativistic_factor_fr
from stem_analytix.eds import (
    absorption_path_factor,
    analyze_eds,
    cliff_lorimer_binary,
    eds_snr,
    min_detectable_signal_snr3,
)
from stem_analytix.eels import (
    analyze_eels,
    eels_areal_density_atoms_nm2,
    log_ratio_thickness_nm,
    malis_inelastic_mfp_nm,
    synthetic_eels_thickness_recovery,
)
from stem_analytix.probe import optimize_convergence_angle, probe_components
from stem_analytix.resolution import (
    beam_broadening_b90_nm,
    eels_delocalization_d50_nm,
    effective_spatial_resolution,
)
from stem_analytix.simulation import simulate_interface_maps
from stem_analytix.validation import run_validation_suite


class TestPhysicsEngine(unittest.TestCase):
    def test_relativistic_wavelength_200kv(self) -> None:
        lam_pm = electron_wavelength_nm(200.0) * 1e3
        self.assertAlmostEqual(lam_pm, 2.5079, places=3)
        lam_80_pm = electron_wavelength_nm(80.0) * 1e3
        self.assertAlmostEqual(lam_80_pm, 4.1757, places=3)

    def test_probe_diffraction_limit(self) -> None:
        alpha = 25.0
        comp = probe_components(alpha, 200.0, cs_mm=0.0, cc_mm=0.0, delta_e_ev=0.0, d_src_nm=0.0)
        expected = 0.6 * electron_wavelength_nm(200.0) / (alpha * 1e-3)
        self.assertAlmostEqual(comp.d_probe_nm, expected, places=9)

    def test_probe_optimization_finds_minimum(self) -> None:
        opt = optimize_convergence_angle(200.0, cs_mm=1.2, cc_mm=1.5, delta_e_ev=0.8, d_src_nm=0.1)
        left = probe_components(opt.alpha_mrad - 1.0, 200.0, 1.2, 1.5, 0.8, 0.1)
        right = probe_components(opt.alpha_mrad + 1.0, 200.0, 1.2, 1.5, 0.8, 0.1)
        self.assertLessEqual(opt.d_probe_nm, left.d_probe_nm)
        self.assertLessEqual(opt.d_probe_nm, right.d_probe_nm)

    def test_beam_broadening_scaling(self) -> None:
        b10 = beam_broadening_b90_nm(14.0, 28.085, 2.33, 10.0, 200.0)
        b40 = beam_broadening_b90_nm(14.0, 28.085, 2.33, 40.0, 200.0)
        self.assertAlmostEqual(b40 / b10, 8.0, places=9)
        self.assertGreater(relativistic_factor_fr(200.0), 1.0)

    def test_eels_delocalization_scaling(self) -> None:
        d_low, c200 = eels_delocalization_d50_nm(16.0, 200.0)
        d_high, _ = eels_delocalization_d50_nm(256.0, 200.0)
        self.assertAlmostEqual(c200, 17.0, places=9)
        # (256/16)^(3/4) = 16^(3/4) = 8
        self.assertAlmostEqual(d_low / d_high, 8.0, places=9)

    def test_eds_cliff_lorimer_and_snr3(self) -> None:
        ca, cb = cliff_lorimer_binary(1000.0, 3000.0, k_ab=3.0)
        self.assertAlmostEqual(ca, 0.5, places=9)
        self.assertAlmostEqual(cb, 0.5, places=9)

        s_min = min_detectable_signal_snr3(background_counts=100.0, h_bg=1.0, target_snr=3.0)
        self.assertAlmostEqual(eds_snr(s_min, 100.0, h_bg=1.0), 3.0, places=9)

    def test_absorption_factor_thin_limit(self) -> None:
        a_thin = absorption_path_factor(mu_over_rho_cm2_g=300.0, density_g_cm3=2.33, thickness_nm=0.01)
        self.assertGreater(a_thin, 0.999)
        a_thick = absorption_path_factor(mu_over_rho_cm2_g=300.0, density_g_cm3=2.33, thickness_nm=200.0)
        self.assertLess(a_thick, a_thin)

    def test_eels_log_ratio_and_synthetic_recovery(self) -> None:
        lam = malis_inelastic_mfp_nm(200.0, 14.0, 20.0)
        self.assertGreater(lam, 90.0)
        self.assertLess(lam, 150.0)
        rec = synthetic_eels_thickness_recovery(60.0, lam)
        self.assertAlmostEqual(rec["recovered_thickness_nm"], 60.0, places=6)

        t_over_l, t_nm = log_ratio_thickness_nm(math.e, 1.0, 100.0)
        self.assertAlmostEqual(t_over_l, 1.0, places=9)
        self.assertAlmostEqual(t_nm, 100.0, places=9)

    def test_eels_full_analysis_and_simulation(self) -> None:
        res_eels = analyze_eels(
            i_total=1.5e6,
            i_zero_loss=1.0e6,
            ik_edge_counts=2500.0,
            il_lowloss_counts=1.1e6,
            bg_edge_counts=800.0,
            e0_kev=200.0,
            z_eff=14.0,
            a_eff_g_mol=28.085,
            density_g_cm3=2.33,
            beta_mrad=30.0,
            edge_energy_ev=99.0,
        )
        self.assertGreater(res_eels.thickness_nm, 0.0)
        self.assertGreater(res_eels.areal_density_atoms_nm2, 0.0)

        res_eds = analyze_eds(
            ia_counts=300.0,
            ib_counts=700.0,
            bg_a_counts=80.0,
            k_ab=1.2,
            zeta_a_kg_m2=500.0,
            density_g_cm3=2.33,
            thickness_nm=30.0,
            beam_current_pa=100.0,
            dwell_time_s=20.0,
            d_eff_eds_nm=1.0,
            mu_over_rho_a_cm2_g=350.0,
        )
        self.assertGreater(res_eds.mdm_grams, 0.0)
        self.assertLess(res_eds.mmf_wt_percent, 10.0)

        sim = simulate_interface_maps(d_eff_eds_nm=1.8, d_eff_eels_nm=0.25, n_pixels=40)
        self.assertEqual(sim["truth_2d"].shape, (40, 40))

    def test_validation_suite_all_pass(self) -> None:
        checks = run_validation_suite()
        self.assertGreaterEqual(len(checks), 6)
        for c in checks:
            self.assertTrue(c.passed, msg=f"Validation failed: {c.check_name} ({c.notes})")


if __name__ == "__main__":
    unittest.main()
