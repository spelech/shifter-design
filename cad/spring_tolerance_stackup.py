#!/usr/bin/env python3
"""Return-spring preload & coil-bind tolerance stack-up (Worst-Case, RSS, and Monte Carlo).

Evaluates the BOM return die springs (`9573K32` Blue 200 lbf/in and `9584K32` Red 320 lbf/in)
directly against `cad.b123d.params` SSoT geometry without TPU shims/caps, propagating:
  - Spring free-length (`L0`) & solid-height (`H_solid`) commercial die-spring tolerances
  - Printed `SPR_SEAT_Z`, `SPR_TOP0_Z`, `SPR_Y`, `PIVOT_Z`, and hard-stop `MAX_THROW_DEG` tolerances

Checks:
  1. Positive preload at 0 deg neutral (`preload_mm > 0`) across all tolerance corners & MC samples.
  2. Positive coil-bind clearance at +-MAX_THROW_DEG (`min_height - H_solid > 0`).
  3. Catalog max-deflection stroke margin (`pct_comp <= catalog_max_deflection_pct`).
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math

import numpy as np

from cad.b123d import params as P


@dataclass(frozen=True)
class ReturnSpringToleranceSpec:
    """Catalog & commercial tolerance specification for a 3/4\" x 1.5\" die spring."""

    sku: str
    name: str
    rate_lbf_per_in: float
    free_length_mm: float
    free_length_tol_mm: float  # +-3 sigma (ISO 10243 / commercial die-spring +-1%)
    solid_height_mm: float
    solid_height_tol_mm: float  # +-3 sigma wire/coil-count solid-height stack tolerance
    catalog_max_deflection_pct: float


@dataclass(frozen=True)
class AssemblyToleranceBand:
    """+-3 sigma half-range tolerances on printed & assembled spring-bay geometry."""

    spr_seat_z_tol_mm: float = 0.20  # FDM Z layer + cup floor tolerance
    spr_top0_z_tol_mm: float = 0.25  # Rocker spine Z + 47065T259 thickness stack
    pivot_z_tol_mm: float = 0.15  # 5537T951 side-plate hole + 6338K453 bushing radial play
    spr_y_tol_mm: float = 0.20  # FDM XY cup center + lever arm Y tolerance
    max_throw_deg_tol: float = 0.35  # Hard-stop bolt height / locknut / spine face tolerance


BOM_RETURN_SPRINGS: tuple[ReturnSpringToleranceSpec, ...] = (
    ReturnSpringToleranceSpec(
        sku="9573K32",
        name="Blue Medium-Duty Die Spring (200 lbf/in · GT3)",
        rate_lbf_per_in=200.0,
        free_length_mm=38.10,
        free_length_tol_mm=0.38,
        solid_height_mm=22.86,
        solid_height_tol_mm=0.25,
        catalog_max_deflection_pct=37.0,
    ),
    ReturnSpringToleranceSpec(
        sku="9584K32",
        name="Red Heavy-Duty Die Spring (320 lbf/in · Rally)",
        rate_lbf_per_in=320.0,
        free_length_mm=38.10,
        free_length_tol_mm=0.38,
        solid_height_mm=24.38,
        solid_height_tol_mm=0.25,
        catalog_max_deflection_pct=30.0,
    ),
)

DEFAULT_ASSEMBLY_TOLS = AssemblyToleranceBand()


@dataclass(frozen=True)
class SpringStackupResult:
    """Nominal, Worst-Case, RSS-3sigma, and Monte Carlo preload & coil-bind stack-up metrics."""

    sku: str
    name: str
    spr_seat_z_mm: float
    n_samples: int
    # Nominal
    nominal_neutral_height_mm: float
    nominal_preload_mm: float
    nominal_stroke_mm: float
    nominal_max_deflection_mm: float
    nominal_min_height_mm: float
    nominal_coil_bind_margin_mm: float
    nominal_pct_comp: float
    catalog_max_deflection_pct: float
    # Preload (LSL = 0.0 mm)
    wc_min_preload_mm: float
    rss_3sigma_min_preload_mm: float
    mc_preload_mean_mm: float
    mc_preload_std_mm: float
    mc_preload_p001_mm: float
    mc_preload_cpk: float
    mc_prob_no_preload: float
    # Coil-bind clearance (LSL = 0.0 mm)
    wc_min_coil_bind_margin_mm: float
    rss_3sigma_min_coil_bind_margin_mm: float
    mc_coil_bind_mean_mm: float
    mc_coil_bind_std_mm: float
    mc_coil_bind_p001_mm: float
    mc_coil_bind_cpk: float
    mc_prob_coil_bind: float
    # Catalog stroke utilization
    wc_max_pct_comp: float
    mc_pct_comp_p999: float
    mc_prob_over_catalog: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _kinematics(
    l0: np.ndarray | float,
    h_solid: np.ndarray | float,
    spr_seat_z: np.ndarray | float,
    spr_top0_z: np.ndarray | float,
    pivot_z: np.ndarray | float,
    spr_y: np.ndarray | float,
    throw_deg: np.ndarray | float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return (neutral_h, preload, stroke, min_h, coil_bind_margin, pct_comp)."""
    neutral_h = np.asarray(spr_top0_z, dtype=np.float64) - np.asarray(spr_seat_z, dtype=np.float64)
    preload = np.asarray(l0, dtype=np.float64) - neutral_h
    theta = np.radians(np.asarray(throw_deg, dtype=np.float64))
    # Exact tilted-plane vertical drop at fixed world Y = spr_y:
    # z_bar(y) = pivot_z - (pivot_z - spr_top0_z) / cos(theta) - y * tan(theta)
    stroke = np.asarray(spr_y, dtype=np.float64) * np.tan(theta) + (
        np.asarray(pivot_z, dtype=np.float64) - np.asarray(spr_top0_z, dtype=np.float64)
    ) * (1.0 / np.cos(theta) - 1.0)
    d_max = preload + stroke
    min_h = neutral_h - stroke
    coil_bind_margin = min_h - np.asarray(h_solid, dtype=np.float64)
    pct_comp = (d_max / np.asarray(l0, dtype=np.float64)) * 100.0
    return neutral_h, preload, stroke, min_h, coil_bind_margin, pct_comp


def _cpk_lower(mean: float, std: float, lsl: float = 0.0) -> float:
    if std <= 1e-12:
        return float("inf") if mean > lsl else float("-inf")
    return (mean - lsl) / (3.0 * std)


def evaluate_spring_tolerance_stackup(
    spec: ReturnSpringToleranceSpec,
    *,
    tols: AssemblyToleranceBand = DEFAULT_ASSEMBLY_TOLS,
    spr_seat_z_mm: float = P.SPR_SEAT_Z,
    spr_top0_z_mm: float = P.SPR_TOP0_Z,
    pivot_z_mm: float = P.PIVOT_Z,
    spr_y_mm: float = P.SPR_Y,
    max_throw_deg: float = P.MAX_THROW_DEG,
    n_samples: int = 20_000,
    seed: int = 20260410,
) -> SpringStackupResult:
    """Run Nominal, Worst-Case, RSS-3sigma, and Monte Carlo stack-up for one return spring."""
    nom_nh, nom_pre, nom_str, nom_mh, nom_cb, nom_pct = _kinematics(
        spec.free_length_mm,
        spec.solid_height_mm,
        spr_seat_z_mm,
        spr_top0_z_mm,
        pivot_z_mm,
        spr_y_mm,
        max_throw_deg,
    )

    # Worst-Case corners:
    # 1) Min preload: shortest L0, widest neutral pocket (lowest SPR_SEAT_Z, highest SPR_TOP0_Z)
    _, wc_pre, _, _, _, _ = _kinematics(
        spec.free_length_mm - spec.free_length_tol_mm,
        spec.solid_height_mm,
        spr_seat_z_mm - tols.spr_seat_z_tol_mm,
        spr_top0_z_mm + tols.spr_top0_z_tol_mm,
        pivot_z_mm,
        spr_y_mm,
        max_throw_deg,
    )
    # 2) Min coil-bind margin: highest SPR_SEAT_Z, lowest SPR_TOP0_Z, highest PIVOT_Z,
    #    largest SPR_Y, largest throw angle, tallest solid height.
    _, _, _, _, wc_cb, _ = _kinematics(
        spec.free_length_mm,
        spec.solid_height_mm + spec.solid_height_tol_mm,
        spr_seat_z_mm + tols.spr_seat_z_tol_mm,
        spr_top0_z_mm - tols.spr_top0_z_tol_mm,
        pivot_z_mm + tols.pivot_z_tol_mm,
        spr_y_mm + tols.spr_y_tol_mm,
        max_throw_deg + tols.max_throw_deg_tol,
    )
    # 3) Max % compression: longest L0? Check both L0 +/- since pct = 1 - min_h / L0 -> largest L0 maximizes pct!
    _, _, _, _, _, wc_pct = _kinematics(
        spec.free_length_mm + spec.free_length_tol_mm,
        spec.solid_height_mm,
        spr_seat_z_mm + tols.spr_seat_z_tol_mm,
        spr_top0_z_mm - tols.spr_top0_z_tol_mm,
        pivot_z_mm + tols.pivot_z_tol_mm,
        spr_y_mm + tols.spr_y_tol_mm,
        max_throw_deg + tols.max_throw_deg_tol,
    )

    # Linearized RSS 3-sigma half-bands:
    th = math.radians(max_throw_deg)
    d_cb_d_seat = -1.0
    d_cb_d_top0 = math.cos(th)
    d_cb_d_piv = -(1.0 - math.cos(th))
    d_cb_d_y = -math.sin(th)
    d_cb_d_th = -(spr_y_mm * math.cos(th) + (pivot_z_mm - spr_top0_z_mm) * math.sin(th))
    d_cb_d_hsol = -1.0

    rss_pre_3s = math.sqrt(
        spec.free_length_tol_mm**2 + tols.spr_seat_z_tol_mm**2 + tols.spr_top0_z_tol_mm**2
    )
    rss_cb_3s = math.sqrt(
        (d_cb_d_seat * tols.spr_seat_z_tol_mm) ** 2
        + (d_cb_d_top0 * tols.spr_top0_z_tol_mm) ** 2
        + (d_cb_d_piv * tols.pivot_z_tol_mm) ** 2
        + (d_cb_d_y * tols.spr_y_tol_mm) ** 2
        + (d_cb_d_th * math.radians(tols.max_throw_deg_tol)) ** 2
        + (d_cb_d_hsol * spec.solid_height_tol_mm) ** 2
    )

    # Deterministic seeded Monte Carlo (each +-tol represents +-3 sigma)
    rng = np.random.default_rng(seed)
    l0_s = rng.normal(spec.free_length_mm, spec.free_length_tol_mm / 3.0, n_samples)
    hsol_s = rng.normal(spec.solid_height_mm, spec.solid_height_tol_mm / 3.0, n_samples)
    seat_s = rng.normal(spr_seat_z_mm, tols.spr_seat_z_tol_mm / 3.0, n_samples)
    top0_s = rng.normal(spr_top0_z_mm, tols.spr_top0_z_tol_mm / 3.0, n_samples)
    piv_s = rng.normal(pivot_z_mm, tols.pivot_z_tol_mm / 3.0, n_samples)
    sy_s = rng.normal(spr_y_mm, tols.spr_y_tol_mm / 3.0, n_samples)
    th_s = rng.normal(max_throw_deg, tols.max_throw_deg_tol / 3.0, n_samples)

    _, pre_s, _, _, cb_s, pct_s = _kinematics(l0_s, hsol_s, seat_s, top0_s, piv_s, sy_s, th_s)

    pre_mean, pre_std = float(np.mean(pre_s)), float(np.std(pre_s, ddof=1))
    cb_mean, cb_std = float(np.mean(cb_s)), float(np.std(cb_s, ddof=1))

    return SpringStackupResult(
        sku=spec.sku,
        name=spec.name,
        spr_seat_z_mm=round(spr_seat_z_mm, 3),
        n_samples=n_samples,
        nominal_neutral_height_mm=round(float(nom_nh), 3),
        nominal_preload_mm=round(float(nom_pre), 3),
        nominal_stroke_mm=round(float(nom_str), 3),
        nominal_max_deflection_mm=round(float(nom_pre + nom_str), 3),
        nominal_min_height_mm=round(float(nom_mh), 3),
        nominal_coil_bind_margin_mm=round(float(nom_cb), 3),
        nominal_pct_comp=round(float(nom_pct), 2),
        catalog_max_deflection_pct=spec.catalog_max_deflection_pct,
        wc_min_preload_mm=round(float(wc_pre), 3),
        rss_3sigma_min_preload_mm=round(float(nom_pre) - rss_pre_3s, 3),
        mc_preload_mean_mm=round(pre_mean, 3),
        mc_preload_std_mm=round(pre_std, 4),
        mc_preload_p001_mm=round(float(np.percentile(pre_s, 0.1)), 3),
        mc_preload_cpk=round(_cpk_lower(pre_mean, pre_std, 0.0), 3),
        mc_prob_no_preload=round(float(np.mean(pre_s <= 0.0)), 6),
        wc_min_coil_bind_margin_mm=round(float(wc_cb), 3),
        rss_3sigma_min_coil_bind_margin_mm=round(float(nom_cb) - rss_cb_3s, 3),
        mc_coil_bind_mean_mm=round(cb_mean, 3),
        mc_coil_bind_std_mm=round(cb_std, 4),
        mc_coil_bind_p001_mm=round(float(np.percentile(cb_s, 0.1)), 3),
        mc_coil_bind_cpk=round(_cpk_lower(cb_mean, cb_std, 0.0), 3),
        mc_prob_coil_bind=round(float(np.mean(cb_s <= 0.0)), 6),
        wc_max_pct_comp=round(float(wc_pct), 2),
        mc_pct_comp_p999=round(float(np.percentile(pct_s, 99.9)), 2),
        mc_prob_over_catalog=round(float(np.mean(pct_s > spec.catalog_max_deflection_pct)), 6),
    )


def evaluate_all_bom_springs(
    *,
    spr_seat_z_mm: float = P.SPR_SEAT_Z,
    n_samples: int = 20_000,
    seed: int = 20260410,
) -> dict[str, SpringStackupResult]:
    """Evaluate tolerance stack-up for both BOM return die springs (`9573K32` & `9584K32`)."""
    return {
        spec.sku: evaluate_spring_tolerance_stackup(
            spec, spr_seat_z_mm=spr_seat_z_mm, n_samples=n_samples, seed=seed
        )
        for spec in BOM_RETURN_SPRINGS
    }


def sweep_spr_seat_z(
    deltas_mm: tuple[float, ...] = (0.0, -1.0, -1.5, -2.0, -2.5, -3.0),
    *,
    n_samples: int = 20_000,
    seed: int = 20260410,
) -> list[dict[str, object]]:
    """Sweep `SPR_SEAT_Z` offsets to compare preload, coil-bind Cpk, and catalog-stroke compliance."""
    rows: list[dict[str, object]] = []
    for dz in deltas_mm:
        seat_z = round(P.SPR_SEAT_Z + dz, 3)
        res_map = evaluate_all_bom_springs(spr_seat_z_mm=seat_z, n_samples=n_samples, seed=seed)
        rows.append(
            {
                "delta_mm": dz,
                "spr_seat_z_mm": seat_z,
                "results": {sku: r.to_dict() for sku, r in res_map.items()},
            }
        )
    return rows


def format_markdown_report(
    results: dict[str, SpringStackupResult],
    sweep_rows: list[dict[str, object]] | None = None,
) -> str:
    """Render a concise Markdown summary table for terminal or PR output."""
    lines = [
        "### Return-Spring Preload & Coil-Bind Tolerance Stack-Up (No TPU Shims)",
        "",
        "| SKU | Nominal Preload | WC Min Preload | Preload Cpk | Nominal Coil-Bind | RSS-3σ Min | WC Min Coil-Bind | Coil-Bind Cpk | P(Bind) | Nom % / Cat % | P(Over Cat) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in results.values():
        lines.append(
            f"| `{r.sku}` | `{r.nominal_preload_mm:+.2f} mm` | `{r.wc_min_preload_mm:+.2f} mm` | `{r.mc_preload_cpk:.2f}` "
            f"| `{r.nominal_coil_bind_margin_mm:+.2f} mm` | `{r.rss_3sigma_min_coil_bind_margin_mm:+.2f} mm` "
            f"| `{r.wc_min_coil_bind_margin_mm:+.2f} mm` | `{r.mc_coil_bind_cpk:.2f}` | `{r.mc_prob_coil_bind * 100:.2f}%` "
            f"| `{r.nominal_pct_comp:.1f}% / {r.catalog_max_deflection_pct:.0f}%` | `{r.mc_prob_over_catalog * 100:.1f}%` |"
        )
    if sweep_rows:
        lines += [
            "",
            "### `SPR_SEAT_Z` Sensitivity Sweep (9584K32 Red Heavy-Duty vs 9573K32 Blue)",
            "",
            "| `ΔSPR_SEAT_Z` | `SPR_SEAT_Z` | Blue WC Preload | Red WC Coil-Bind | Red RSS-3σ Bind | Red Bind Cpk | Red P(Bind) | Red Nom % (`≤30%`) | Red P(Over 30%) |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in sweep_rows:
            b = row["results"]["9573K32"]
            rd = row["results"]["9584K32"]
            lines.append(
                f"| `{row['delta_mm']:+.1f} mm` | `{row['spr_seat_z_mm']:.2f} mm` | `{b['wc_min_preload_mm']:+.2f} mm` "
                f"| `{rd['wc_min_coil_bind_margin_mm']:+.2f} mm` | `{rd['rss_3sigma_min_coil_bind_margin_mm']:+.2f} mm` "
                f"| `{rd['mc_coil_bind_cpk']:.2f}` | `{rd['mc_prob_coil_bind'] * 100:.3f}%` "
                f"| `{rd['nominal_pct_comp']:.2f}%` | `{rd['mc_prob_over_catalog'] * 100:.2f}%` |"
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Return-spring preload & coil-bind tolerance stack-up.")
    parser.add_argument("--samples", type=int, default=20_000, help="Monte Carlo sample count.")
    parser.add_argument("--sweep", action="store_true", help="Include SPR_SEAT_Z sensitivity sweep.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown.")
    args = parser.parse_args(argv)

    res = evaluate_all_bom_springs(n_samples=args.samples)
    sweep = sweep_spr_seat_z(n_samples=args.samples) if args.sweep else None
    if args.json:
        payload: dict[str, object] = {"nominal": {k: v.to_dict() for k, v in res.items()}}
        if sweep is not None:
            payload["sweep"] = sweep
        print(json.dumps(payload, indent=2))
    else:
        print(format_markdown_report(res, sweep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
