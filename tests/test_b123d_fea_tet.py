"""Anti-Test-Theatre verification of the gmsh + scikit-fem 3D TET4 FEA solver on build123d STEP solids."""
from __future__ import annotations

import math

import pytest

pytest.importorskip("gmsh")
pytest.importorskip("skfem")
pytest.importorskip("build123d")

from cad.b123d.fea_tet import (  # noqa: E402
    CF_PLA_YIELD_MPA,
    run_cantilever_benchmark,
    run_lever_core_study,
)


def test_tet4_cantilever_matches_euler_bernoulli_within_8pct() -> None:
    """Verify STEP -> gmsh -> scikit-fem TET4 tip deflection against PL^3 / 3EI within <= 8%."""
    res = run_cantilever_benchmark(mesh_size_mm=1.5)

    assert res.fea.n_nodes > 1000
    assert res.fea.n_elements > 5000
    assert res.fea.rel_residual < 1e-8
    assert res.fea_tip_mm > 0.0
    assert res.analytical_tip_mm > 0.0
    assert res.rel_error_pct <= 8.0, (
        f"Cantilever TET4 deflection error {res.rel_error_pct:.2f}% exceeds 8% "
        f"(FEA={res.fea_tip_mm:.5f} mm vs EB={res.analytical_tip_mm:.5f} mm)"
    )


def test_tet4_lever_core_60n_shift_slam_converges() -> None:
    """Verify body-fitted TET4 FEA on real build_lever_core() STEP under physical 15 lbf (9.8 N*m) collar couple."""
    res = run_lever_core_study(mesh_size_mm=3.0, load_n=66.72)

    assert res.n_nodes > 1000
    assert res.n_elements > 5000
    assert res.n_fixed_nodes >= 20
    assert res.n_loaded_nodes >= 20
    assert res.rel_residual < 1e-8

    assert res.max_disp_mm > 0.0
    assert math.isfinite(res.max_disp_mm)
    assert res.p99_von_mises_mpa > 3.0  # Real 9.8 N*m collar couple (never 0.37 MPa pure-shear under-prediction!)
    assert math.isfinite(res.safety_factor)
    assert res.safety_factor > 3.0
    assert math.isclose(res.safety_factor, CF_PLA_YIELD_MPA / res.p99_von_mises_mpa, rel_tol=1e-6)
