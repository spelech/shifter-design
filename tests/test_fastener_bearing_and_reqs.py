"""Zero-overlap vendor STEP checks, ANSI L2 / locknut engagement depth, and REQ-* traceability tests.

Per-feature cylindrical bores, bolt bearing shoulders, hex-key driver sweeps, captive nut cavities,
and 3D insertion paths are now auto-discovered dynamically in `tests/test_dynamic_cad_guardrails.py`.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

bd = pytest.importorskip("build123d")

from cad.b123d import params as P  # noqa: E402
from cad.b123d.part_base_modular import (  # noqa: E402
    build_base_core_center,
    build_base_electronics,
)
from cad.b123d.part_knobs import build_knob, build_knob_24mm_arcade  # noqa: E402
from cad.b123d.part_lever import build_lever_core  # noqa: E402
from cad.b123d.vendor import vendor_couplings, vendor_detent_washers, vendor_pico, vendor_stick  # noqa: E402
from cad.b123d.vendor_aux import vendor_stop_bolts, vendor_yoke_bolts  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_zero_brep_overlap_on_pico_and_detent_washers() -> None:
    """REQ-DET-01 & REQ-ELEC-01: Zero B-Rep interference against genuine Pico-R3 and #10 Grade-8 washers."""
    bcc = build_base_core_center()
    inter_w = bcc & vendor_detent_washers()
    assert inter_w.volume <= 0.001, f"base_core_center overlaps #10 washers by {inter_w.volume:.4f} mm^3"

    be = build_base_electronics()
    inter_p = be & vendor_pico()
    assert inter_p.volume <= 0.001, f"base_electronics overlaps Pico-R3 by {inter_p.volume:.4f} mm^3"


def test_base_electronics_hinge_boss_envelope_matches_front_hinge_datum() -> None:
    """REQ-ELEC-01 & REQ-CASE-01: base_electronics front hinge boss must not double-shift past HINGE_FRONT_Y + 5.5 mm."""
    be = build_base_electronics()
    bb = be.bounding_box()
    expected_max_y = P.HINGE_FRONT_Y + 5.50
    assert bb.max.Y <= expected_max_y + 0.05, (
        f"base_electronics max Y = {bb.max.Y:.2f} mm exceeds front hinge knuckle datum "
        f"HINGE_FRONT_Y + 5.50 = {expected_max_y:.2f} mm (double-shifted boss?)"
    )


def test_all_bolts_and_npt_pipe_achieve_full_locknut_engagement_and_tip_relief() -> None:
    """Every SAE bolt and the 4830K138 1/4 NPT pipe must span 100% of its locknut with >=0.25 mm axial plastic relief."""
    stop_shapes = list(vendor_stop_bolts().children)
    for i in (0, 3):  # rear & front triplets: (nut, shank, head)
        nut_bb = stop_shapes[i].bounding_box()
        shank_bb = stop_shapes[i + 1].bounding_box()
        assert shank_bb.min.Z <= nut_bb.min.Z - 0.30, (
            f"Hard-stop bolt tip Z={shank_bb.min.Z:.2f} fails to clear locknut nylon collar bottom Z={nut_bb.min.Z:.2f}"
        )
        assert shank_bb.max.Z >= nut_bb.max.Z, "Hard-stop bolt shank does not span top of locknut"

    yoke_shapes = list(vendor_yoke_bolts().children)
    for i in (0, 3):  # rear & front triplets: (shank, head, nut) — top-down M3x18 keepers at Y=±38.10 mm
        shank_bb = yoke_shapes[i].bounding_box()
        nut_bb = yoke_shapes[i + 2].bounding_box()
        assert shank_bb.min.Z <= nut_bb.min.Z - 5.0 and shank_bb.max.Z >= nut_bb.max.Z, (
            f"Spine M3 keeper Z=[{shank_bb.min.Z:.2f},{shank_bb.max.Z:.2f}] fails to span nut Z=[{nut_bb.min.Z:.2f},{nut_bb.max.Z:.2f}]"
        )
        assert 48.80 <= shank_bb.min.Z <= 50.00, (
            f"Spine M3 keeper tip Z={shank_bb.min.Z:.2f} must engage 47065T259 (>=3.2 mm) while clearing Z=48.40 springs"
        )

    # 4830K138 1/4" NPT pipe: ANSI L2 (~10.2 mm) engagement through BOTH 50785K142 locknuts + axial plastic tip relief
    pipe = vendor_stick()
    pipe_bb = pipe.bounding_box()
    bot_nut_bb, top_nut_bb = [c.bounding_box() for c in vendor_couplings().children]
    assert bot_nut_bb.max.Z - pipe_bb.min.Z >= 10.0, "Lower NPT pipe engagement < 10.0 mm ANSI L2 depth"
    assert pipe_bb.max.Z - top_nut_bb.min.Z >= 10.0, "Upper NPT pipe engagement < 10.0 mm ANSI L2 depth"
    assert pipe_bb.min.Z <= bot_nut_bb.min.Z and pipe_bb.max.Z >= top_nut_bb.max.Z + 0.50

    # Axial over-travel probe: advancing pipe 0.25 mm further into lever_core or either knob must NOT hit plastic
    lc = build_lever_core()
    assert (lc & pipe.moved(bd.Pos(0, 0, -0.25))).volume < 0.05, "4830K138 pipe bottom-outs on lever_core plastic!"
    for kname, ksolid in (("knob", build_knob()), ("knob_24mm_arcade", build_knob_24mm_arcade())):
        k_asm = ksolid.moved(bd.Pos(0, 0, P.KNOB_Z0))
        assert (k_asm & pipe.moved(bd.Pos(0, 0, 0.25))).volume < 0.05, f"4830K138 pipe bottom-outs on {kname} plastic!"


def test_requirements_traceability_matrix_is_complete() -> None:
    """Every REQ-* entry in REQUIREMENTS.md must point to existing cad/b123d/ files and test files."""
    req_path = REPO_ROOT / "REQUIREMENTS.md"
    assert req_path.exists(), "Missing REQUIREMENTS.md"
    text = req_path.read_text(encoding="utf-8")
    req_ids = re.findall(r"`(REQ-[A-Z]+-\d{2})`", text)
    assert len(req_ids) >= 10, f"Expected >= 10 REQ-* rows, found {len(req_ids)}"
    for rel in re.findall(r"`((?:cad|tests)/[A-Za-z0-9_./-]+\.py)`", text):
        assert (REPO_ROOT / rel).exists(), f"REQUIREMENTS.md references missing file: {rel}"


def test_exported_stls_match_live_brep_and_switch_ports_have_full_qd_sleeves() -> None:
    """Gate 6: Forbid stale `--only` STL caches and require every switch TerminalPort to carry an insulated QD solid."""
    import numpy as np
    import trimesh
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape

    from cad.b123d.electrical import TERMINAL_PORTS
    from cad.b123d.manifest import PART_TARGETS
    from cad.b123d.registry import build_named_shape
    from cad.b123d.vendor import vendor_switches

    stl_dir, ots_dir = REPO_ROOT / "cad" / "stl", REPO_ROOT / "cad" / "ots_stl"
    stale: list[str] = []
    for spec in PART_TARGETS:
        stl_p = (stl_dir if spec.is_printed else ots_dir) / f"{spec.name}.stl"
        assert stl_p.exists(), f"Missing exported target STL: {stl_p}"
        tm = trimesh.load(stl_p, force="mesh")
        bb = build_named_shape(spec.name).bounding_box()
        brep_min = np.array([bb.min.X, bb.min.Y, bb.min.Z])
        brep_max = np.array([bb.max.X, bb.max.Y, bb.max.Z])
        err = float(max(np.max(np.abs(tm.bounds[0] - brep_min)), np.max(np.abs(tm.bounds[1] - brep_max))))
        if err > 0.15:
            stale.append(f"{stl_p.name}: STL bbox drifts {err:.2f} mm from live B-Rep (stale --only cache!)")
    assert not stale, "Stale exported STLs out of sync with live B-Rep:\n  " + "\n  ".join(stale)

    qd_solids = [s for s in vendor_switches().solids() if 80.0 <= s.volume <= 1800.0]
    assert len(qd_solids) >= 4, f"Expected >= 4 full-envelope QD connectors (2x flag + 2x straight), found {len(qd_solids)}"
    for port in TERMINAL_PORTS.values():
        if port.host_part != "switches":
            continue
        vtx = bd.Vertex(*port.xyz)
        min_d = min(float(BRepExtrema_DistShapeShape(vtx.wrapped, qd.wrapped).Value()) for qd in qd_solids)
        assert min_d <= 2.50, f"Switch port {port.port_id!r} at {port.xyz} lacks a mated QD connector solid (d={min_d:.2f} mm)"
