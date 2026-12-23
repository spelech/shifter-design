"""Anti-Test-Theatre verification of the 3D HEX8 FEA solver and shifter structural studies."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from cad.fea_solver import build_voxel_mesh, solve_hex8_fea

REPO_ROOT = Path(__file__).resolve().parent.parent
FEA_DIR = REPO_ROOT / "cad" / "fea"


def test_hex8_solver_matches_cantilever_beam_theory() -> None:
    """Verify HEX8 solver against Euler-Bernoulli cantilever tip deflection (PL^3 / 3EI)."""
    spacing = (2.0, 2.0, 2.0)
    mask = np.ones((20, 4, 4), dtype=bool)  # L = 40 mm, b = 8 mm, h = 8 mm
    coords, elems, centers = build_voxel_mesh(mask, (0.0, 0.0, 0.0), spacing)

    fixed_nodes = np.nonzero(coords[:, 0] <= 1e-6)[0]
    fixed_dofs = np.concatenate([3 * fixed_nodes, 3 * fixed_nodes + 1, 3 * fixed_nodes + 2])
    tip_nodes = np.nonzero(coords[:, 0] >= 40.0 - 1e-6)[0]

    P = 100.0  # N downward (-Z)
    E = 69000.0
    force = np.zeros(3 * len(coords))
    force[3 * tip_nodes + 2] = -P / len(tip_nodes)

    res = solve_hex8_fea(coords, elems, centers, spacing, E, 0.30, fixed_dofs, force)
    assert res.rel_residual < 1e-5

    inertia = 8.0 * (8.0 ** 3) / 12.0
    eb_tip = (P * (40.0 ** 3)) / (3.0 * E * inertia)
    mean_tip = abs(float(res.disp[tip_nodes, 2].mean()))
    # 3D Timoshenko + HEX8 shear locking stays within 15% of pure Euler-Bernoulli
    assert 0.85 * eb_tip <= mean_tip <= 1.15 * eb_tip


def test_shifter_fea_results_json_and_heatmaps_present() -> None:
    """Confirm all 4 FEA heatmap renders exist and solved safety factors meet design margins."""
    results_path = FEA_DIR / "fea_results.json"
    assert results_path.exists()
    data = json.loads(results_path.read_text(encoding="utf-8"))

    assert data["side_plate_50lbf_slam"]["safety_factor"] >= 15.0
    assert data["side_plate_torsion_naked"]["safety_factor"] >= 10.0
    # Honest base_core pocket bracing (Z <= 31.8 mm) cuts yaw deflection >= 2x (respects 0.30 mm air gap to case_front!)
    assert data["side_plate_torsion_braced"]["max_disp_mm"] < data["side_plate_torsion_naked"]["max_disp_mm"] * 0.50
    assert data["rocker_spine_15lbf"]["safety_factor"] >= 2.0
    assert data["lever_core_15lbf"]["safety_factor"] >= 4.0
    assert data["base_core_50lbf_slam"]["safety_factor"] >= 8.0  # combined 50 lbf slam + 1,500 N front M8 well preload
    assert data["detent_insert_50lbf"]["safety_factor"] >= 12.0
    assert data["case_clamshell_torsion"]["safety_factor"] >= 15.0

    for name in (
        "fea_01_side_plate_slam.png",
        "fea_02_side_plate_torsion.png",
        "fea_03_rocker_spine_stop.png",
        "fea_04_lever_core_collar.png",
        "fea_06_detent_insert_snap.png",
        "fea_07_case_clamshell_torsion.png",
        "fea_08_base_core_slam.png",
    ):
        p = FEA_DIR / name
        assert p.exists() and p.stat().st_size > 15_000, f"Missing or tiny FEA render: {p}"
