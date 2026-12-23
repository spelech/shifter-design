#!/usr/bin/env python3
"""Tactile force-angle curve, static restoring margin & stick-slip verification.

Driven strictly by `cad.b123d.params` (Single Source of Truth) and `BOM.md` hardware specs:
- Return die springs: McMaster `9573K32` (200 lbf/in Medium) & `9584K32` (320 lbf/in Heavy)
- Ball plunger: McMaster `3408A87` / `3408A125` (7-50 lbf over 0.096 in stroke, 3/8 in 440C ball)
- Detent seats: 3x #10 SAE Grade-8 flat washers (`98023A114`, 5.588 mm ID x 12.70 mm OD)
- Pivot bearings: 2x SAE 841 oil-embedded bronze bushings (`6338K453`, 5/16 in ID)
"""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from cad.b123d import params as P

LBF_TO_N = 4.4482216152605
LBF_PER_IN_TO_N_PER_MM = LBF_TO_N / 25.4

# McMaster-Carr BOM hardware constants
SPRING_MEDIUM_N_MM = 200.0 * LBF_PER_IN_TO_N_PER_MM  # 9573K32 (Blue GT3): 35.025 N/mm
SPRING_HEAVY_N_MM = 320.0 * LBF_PER_IN_TO_N_PER_MM  # 9584K32 (Red Rally): 56.041 N/mm
PLUNGER_F_INIT_N = 7.0 * LBF_TO_N  # 3408A87 initial end force: 31.14 N
PLUNGER_F_FINAL_N = 50.0 * LBF_TO_N  # 3408A87 full-stroke force: 222.41 N
PLUNGER_STROKE_MM = 2.4384  # 0.096 in
PLUNGER_K_N_MM = (PLUNGER_F_FINAL_N - PLUNGER_F_INIT_N) / PLUNGER_STROKE_MM  # 78.44 N/mm


@dataclass(frozen=True)
class TactileConfig:
    """Physical spring, plunger, and friction parameters for a shifter setup."""

    name: str
    spring_rate_n_mm: float = SPRING_MEDIUM_N_MM
    spring_preload_mm: float = 1.50
    plunger_flat_comp_mm: float = 1.09  # matches vendor_plunger_and_jam_nut() Z_back=30.34 mm under Z=30.50 dead-stop ceiling
    mu_ball: float = 0.10  # Lubricated 440C ball on Grade-8 steel washer
    mu_bushing: float = 0.08  # Static SAE 841 oil-embedded bronze on ground steel


@dataclass(frozen=True)
class ForceAngleSample:
    """Single-angle kinematic & force-balance evaluation."""

    angle_deg: float
    z_drop_mm: float
    slope_deg: float
    plunger_normal_n: float
    spring_torque_nm: float
    detent_torque_out_nm: float
    switch_torque_nm: float
    bushing_friction_torque_nm: float
    knob_force_out_n: float
    net_restoring_torque_nm: float


@dataclass(frozen=True)
class TactileAuditSummary:
    """Key tactile, restoring-margin, and stick-slip verification metrics."""

    config: TactileConfig
    peak_breakaway_knob_n: float
    peak_breakaway_knob_lbf: float
    peak_breakaway_angle_deg: float
    max_throw_knob_n: float
    max_throw_knob_lbf: float
    min_outer_restoring_torque_nm: float
    min_outer_restoring_angle_deg: float
    outer_pocket_return_sf: float
    detent_ramp_angle_deg: float
    friction_angle_deg: float
    self_locking_angle_deg: float
    stick_slip_margin_deg: float


MEDIUM_GT3_CONFIG = TactileConfig(name="Medium GT3 (9573K32)", spring_rate_n_mm=SPRING_MEDIUM_N_MM)
HEAVY_RALLY_CONFIG = TactileConfig(name="Heavy Rally (9584K32)", spring_rate_n_mm=SPRING_HEAVY_N_MM)


def detent_max_ramp_angle_deg() -> float:
    """Maximum geometric contact angle as the Ø3/8 in ball climbs the #10 washer ID rim."""
    hole_r = P.WASHER_ID / 2.0
    return math.degrees(math.asin(hole_r / P.BALL_R))


def evaluate_angle(angle_deg: float, cfg: TactileConfig) -> ForceAngleSample:
    """Evaluate exact torque and knob-force balance at `angle_deg` using `params.py`."""
    sgn = 1.0 if angle_deg >= 0.0 else -1.0
    u_deg = abs(angle_deg)
    rad = math.radians(u_deg)
    hole_a = P.WASHER_ID / 2.0

    on_outer = u_deg > (P.POCKET_DEG * 0.5)
    w_center_deg = P.POCKET_DEG if on_outer else 0.0
    da_rad = math.radians(u_deg - w_center_deg)
    u_signed = P.R_DET * math.tan(da_rad)
    u_abs = abs(u_signed)
    sec_local = P.R_DET * (1.0 / math.cos(da_rad) - 1.0)

    z_drop = 0.0
    slope_rad = 0.0
    if u_abs < hole_a:
        q = hole_a - u_abs
        z_drop = P.BALL_R - math.sqrt(max(0.0, P.BALL_R * P.BALL_R - q * q))
        if not on_outer:
            q_smooth = q * min(1.0, u_abs / 0.10)
            slope_rad = +math.asin(max(-0.95, min(0.95, q_smooth / P.BALL_R)))
        elif u_signed < 0.0:
            q_smooth = q * min(1.0, u_abs / 0.08)
            slope_rad = -math.asin(max(-0.95, min(0.95, q_smooth / P.BALL_R)))
        else:
            q_smooth = q * min(1.0, u_abs / 0.06)
            slope_rad = +math.asin(max(-0.95, min(0.95, q_smooth / P.BALL_R)))

    comp_ball = max(0.0, cfg.plunger_flat_comp_mm - z_drop - sec_local)
    fn_n = PLUNGER_F_INIT_N + PLUNGER_K_N_MM * comp_ball

    # Outbound detent torque (resisting push away from center)
    mu_eff = cfg.mu_ball if z_drop > 0.002 else 0.035
    phi_out = slope_rad + (math.atan(mu_eff) if u_deg > 0.04 else 0.0)
    det_torque_out_nm = sgn * fn_n * math.tan(phi_out) * (P.R_DET * 1e-3)

    # Return spring restoring torque (always pulls toward center)
    active_comp = cfg.spring_preload_mm + P.SPR_Y * math.sin(rad)
    opp_comp = max(0.0, cfg.spring_preload_mm - P.SPR_Y * math.sin(rad))
    net_spr_n = cfg.spring_rate_n_mm * (active_comp - opp_comp)
    spr_torque_nm = sgn * net_spr_n * (P.SPR_Y * math.cos(rad) * 1e-3)

    # Microswitch roller resistance (ramp slope torque during SW_ENGAGE_DEG..SW_DWELL_START_DEG; pure rolling friction in concentric dwell)
    if u_deg <= P.SW_ENGAGE_DEG:
        sw_dep = 0.0
        sw_force_n = 0.0
        sw_tangential_n = 0.0
    else:
        ramp_span = max(0.1, P.SW_DWELL_START_DEG - P.SW_ENGAGE_DEG)
        sw_dep = min(P.SW_PAD_DEP, ((u_deg - P.SW_ENGAGE_DEG) / ramp_span) * P.SW_PAD_DEP)
        sw_force_n = 0.55 + 0.85 * min(1.0, sw_dep / 1.40) + 0.35 * sw_dep
        # On the ramp: dr/dtheta / R_dwell adds tangential cam torque; in concentric dwell (dr/dtheta = 0): rolling friction only (mu=0.05)
        if u_deg < P.SW_DWELL_START_DEG:
            slope_tan = P.SW_PAD_DEP / (P.SW_CAM_R_DWELL * math.radians(ramp_span))
            sw_tangential_n = sw_force_n * (slope_tan + 0.05)
        else:
            sw_tangential_n = sw_force_n * 0.05
    sw_torque_nm = sgn * sw_tangential_n * (P.SW_CAM_R_DWELL * 1e-3)

    # Pivot bronze bushing friction torque (conservative radial load sum)
    r_pivot_m = (P.PIVOT_SH_D / 2.0) * 1e-3
    radial_load_n = fn_n + abs(net_spr_n) + sw_force_n
    bushing_torque_nm = cfg.mu_bushing * radial_load_n * r_pivot_m

    # Outbound hand force at knob (includes pivot bushing friction opposing push)
    total_out_torque_nm = abs(spr_torque_nm) + (det_torque_out_nm * sgn) + abs(sw_torque_nm) + (
        bushing_torque_nm if u_deg > 0.04 else 0.0
    )
    knob_force_out_n = sgn * total_out_torque_nm / (P.KNOB_ARM_MM * 1e-3)

    # Inbound net restoring torque on release (hand off knob, friction opposes return toward 0)
    # Center-pocket slope (+slope_rad) assists return; outer-pocket inner slope (-slope_rad) resists return.
    phi_in_assist = slope_rad - math.atan(cfg.mu_ball)
    det_assist_return_nm = fn_n * math.tan(phi_in_assist) * (P.R_DET * 1e-3)
    net_restoring_nm = abs(spr_torque_nm) + det_assist_return_nm - bushing_torque_nm

    return ForceAngleSample(
        angle_deg=angle_deg,
        z_drop_mm=z_drop,
        slope_deg=math.degrees(slope_rad),
        plunger_normal_n=fn_n,
        spring_torque_nm=spr_torque_nm,
        detent_torque_out_nm=det_torque_out_nm,
        switch_torque_nm=sw_torque_nm,
        bushing_friction_torque_nm=bushing_torque_nm,
        knob_force_out_n=knob_force_out_n,
        net_restoring_torque_nm=net_restoring_nm,
    )


def sweep_force_curve(
    cfg: TactileConfig = MEDIUM_GT3_CONFIG,
    step_deg: float = 0.1,
) -> list[ForceAngleSample]:
    """Compute the full `-MAX_THROW_DEG .. +MAX_THROW_DEG` force-angle curve."""
    n_half = int(round(P.MAX_THROW_DEG / step_deg))
    angles = np.linspace(-P.MAX_THROW_DEG, P.MAX_THROW_DEG, 2 * n_half + 1)
    return [evaluate_angle(float(a), cfg) for a in angles]


def analyze_tactile_feel(
    cfg: TactileConfig = MEDIUM_GT3_CONFIG,
    step_deg: float = 0.05,
) -> TactileAuditSummary:
    """Run breakaway, static restoring-margin, and stick-slip self-locking analysis."""
    samples = sweep_force_curve(cfg, step_deg=step_deg)
    pos_samples = [s for s in samples if s.angle_deg >= 0.0]

    # Peak detent breakaway force during center-pocket climb (0 .. washer hole rim ~2.86 deg)
    hole_rim_deg = math.degrees(math.atan((P.WASHER_ID / 2.0) / P.R_DET))
    breakaway_zone = [s for s in pos_samples if 0.0 < s.angle_deg <= hole_rim_deg]
    peak_s = max(breakaway_zone, key=lambda s: s.knob_force_out_n)
    max_throw_s = pos_samples[-1]

    # Minimum net restoring torque across the throw outside the neutral deadband (0.5 deg .. MAX_THROW_DEG)
    outer_zone = [s for s in pos_samples if s.angle_deg >= 0.5]
    min_rest_s = min(outer_zone, key=lambda s: s.net_restoring_torque_nm)

    # Analytical outer-pocket rim return safety factor (worst-case ball seated on inner edge of outer washer)
    alpha_max_deg = detent_max_ramp_angle_deg()
    alpha_max_rad = math.radians(alpha_max_deg)
    hole_a = P.WASHER_ID / 2.0
    zd_shift = P.BALL_R - math.sqrt(P.BALL_R * P.BALL_R - hole_a * hole_a)
    fn_shift_n = PLUNGER_F_INIT_N + PLUNGER_K_N_MM * max(0.0, cfg.plunger_flat_comp_mm - zd_shift)
    p_rad = math.radians(P.POCKET_DEG)
    spr_at_pocket_n = cfg.spring_rate_n_mm * (cfg.spring_preload_mm + P.SPR_Y * math.sin(p_rad))
    tau_spr_pocket_nm = spr_at_pocket_n * (P.SPR_Y * math.cos(p_rad) * 1e-3)
    tau_hold_pocket_nm = fn_shift_n * math.tan(alpha_max_rad + math.atan(cfg.mu_ball)) * (P.R_DET * 1e-3)
    tau_bush_pocket_nm = cfg.mu_bushing * (fn_shift_n + spr_at_pocket_n) * ((P.PIVOT_SH_D / 2.0) * 1e-3)
    outer_return_sf = tau_spr_pocket_nm / (tau_hold_pocket_nm + tau_bush_pocket_nm)

    # Stick-slip / wedge self-locking angle check: lockup occurs at alpha + atan(mu) >= 90 deg
    friction_angle_deg = math.degrees(math.atan(cfg.mu_ball))
    self_locking_angle_deg = 90.0 - friction_angle_deg
    stick_slip_margin_deg = self_locking_angle_deg - alpha_max_deg

    return TactileAuditSummary(
        config=cfg,
        peak_breakaway_knob_n=peak_s.knob_force_out_n,
        peak_breakaway_knob_lbf=peak_s.knob_force_out_n / LBF_TO_N,
        peak_breakaway_angle_deg=peak_s.angle_deg,
        max_throw_knob_n=max_throw_s.knob_force_out_n,
        max_throw_knob_lbf=max_throw_s.knob_force_out_n / LBF_TO_N,
        min_outer_restoring_torque_nm=min_rest_s.net_restoring_torque_nm,
        min_outer_restoring_angle_deg=min_rest_s.angle_deg,
        outer_pocket_return_sf=outer_return_sf,
        detent_ramp_angle_deg=alpha_max_deg,
        friction_angle_deg=friction_angle_deg,
        self_locking_angle_deg=self_locking_angle_deg,
        stick_slip_margin_deg=stick_slip_margin_deg,
    )


def main() -> None:
    print("=== Tactile Force-Angle & Stick-Slip Verification ===")
    for cfg in (MEDIUM_GT3_CONFIG, HEAVY_RALLY_CONFIG):
        s = analyze_tactile_feel(cfg)
        print(f"\n[{s.config.name}] (k={cfg.spring_rate_n_mm:.2f} N/mm, mu_ball={cfg.mu_ball:.2f}, mu_bush={cfg.mu_bushing:.2f})")
        print(f"  Peak breakaway at knob   : {s.peak_breakaway_knob_n:6.2f} N ({s.peak_breakaway_knob_lbf:5.2f} lbf) @ {s.peak_breakaway_angle_deg:.2f} deg")
        print(f"  Force at max throw       : {s.max_throw_knob_n:6.2f} N ({s.max_throw_knob_lbf:5.2f} lbf) @ {P.MAX_THROW_DEG:.2f} deg")
        print(f"  Min outer restoring trq  : {s.min_outer_restoring_torque_nm:6.3f} N*m @ {s.min_outer_restoring_angle_deg:.2f} deg")
        print(f"  Outer-pocket return SF   : {s.outer_pocket_return_sf:6.2f}x")
        print(
            f"  Detent ramp vs lockup    : alpha={s.detent_ramp_angle_deg:.2f} deg, "
            f"phi_f={s.friction_angle_deg:.2f} deg, lock={s.self_locking_angle_deg:.2f} deg "
            f"(margin {s.stick_slip_margin_deg:+.2f} deg)"
        )


if __name__ == "__main__":
    main()
