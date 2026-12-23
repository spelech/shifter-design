"""Anti-Test-Theatre verification of anisotropic CF-PLA Z-layer delamination and cyclic fatigue."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from cad.b123d import params as P
from cad.fea_aniso_fatigue import (
    DEFAULT_CF_PLA,
    DIE_SPRING_SPECS,
    PRINT_BUILD_NORMALS,
    audit_base_core_hex8,
    audit_detent_insert_hex8,
    audit_lever_core_hex8,
    audit_lever_core_tet4,
    build_print_frame_rotation,
    compute_principal_stresses,
    evaluate_all_return_springs,
    evaluate_orthotropic_delamination,
    evaluate_polymer_fatigue,
    evaluate_return_spring,
    rotate_voigt_stresses,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
FEA_RESULTS_PATH = REPO_ROOT / "cad" / "fea" / "fea_results.json"


def test_stress_tensor_rotation_preserves_invariants_and_maps_build_axis() -> None:
    """Stress rotation into print coordinates must be orthonormal and preserve principal/von Mises invariants."""
    sig = np.array([[12.0, -4.0, 7.5, 3.2, -1.8, 2.4]], dtype=np.float64)
    p_orig = compute_principal_stresses(sig)

    for normal in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 1.0, 1.0)):
        rot = build_print_frame_rotation(normal)
        assert np.allclose(rot @ rot.T, np.eye(3), atol=1e-12)
        assert math.isclose(float(np.linalg.det(rot)), 1.0, abs_tol=1e-12)
        sig_rot = rotate_voigt_stresses(sig, rot)
        assert np.allclose(compute_principal_stresses(sig_rot), p_orig, atol=1e-10)
        assert math.isclose(float(sig_rot[0, :3].sum()), float(sig[0, :3].sum()), abs_tol=1e-10)

    # Pure part-X tension (10 MPa): maps to pure Z-layer tension when printed on -X face (build_normal = +X)
    sig_x = np.array([[10.0, 0.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float64)
    res_flat_x = evaluate_orthotropic_delamination(
        sig_x, part_name="probe", solver="analytic", load_case="uniaxial_x",
        build_normal=(1.0, 0.0, 0.0), rel_residual=0.0,
    )
    res_upright_z = evaluate_orthotropic_delamination(
        sig_x, part_name="probe", solver="analytic", load_case="uniaxial_x",
        build_normal=(0.0, 0.0, 1.0), rel_residual=0.0,
    )
    assert math.isclose(res_flat_x.max_sigma_zz_print_mpa, 10.0, abs_tol=1e-6)
    assert math.isclose(res_flat_x.sf_z_tensile_p99, DEFAULT_CF_PLA.zt_mpa / 10.0, rel_tol=1e-3)
    assert math.isclose(res_upright_z.max_sigma_zz_print_mpa, 0.0, abs_tol=1e-6)
    assert math.isclose(res_upright_z.sf_tsai_wu_p99, DEFAULT_CF_PLA.xt_mpa / 10.0, rel_tol=1e-3)


def test_tsai_wu_and_delamination_match_exact_strength_limits() -> None:
    """Orthotropic criteria must yield SF == 1.0 exactly at each pure CF-PLA material strength limit."""
    mat = DEFAULT_CF_PLA
    cases = [
        ([0.0, 0.0, mat.zt_mpa, 0.0, 0.0, 0.0], 1.0, 1.0),     # pure Z-tension
        ([0.0, 0.0, -mat.zc_mpa, 0.0, 0.0, 0.0], math.inf, 1.0),  # pure Z-compression (no delamination peel)
        ([0.0, 0.0, 0.0, 0.0, 0.0, mat.s_ils_mpa], 1.0, 1.0),  # pure interlaminar shear XZ
        ([mat.xt_mpa, 0.0, 0.0, 0.0, 0.0, 0.0], math.inf, 1.0),  # pure in-plane tension
    ]
    for voigt, expected_delam_sf, expected_tw_sf in cases:
        res = evaluate_orthotropic_delamination(
            np.array([voigt], dtype=np.float64), part_name="unit", solver="analytic",
            load_case="limit", build_normal=(0.0, 0.0, 1.0), rel_residual=0.0, mat=mat,
        )
        if math.isinf(expected_delam_sf):
            assert math.isinf(res.sf_delam_p99)
        else:
            assert math.isclose(res.sf_delam_p99, expected_delam_sf, rel_tol=1e-3)
        assert math.isclose(res.sf_tsai_wu_p99, expected_tw_sf, rel_tol=1e-3)


def test_goodman_and_basquin_polymer_fatigue_limits() -> None:
    """Verify exact Modified Goodman SF == 1.0 & N == 10^6 at endurance limit, and mean-stress penalty."""
    mat = DEFAULT_CF_PLA
    sig = np.array([[mat.se_inplane_mpa, 0.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float64)
    aniso = evaluate_orthotropic_delamination(
        sig, part_name="coupon", solver="analytic", load_case="endurance",
        build_normal=(0.0, 0.0, 1.0), rel_residual=0.0, mat=mat,
    )
    fat_rev = evaluate_polymer_fatigue(aniso, load_description="R=-1", load_scale=1.0, stress_ratio_r=-1.0, mat=mat)
    assert math.isclose(fat_rev.sf_goodman_inplane, 1.0, rel_tol=1e-3)
    assert math.isclose(fat_rev.estimated_cycles_inplane, 1.0e6, rel_tol=1e-2)
    assert fat_rev.meets_1e6_target

    # Pulsating R=0 with same peak stress has lower alternating stress (0.5*Se) but non-zero mean stress
    fat_puls = evaluate_polymer_fatigue(aniso, load_description="R=0", load_scale=1.0, stress_ratio_r=0.0, mat=mat)
    expected_sf = 1.0 / (0.5 + (0.5 * mat.se_inplane_mpa) / mat.xt_mpa)
    assert math.isclose(fat_puls.sf_goodman_inplane, expected_sf, rel_tol=1e-3)
    # Adding positive mean stress at the same alternating stress (2x peak at R=0) must reduce SF strictly below 1.0
    fat_high_mean = evaluate_polymer_fatigue(aniso, load_description="R=0 2x", load_scale=2.0, stress_ratio_r=0.0, mat=mat)
    assert fat_high_mean.sf_goodman_inplane < fat_rev.sf_goodman_inplane


def test_return_springs_9573k32_and_9584k32_wahl_goodman_and_coil_bind() -> None:
    """Verify Wahl shear stress, Modified Goodman fatigue, and coil-bind margins across 0..±13.4° throw."""
    springs = evaluate_all_return_springs(max_throw_deg=P.MAX_THROW_DEG)
    assert set(springs.keys()) == {"9573K32", "9584K32"}

    blue, red = springs["9573K32"], springs["9584K32"]
    for sp in (blue, red):
        assert math.isclose(sp.neutral_height_mm, P.SPR_TOP0_Z - P.SPR_SEAT_Z, abs_tol=1e-3)
        assert math.isclose(sp.preload_mm, 38.10 - (P.SPR_TOP0_Z - P.SPR_SEAT_Z), abs_tol=1e-3)
        assert sp.min_deflection_mm == 0.0  # opposite spring unloads cleanly to free length
        assert sp.max_deflection_mm > 9.5
        assert sp.wahl_factor_kw > 1.35
        assert sp.tau_mean_mpa > 0.0 and sp.tau_alt_mpa > 0.0
        assert math.isclose(sp.tau_mean_mpa, sp.tau_alt_mpa, rel_tol=1e-3)
        assert sp.coil_bind_margin_mm >= 1.2  # outer-coil bind margin at 13.40° tilted spine hard stop

    # Blue 9573K32 (primary GT3 spring) stays inside catalog 37% outer-coil stroke with >=1.0 Goodman SF
    assert blue.within_catalog_stroke is True
    assert blue.coil_bind_margin_mm >= 2.8
    assert blue.sf_static_yield >= 1.45
    assert blue.sf_goodman_fatigue >= 1.00
    assert blue.estimated_cycles >= 1.0e7

    # Red 9584K32 (optional Rally spring): outer coil reaches ~32% (>30% catalog, documented in ARCHITECTURE.md), still >=1.3 mm clear of bind
    assert red.within_catalog_stroke is False
    assert red.sf_static_yield >= 1.20
    assert red.sf_goodman_fatigue >= 0.85
    assert red.tau_max_mpa > blue.tau_max_mpa
    assert blue.sf_goodman_fatigue > red.sf_goodman_fatigue
    assert blue.coil_bind_margin_mm > red.coil_bind_margin_mm

    # At normal switch-actuation throw (11.40°), Blue 9573K32 has strictly higher Goodman SF than at hard stop
    blue_spec = next(s for s in DIE_SPRING_SPECS if s.sku == "9573K32")
    blue_fire = evaluate_return_spring(blue_spec, max_throw_deg=P.SW_FIRE_DEG)
    assert blue_fire.tau_max_mpa < blue.tau_max_mpa
    assert blue_fire.sf_goodman_fatigue > blue.sf_goodman_fatigue
    assert blue_fire.sf_goodman_fatigue >= 0.95


def test_base_core_and_detent_insert_hex8_aniso_and_fatigue() -> None:
    """Real HEX8 FEA Z-layer delamination & fatigue audit on unified base_core.stl and detent_insert.stl."""
    fea_json = json.loads(FEA_RESULTS_PATH.read_text(encoding="utf-8"))

    bc = audit_base_core_hex8()
    assert bc.rel_residual < 1e-5
    assert bc.n_elements == fea_json["base_core_50lbf_slam"]["elements"]
    assert math.isclose(bc.p99_von_mises_mpa, fea_json["base_core_50lbf_slam"]["p99_vm_mpa"], abs_tol=0.05)
    assert bc.sf_z_tensile_p99 >= 12.0
    assert bc.sf_delam_p99 >= 4.5
    assert bc.sf_tsai_wu_p99 >= 4.5

    di = audit_detent_insert_hex8()
    assert di.rel_residual < 1e-5
    assert di.n_elements == fea_json["detent_insert_50lbf"]["elements"]
    assert math.isclose(di.p99_von_mises_mpa, fea_json["detent_insert_50lbf"]["p99_vm_mpa"], abs_tol=0.05)
    assert di.sf_delam_p99 >= 12.0
    assert di.sf_tsai_wu_p99 >= 12.0

    di_fat_norm = evaluate_polymer_fatigue(di, load_description="20 lbf normal (R=0)", load_scale=20.0 / 50.0, stress_ratio_r=0.0)
    di_fat_max = evaluate_polymer_fatigue(di, load_description="50 lbf max (R=0)", load_scale=1.0, stress_ratio_r=0.0)
    assert di_fat_norm.meets_1e6_target is True
    assert di_fat_max.meets_1e6_target is True
    assert di_fat_norm.sf_goodman_tsai_wu >= 15.0
    assert di_fat_max.sf_goodman_tsai_wu >= 8.0


def test_lever_core_hex8_flat_x_orientation_beats_upright_and_passes_fatigue() -> None:
    """Real HEX8 FEA proves -X flat-on-bed orientation cuts lever_core Z-delamination and passes >=10^6 fatigue."""
    fea_json = json.loads(FEA_RESULTS_PATH.read_text(encoding="utf-8"))

    lc_flat = audit_lever_core_hex8(build_normal=PRINT_BUILD_NORMALS["lever_core"])
    lc_upright = audit_lever_core_hex8(build_normal=(0.0, 0.0, 1.0))

    assert lc_flat.rel_residual < 1e-5
    assert lc_flat.n_elements == fea_json["lever_core_15lbf"]["elements"]
    assert math.isclose(lc_flat.p99_von_mises_mpa, fea_json["lever_core_15lbf"]["p99_vm_mpa"], abs_tol=0.05)

    # -X flat-on-bed orientation (--rotate-y -90) dramatically cuts Z-peel stress vs upright printing
    assert lc_flat.p99_sigma_zz_print_mpa < lc_upright.p99_sigma_zz_print_mpa / 1.6
    assert lc_flat.sf_delam_p99 >= 3.5
    assert lc_flat.sf_delam_p99 > lc_upright.sf_delam_p99 * 1.4
    assert lc_flat.sf_delam_min >= 1.0
    assert lc_flat.sf_tsai_wu_p99 >= 3.0

    # Cyclic fatigue under normal (8 lbf) and aggressive (15 lbf) fully-reversed shifts
    fat_8 = evaluate_polymer_fatigue(lc_flat, load_description="8 lbf normal (R=-1)", load_scale=8.0 / 15.0, stress_ratio_r=-1.0)
    fat_15 = evaluate_polymer_fatigue(lc_flat, load_description="15 lbf aggressive (R=-1)", load_scale=1.0, stress_ratio_r=-1.0)
    assert fat_8.meets_1e6_target is True
    assert fat_15.meets_1e6_target is True
    assert fat_8.sf_goodman_inplane >= 2.5
    assert fat_8.sf_goodman_tsai_wu >= 2.0
    assert fat_15.sf_goodman_tsai_wu >= 1.05
    assert fat_8.estimated_cycles_tsai_wu >= 1.0e6
    assert fat_15.estimated_cycles_tsai_wu >= 1.0e6


def test_lever_core_tet4_anisotropic_stress_tensor_audit() -> None:
    """Body-fitted gmsh + scikit-fem TET4 FEA stress tensor audit on native build123d lever_core STEP."""
    pytest.importorskip("gmsh")
    pytest.importorskip("skfem")
    pytest.importorskip("build123d")

    res = audit_lever_core_tet4(mesh_size_mm=3.0, load_n=66.72)
    assert res.n_elements > 5000
    assert res.rel_residual < 1e-8
    assert res.p99_von_mises_mpa > 3.0
    assert res.p99_sigma_zz_print_mpa > 0.0
    assert res.sf_delam_p99 >= 3.5
    assert res.sf_tsai_wu_p99 >= 3.0
