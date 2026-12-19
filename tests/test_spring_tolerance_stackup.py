"""Automated Return-Spring Preload & Coil-Bind Tolerance Stack-Up Tests (Worst-Case, RSS, Monte Carlo)."""
from __future__ import annotations

import pytest

from cad.b123d import params as P
from cad.spring_tolerance_stackup import (
    BOM_RETURN_SPRINGS,
    ReturnSpringToleranceSpec,
    evaluate_all_bom_springs,
    evaluate_spring_tolerance_stackup,
    format_markdown_report,
    sweep_spr_seat_z,
)


def test_both_bom_springs_maintain_positive_preload_across_all_tolerances() -> None:
    """Both 9573K32 (Blue) and 9584K32 (Red) must retain positive preload at 0 deg even at worst-case stack-up."""
    results = evaluate_all_bom_springs(n_samples=20_000)
    for sku, res in results.items():
        assert res.nominal_preload_mm >= 1.00, f"{sku} nominal preload unexpectedly low: {res.nominal_preload_mm}"
        assert res.wc_min_preload_mm >= 0.20, f"{sku} worst-case preload too low: {res.wc_min_preload_mm}"
        assert res.rss_3sigma_min_preload_mm >= 0.50
        assert res.mc_preload_cpk >= 2.0, f"{sku} preload Cpk degraded: {res.mc_preload_cpk}"
        assert res.mc_prob_no_preload == 0.0, f"{sku} lost preload in Monte Carlo ({res.mc_prob_no_preload})"


def test_blue_9573k32_passes_coil_bind_and_catalog_stroke_across_tolerances() -> None:
    """Primary 9573K32 Blue die spring must stay clear of coil bind and <=37% catalog stroke at +-13.4 deg."""
    res = evaluate_all_bom_springs(n_samples=20_000)["9573K32"]
    assert res.nominal_coil_bind_margin_mm >= 4.00
    assert res.rss_3sigma_min_coil_bind_margin_mm >= 3.50
    assert res.wc_min_coil_bind_margin_mm >= 3.00, (
        f"9573K32 worst-case coil-bind margin dropped to {res.wc_min_coil_bind_margin_mm:.3f} mm"
    )
    assert res.mc_coil_bind_cpk >= 8.0
    assert res.mc_prob_coil_bind == 0.0
    assert res.nominal_pct_comp <= res.catalog_max_deflection_pct
    assert res.mc_prob_over_catalog == 0.0


def test_red_9584k32_passes_coil_bind_and_catalog_stroke_across_tolerances() -> None:
    """With SPR_SEAT_Z=12.15 mm, optional 9584K32 Red spring must have zero coil bind and <=30% stroke."""
    res = evaluate_all_bom_springs(n_samples=20_000)["9584K32"]
    assert res.nominal_coil_bind_margin_mm >= 2.80
    assert res.rss_3sigma_min_coil_bind_margin_mm >= 2.30
    assert res.wc_min_coil_bind_margin_mm >= 1.80
    assert res.mc_coil_bind_cpk >= 5.0
    assert res.mc_prob_coil_bind == 0.0
    assert res.nominal_pct_comp <= res.catalog_max_deflection_pct
    assert res.mc_prob_over_catalog == 0.0


def test_spr_seat_z_sweep_supports_up_to_2p5mm_blue_preload_insert() -> None:
    """Verify dropping a +2.5 mm rigid preload ring into the 12.15 mm cup stays safe for 9573K32 Blue."""
    rows = sweep_spr_seat_z(deltas_mm=(0.0, 2.5), n_samples=20_000)
    shimmed = rows[1]["results"]
    blue = shimmed["9573K32"]
    assert blue["wc_min_preload_mm"] >= 2.50
    assert blue["wc_min_coil_bind_margin_mm"] >= 0.90
    assert blue["mc_prob_coil_bind"] == 0.0
    assert blue["mc_prob_over_catalog"] <= 0.005


def test_synthetic_negative_cases_catch_preload_loss_and_hard_coil_bind() -> None:
    """Negative verification: auditor must catch a too-short spring (no preload) and a raised seat (coil bind)."""
    short_spring = ReturnSpringToleranceSpec(
        sku="SYNTH-SHORT",
        name="Synthetic Too-Short Spring",
        rate_lbf_per_in=200.0,
        free_length_mm=32.50,  # shorter than 33.00 mm neutral pocket
        free_length_tol_mm=0.38,
        solid_height_mm=20.00,
        solid_height_tol_mm=0.25,
        catalog_max_deflection_pct=37.0,
    )
    short_res = evaluate_spring_tolerance_stackup(short_spring, n_samples=5_000)
    assert short_res.nominal_preload_mm < 0.0
    assert short_res.wc_min_preload_mm < 0.0
    assert short_res.mc_prob_no_preload > 0.95

    raised_seat_res = evaluate_spring_tolerance_stackup(
        BOM_RETURN_SPRINGS[0], spr_seat_z_mm=P.SPR_SEAT_Z + 6.5, n_samples=5_000
    )
    assert raised_seat_res.nominal_coil_bind_margin_mm < 0.0
    assert raised_seat_res.wc_min_coil_bind_margin_mm < 0.0
    assert raised_seat_res.mc_prob_coil_bind > 0.99


def test_markdown_report_formatter_renders_tables() -> None:
    res = evaluate_all_bom_springs(n_samples=2_000)
    sweep = sweep_spr_seat_z(deltas_mm=(0.0, -2.5), n_samples=2_000)
    md = format_markdown_report(res, sweep)
    assert "9573K32" in md and "9584K32" in md and "SPR_SEAT_Z" in md
    assert pytest.approx(res["9573K32"].nominal_preload_mm, abs=1e-3) == round(38.10 - (P.SPR_TOP0_Z - P.SPR_SEAT_Z), 3)
