"""Verification tests for clamshell hinge swept collision, DFA tool-access/insertion, and tactile force/stick-slip."""
from __future__ import annotations

import math

import pytest

from cad.b123d import params as P
from cad.dfa_kinematics import (
    CLAMSHELL_SWEEP_ANGLES,
    ToolAccessCheck,
    run_clamshell_sweep,
    run_insertion_path_audit,
    run_tool_access_audit,
)
from cad.tactile_force import (
    HEAVY_RALLY_CONFIG,
    MEDIUM_GT3_CONFIG,
    TactileConfig,
    analyze_tactile_feel,
    evaluate_angle,
    sweep_force_curve,
)


def test_clamshell_sweep_zero_unexpected_interference() -> None:
    """Sweep `case_rear` and `case_front` 0..100 deg against all critical chassis, rig, and lever meshes."""
    hits = run_clamshell_sweep(angles_deg=CLAMSHELL_SWEEP_ANGLES)
    unexpected = [h for h in hits if h.is_unexpected]
    assert not unexpected, (
        "Unexpected clamshell hinge sweep interference:\n"
        + "\n".join(
            f"  {h.case_half} x {h.target} @ {h.open_deg:.0f} deg: {h.volume_mm3:.3f} mm^3 "
            f"(limit {h.allowed_max_mm3:.2f}) bbox={h.bbox_min}..{h.bbox_max}"
            for h in unexpected
        )
    )

    # Zero-tolerance clearance against knob, stick, rig extrusion, electronics tray, and aluminum pillars
    strict_clear_targets = {"knob", "ots_stick", "ots_simlab", "base_electronics", "ots_pillars"}
    strict_hits = [h for h in hits if h.target in strict_clear_targets]
    assert not strict_hits, f"Clamshell collided with zero-tolerance target(s): {strict_hits}"


def test_clamshell_usb_unplug_window_and_zero_rear_base_graze() -> None:
    """Verify v8.9 closed -X side USB port clearance (0 mm) & unplugged linear slide-out clearance across 0..120 mm."""
    hits = run_clamshell_sweep(angles_deg=CLAMSHELL_SWEEP_ANGLES)

    usb_hits = [h for h in hits if h.case_half == "case_front" and h.target == "ots_usb_cable"]
    assert not usb_hits, f"case_front hits ots_usb_cable in closed state: {usb_hits}"

    pico_hits = [h for h in hits if h.case_half == "case_front" and h.target == "ots_pico"]
    assert not pico_hits, f"case_front grazes transverse ots_pico USB lip during 0..120 mm slide-out: {pico_hits}"

    rear_base_hits = [h for h in hits if h.case_half == "case_rear" and h.target == "base_core"]
    assert not rear_base_hits, f"case_rear grazes base_core during linear slide-out: {rear_base_hits}"


def test_dfa_all_switch_bolts_unobstructed_post_electronics() -> None:
    """All 4x horizontal +X M3x16 switch bolts have unobstructed 45 mm driver access even with base_electronics mounted."""
    checks = []
    x_head_top = P.SW_BOLT_HEAD_X + 3.20
    for side_tag, sy in (("rear", -1.0), ("front", 1.0)):
        for h_tag, (mhy, mhz) in (("lower", P.SW_HOLE_LOWER), ("upper", P.SW_HOLE_UPPER)):
            checks.append(
                ToolAccessCheck(
                    name=f"m3_switch_{side_tag}_{h_tag}_post_elec",
                    fastener_group="M3_switch",
                    p_start=(x_head_top, sy * mhy, mhz),
                    p_end=(x_head_top + 45.0, sy * mhy, mhz),
                    tool_diameter_mm=4.2,
                    obstacles=("base_core", "base_electronics", "ots_pillars"),
                )
            )
    results = run_tool_access_audit(checks=checks)
    blocked = [r for r in results if not r.unobstructed]
    assert not blocked, f"Expected unobstructed +X hex driver access on all 4x YZ switch bolts: {blocked}"


def test_dfa_default_tool_access_and_linear_insertion_paths_all_pass() -> None:
    """Verify all 27 default tool-access envelopes and all 6 linear drop-in insertion paths pass."""
    tool_results = run_tool_access_audit()
    assert len(tool_results) >= 27
    blocked_tools = [r.check.name for r in tool_results if not r.unobstructed]
    assert not blocked_tools, f"Obstructed default DFA tool-access envelopes: {blocked_tools}"

    ins_results = run_insertion_path_audit()
    assert len(ins_results) >= 6
    blocked_ins = [r.spec.part for r in ins_results if not r.unobstructed]
    assert not blocked_ins, f"Obstructed default DFA linear insertion paths: {blocked_ins}"


def test_tactile_force_curve_symmetry_and_realistic_breakaway() -> None:
    """Knob force-angle curve is odd-symmetric with realistic GT3/Rally tactile breakaway forces."""
    curve = sweep_force_curve(MEDIUM_GT3_CONFIG, step_deg=0.5)
    assert curve[0].angle_deg == pytest.approx(-P.MAX_THROW_DEG)
    assert curve[-1].angle_deg == pytest.approx(+P.MAX_THROW_DEG)

    # Exact odd symmetry between upshift (-theta) and downshift (+theta)
    for angle in (1.0, 4.0, 8.0, 11.4, P.MAX_THROW_DEG):
        f_pos = evaluate_angle(+angle, MEDIUM_GT3_CONFIG).knob_force_out_n
        f_neg = evaluate_angle(-angle, MEDIUM_GT3_CONFIG).knob_force_out_n
        assert f_pos == pytest.approx(-f_neg, rel=1e-6)

    med = analyze_tactile_feel(MEDIUM_GT3_CONFIG)
    heavy = analyze_tactile_feel(HEAVY_RALLY_CONFIG)

    # Realistic tactile breakaway at knob: ~7.7 lbf (Medium GT3) / ~9.1 lbf (Heavy Rally)
    assert 20.0 <= med.peak_breakaway_knob_n <= 55.0
    assert 25.0 <= heavy.peak_breakaway_knob_n <= 75.0
    assert heavy.peak_breakaway_knob_n > med.peak_breakaway_knob_n
    assert heavy.max_throw_knob_n > med.max_throw_knob_n


@pytest.mark.parametrize(
    "cfg",
    [
        MEDIUM_GT3_CONFIG,
        HEAVY_RALLY_CONFIG,
        TactileConfig(name="Medium Dry Worst-Case", mu_ball=0.20, mu_bushing=0.12),
    ],
)
def test_tactile_positive_restoring_torque_under_static_friction(cfg: TactileConfig) -> None:
    """Net restoring torque remains strictly positive across throw under static friction (zero off-center hangup)."""
    summary = analyze_tactile_feel(cfg)
    assert summary.min_outer_restoring_torque_nm > 0.5, (
        f"{cfg.name}: insufficient restoring torque {summary.min_outer_restoring_torque_nm:.3f} N*m "
        f"at {summary.min_outer_restoring_angle_deg:.2f} deg"
    )
    assert summary.outer_pocket_return_sf >= 1.5, (
        f"{cfg.name}: outer-pocket return SF {summary.outer_pocket_return_sf:.2f}x < 1.5x"
    )


@pytest.mark.parametrize("mu_ball", [0.10, 0.15, 0.25])
def test_detent_ramp_angle_below_self_locking_limit(mu_ball: float) -> None:
    """Detent ramp angle stays well below the wedge self-locking angle (zero stick-slip lockup)."""
    cfg = TactileConfig(name=f"Stick-Slip mu={mu_ball}", mu_ball=mu_ball)
    summary = analyze_tactile_feel(cfg)
    expected_ramp = math.degrees(math.asin((P.WASHER_ID / 2.0) / P.BALL_R))
    assert summary.detent_ramp_angle_deg == pytest.approx(expected_ramp, rel=1e-6)
    assert summary.detent_ramp_angle_deg < 40.0
    assert summary.detent_ramp_angle_deg + summary.friction_angle_deg < 55.0
    assert summary.stick_slip_margin_deg > 35.0
