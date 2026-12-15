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


def test_clamshell_tracked_bounds_and_usb_unplug_window() -> None:
    """Verify tracked regression bound on `case_rear x base_core` and BOM.md USB-unplug constraint."""
    hits = run_clamshell_sweep(angles_deg=CLAMSHELL_SWEEP_ANGLES)

    usb_hits = [h for h in hits if h.case_half == "case_front" and h.target == "ots_usb_cable"]
    assert all(h.open_deg >= 20.0 for h in usb_hits), "case_front must clear ots_usb_cable when closed/cracked (0..10 deg)"
    assert max((h.volume_mm3 for h in usb_hits), default=0.0) <= 65.0

    # Tracked regression bound: TODO add +X bottom rear relief cut in part_case.py on next STL/media rebuild
    rear_base_hits = [h for h in hits if h.case_half == "case_rear" and h.target == "base_core"]
    assert all(h.open_deg >= 60.0 for h in rear_base_hits), "case_rear must clear base_core through 50 deg"
    assert max((h.volume_mm3 for h in rear_base_hits), default=0.0) <= 9.5
    for h in rear_base_hits:
        assert h.bbox_min[0] >= 13.0 and h.bbox_max[0] <= 28.5
        assert h.bbox_min[1] >= -72.5 and h.bbox_max[1] <= -70.5
        assert h.bbox_min[2] >= 3.0 and h.bbox_max[2] <= 6.5


def test_dfa_tool_access_envelopes_unobstructed() -> None:
    """All 5 fastener families (M8 rig, M3 switch, M3 detent, M3 Euro strip, M3 hinge) have unobstructed tool access."""
    results = run_tool_access_audit()
    groups = {r.check.fastener_group for r in results}
    assert groups == {"M8_rig", "M3_switch", "M3_detent", "M3_euro_strip", "M3_hinge"}

    blocked = [r for r in results if not r.unobstructed]
    assert not blocked, (
        "Blocked DFA tool-access envelope(s):\n"
        + "\n".join(f"  {r.check.name}: {r.hits}" for r in blocked)
    )


def test_dfa_front_lower_switch_bolt_sequencing_constraint() -> None:
    """Straight 45 mm driver on `m3_switch_front_lower` hits `base_electronics` at Y>=83.6 mm (tighten pre-electronics)."""
    post_elec_check = ToolAccessCheck(
        name="m3_switch_front_lower_post_elec",
        fastener_group="M3_switch",
        p_start=(P.SW_X_OFF - 11.10, P.SW_Y + 9.40, P.SW_Z_BOT + 2.80),
        p_end=(P.SW_X_OFF - 11.10, P.SW_Y + 54.40, P.SW_Z_BOT + 2.80),
        tool_diameter_mm=4.2,
        obstacles=("base_electronics",),
    )
    res = run_tool_access_audit(checks=[post_elec_check])[0]
    assert not res.unobstructed, "Expected straight 45 mm driver to confirm Pico cradle interference post-electronics"
    obs, vol, bmin, _ = res.hits[0]
    assert obs == "base_electronics"
    assert vol > 10.0 and bmin[1] >= P.MOD_PICO_Y - 0.5


def test_dfa_linear_insertion_paths_unobstructed() -> None:
    """All 5 drop-in serviceable parts insert linearly into seated position with zero overhang/wall collision."""
    results = run_insertion_path_audit()
    parts = {r.spec.part for r in results}
    assert parts == {
        "detent_insert",
        "switch_cartridge_front",
        "switch_cartridge_rear",
        "ots_pico",
        "ots_wagos",
    }
    blocked = [r for r in results if not r.unobstructed]
    assert not blocked, (
        "Blocked linear insertion path(s):\n"
        + "\n".join(f"  {r.spec.part}: {r.hits[:3]}" for r in blocked)
    )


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
