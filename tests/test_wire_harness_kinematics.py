"""Automated mechanical kinematics tests for 3D wire-harness bend radius, arc-length invariance & clearances."""
from __future__ import annotations

import math

import numpy as np
import pytest

from cad.b123d import params as P
from cad.wire_kinematics_audit import (
    DYNAMIC_BEND_FACTOR,
    FLEX_WIRE_OD_MM,
    MAX_ARC_DELTA_MM,
    MAX_AXIAL_STRAIN_PCT,
    MIN_SLACK_MM,
    MIN_SLACK_RATIO,
    STATIC_BEND_FACTOR,
    audit_bend_radii,
    audit_dynamic_clearances,
    audit_flex_arc_length,
    discrete_min_bend_radius,
    evaluate_bend_radius,
    format_audit_summary,
    run_wire_kinematics_audit,
)


def test_discrete_menger_curvature_is_exact_on_3d_circular_arc() -> None:
    """3-point Menger curvature must recover the exact radius of a known 3D circular arc."""
    radius_mm = 10.0
    theta = np.linspace(0.0, math.pi / 2.0, 41)
    # Tilted 3D circular arc of radius 10.0 mm
    pts = np.column_stack([
        radius_mm * np.cos(theta),
        radius_mm * np.sin(theta) * math.cos(math.radians(30.0)),
        radius_mm * np.sin(theta) * math.sin(math.radians(30.0)),
    ])
    measured = discrete_min_bend_radius(pts)
    assert measured == pytest.approx(radius_mm, rel=1e-4)


def test_static_and_dynamic_wire_bend_radii_meet_22awg_guidelines() -> None:
    """All real 3D wire harnesses must satisfy >= 5x OD (static) and >= 8x OD (dynamic flex)."""
    results = audit_bend_radii(P.SWEEP_ANGLES_DEG)
    harnesses = {r.harness for r in results}
    assert harnesses == {
        "ots_wire_harness",
        "ots_sloop_wires",
        "ots_base_wires",
        "ots_pico_pigtails",
        "dynamic_flex_loop",
    }
    for r in results:
        expected_factor = STATIC_BEND_FACTOR if r.mode == "static" else DYNAMIC_BEND_FACTOR
        assert r.limit_factor == expected_factor
        assert r.min_bend_radius_mm >= expected_factor * r.od_mm, (
            f"{r.harness}/{r.wire_id} violated {expected_factor:.0f}x OD bend limit: "
            f"R_min={r.min_bend_radius_mm:.2f} mm < {r.min_allowed_mm:.2f} mm (OD={r.od_mm:.2f} mm)"
        )
        assert r.passed


def test_dynamic_flex_loop_arc_length_invariance_and_no_taut_pull() -> None:
    """Dynamic flex loop must preserve arc length across -13.4..+13.4 deg without taut pull or kinking."""
    results = audit_flex_arc_length(P.SWEEP_ANGLES_DEG)
    assert len(results) == 4
    for r in results:
        assert tuple(r.lengths_by_angle_mm.keys()) == P.SWEEP_ANGLES_DEG
        assert r.delta_length_mm <= MAX_ARC_DELTA_MM, (
            f"{r.wire_id} arc-length delta {r.delta_length_mm:.4f} mm exceeds {MAX_ARC_DELTA_MM:.2f} mm"
        )
        assert r.axial_strain_pct <= MAX_AXIAL_STRAIN_PCT, (
            f"{r.wire_id} axial strain {r.axial_strain_pct:.3f}% exceeds {MAX_AXIAL_STRAIN_PCT:.2f}%"
        )
        assert r.min_slack_mm >= MIN_SLACK_MM, (
            f"{r.wire_id} slack {r.min_slack_mm:.2f} mm < {MIN_SLACK_MM:.2f} mm (taut-pull risk!)"
        )
        assert r.min_slack_ratio >= MIN_SLACK_RATIO
        assert r.min_bend_radius_mm >= DYNAMIC_BEND_FACTOR * r.od_mm
        assert r.passed


def test_dynamic_flex_loop_flags_and_usb_entry_clearances() -> None:
    """Swept flex bundle, 7820K11 flags, and Micro-USB entry must maintain positive 3D clearance."""
    clearances, usb_entry = audit_dynamic_clearances(P.SWEEP_ANGLES_DEG)
    base_obstacles = {"case_rear", "case_front", "lever_core", "ots_pillars", "ots_return_springs"}
    expected_by_subject = {
        "dynamic_flex_loop": base_obstacles | {"ots_wagos", "ots_base_wires"},
        "flag_7820K11_4x": base_obstacles,
        "ots_usb_cable": base_obstacles,
    }
    for subject, expected_obstacles in expected_by_subject.items():
        sub_rows = [c for c in clearances if c.subject == subject]
        assert {c.obstacle for c in sub_rows} == expected_obstacles
        for c in sub_rows:
            assert c.interference_vol_mm3 <= 0.01, (
                f"{c.subject} x {c.obstacle} interfered by {c.interference_vol_mm3:.4f} mm^3 "
                f"at angle={c.worst_angle_deg}"
            )
            min_req = 0.0 if c.obstacle in ("ots_wagos", "ots_base_wires") else (
                0.45 if (c.subject == "flag_7820K11_4x" and c.obstacle == "case_rear") else 1.0
            )
            assert c.min_clearance_mm > min_req, (
                f"{c.subject} x {c.obstacle} clearance too tight: {c.min_clearance_mm:.2f} mm (req > {min_req:.1f})"
            )
            assert c.passed

    # Straight Micro-USB plug entry clearance at the Pico cradle & case_front -X side window
    assert usb_entry.clearance_neg_y_mm > 1.0
    assert usb_entry.clearance_pos_y_mm > 1.0
    assert usb_entry.clearance_pos_z_mm > 1.0
    assert usb_entry.case_front_min_clearance_mm > 1.0
    assert usb_entry.sweep_interference_vol_mm3 <= 0.01
    assert usb_entry.base_elec_interference_vol_mm3 <= 0.01
    assert usb_entry.passed


def test_synthetic_kinked_spline_fails_bend_radius_check() -> None:
    """Negative control: a sharply kinked 3D cubic Bezier spline must fail the bend-radius check."""
    # Hairpin cubic Bezier that folds back over 3 mm -> sharp kink apex (R_min < 1.5 mm)
    p0 = np.array([0.0, 0.0, 0.0])
    p1 = np.array([0.0, 20.0, 0.0])
    p2 = np.array([3.0, 20.0, 0.0])
    p3 = np.array([3.0, 0.0, 0.0])
    t = np.linspace(0.0, 1.0, 121)[:, None]
    u = 1.0 - t
    kinked_pts = (u**3) * p0 + 3.0 * (u**2) * t * p1 + 3.0 * u * (t**2) * p2 + (t**3) * p3

    static_res = evaluate_bend_radius("synthetic_kink", "synthetic", "static", kinked_pts, FLEX_WIRE_OD_MM)
    dynamic_res = evaluate_bend_radius("synthetic_kink", "synthetic", "dynamic", kinked_pts, FLEX_WIRE_OD_MM)

    assert not static_res.passed, f"Expected kinked spline to fail static check, got R_min={static_res.min_bend_radius_mm:.2f} mm"
    assert not dynamic_res.passed, f"Expected kinked spline to fail dynamic check, got R_min={dynamic_res.min_bend_radius_mm:.2f} mm"
    assert static_res.min_bend_radius_mm < 2.0
    assert dynamic_res.min_bend_radius_mm < dynamic_res.min_allowed_mm


def test_full_audit_report_and_summary_table() -> None:
    """Full audit entrypoint must pass and format a readable multi-section summary table."""
    report = run_wire_kinematics_audit(P.SWEEP_ANGLES_DEG)
    assert report.all_passed
    summary = format_audit_summary(report)
    assert "3D Minimum Bend Radius Audit" in summary
    assert "Dynamic Flex-Loop Arc-Length Invariance" in summary
    assert "Straight Micro-USB Plug Entry Clearance" in summary
    assert "OVERALL WIRE-HARNESS KINEMATICS AUDIT: PASSED" in summary


def test_zero_intra_group_pairwise_wire_collisions() -> None:
    """Every multi-conductor wire harness and dynamic flex-loop sweep must have <= 0.01 mm^3 pairwise wire overlap."""
    from cad.b123d.vendor_aux import (
        vendor_base_wires,
        vendor_pico_pigtails,
        vendor_sloop_wires,
        vendor_wire_harness,
    )
    from cad.wire_kinematics_audit import _sweep_tube_manifold, dynamic_flex_loop_paths

    violations: list[str] = []
    static_groups = (
        ("ots_wire_harness", list(vendor_wire_harness().solids())),
        ("ots_sloop_wires", list(vendor_sloop_wires().solids())),
        ("ots_base_wires", list(vendor_base_wires().solids())),
        ("ots_pico_pigtails", list(vendor_pico_pigtails().solids())),
    )
    for gname, solids in static_groups:
        assert len(solids) >= 4, f"{gname} expected >= 4 distinct wire solids, got {len(solids)}"
        for i in range(len(solids)):
            for j in range(i + 1, len(solids)):
                inter = solids[i] & solids[j]
                vol = float(inter.volume) if inter is not None else 0.0
                if vol > 0.01:
                    violations.append(f"{gname}[{i}] x {gname}[{j}]: {vol:.4f} mm^3")

    flex_paths = dynamic_flex_loop_paths(angles=P.SWEEP_ANGLES_DEG, steps=40)
    wire_ids = list(flex_paths.keys())
    r_wire = FLEX_WIRE_OD_MM / 2.0
    for ang in P.SWEEP_ANGLES_DEG:
        tubes = [
            _sweep_tube_manifold(np.vstack([flex_paths[wid][ang][0], flex_paths[wid][ang][1][1:]])[::2], r_wire, segs=8)
            for wid in wire_ids
        ]
        for i in range(len(tubes)):
            for j in range(i + 1, len(tubes)):
                vol = float((tubes[i] ^ tubes[j]).volume())
                if vol > 0.01:
                    violations.append(f"dynamic_flex_loop({ang:+.1f}d) {wire_ids[i]} x {wire_ids[j]}: {vol:.4f} mm^3")

    assert not violations, "Intra-group wire-to-wire collisions detected:\n  " + "\n  ".join(violations)
