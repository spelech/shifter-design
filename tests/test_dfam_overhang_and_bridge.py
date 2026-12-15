"""Real-STL DfAM guardrails for bed adhesion, floating islands, overhangs, and bridge spans."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pytest
import trimesh

from cad.b123d.manifest import PRINTED_STL_NAMES
from cad.dfam_overhang_audit import (
    DEFAULT_STL_DIR,
    MK35S_MAX_BRIDGE_MM,
    PRINT_SPECS,
    audit_stl,
    main,
)


@dataclass(frozen=True)
class PartDfamBudget:
    """Tight regression guardrails per printable STL (with documented intentional allowances)."""

    min_bed_area_mm2: float
    max_overhang_area_mm2: float
    max_overhang_island_mm2: float
    max_bridge_span_mm: float
    max_cantilever_reach_mm: float
    allowance_reason: str


# Measured baseline + ~10-15% regression margin; intentional features documented explicitly.
PART_BUDGETS: dict[str, PartDfamBudget] = {
    "base_core.stl": PartDfamBudget(
        8000.0, 290.0, 30.0, 4.0, 2.5,
        "Stepped Prusa counterbore bridges (<= 2.4 mm) & internal nut pockets",
    ),
    "base_core_rear.stl": PartDfamBudget(
        2900.0, 250.0, 45.0, 4.5, 5.5,
        "Stepped counterbores + 5.0 mm modular lap-joint ledge at Z=6.1 mm",
    ),
    "base_core_center.stl": PartDfamBudget(
        1700.0, 50.0, 8.0, 4.0, 1.0,
        "Stepped M3/M8 counterbore bridges (<= 2.4 mm)",
    ),
    "base_core_front.stl": PartDfamBudget(
        3300.0, 200.0, 45.0, 4.5, 5.5,
        "Stepped counterbores + 5.0 mm modular lap-joint ledge at Z=6.1 mm",
    ),
    "base_electronics.stl": PartDfamBudget(
        2600.0, 235.0, 35.0, 4.0, 3.0,
        "Stepped counterbores + 2.5 mm Pico/hinge ledge at Z=31.5 mm",
    ),
    "switch_cartridge_front.stl": PartDfamBudget(
        240.0, 75.0, 42.0, 8.0, 0.5,
        "7.0 mm unsupported bridge over V-15G5 microswitch mounting pocket",
    ),
    "switch_cartridge_rear.stl": PartDfamBudget(
        240.0, 75.0, 42.0, 8.0, 0.5,
        "7.0 mm unsupported bridge over V-15G5 microswitch mounting pocket",
    ),
    "detent_insert.stl": PartDfamBudget(
        480.0, 520.0, 260.0, 25.0, 0.5,
        "Side mounting flanges printed with buildplate snug supports (shifter_mk35s_bundle.ini)",
    ),
    "lever_core.stl": PartDfamBudget(
        2400.0, 1050.0, 240.0, 12.0, 9.0,
        "-X cheek on bed (--rotate-y -90) with organic buildplate supports & dont_support_bridges=1",
    ),
    "case_rear.stl": PartDfamBudget(
        3400.0, 390.0, 155.0, 4.5, 2.5,
        "Flipped 180 deg onto flat roof (0 supports); internal fastener ledges & fillets",
    ),
    "case_front.stl": PartDfamBudget(
        4400.0, 1650.0, 1300.0, 4.0, 2.5,
        "Flipped 180 deg onto flat roof (0 supports); sloped fastback shell walls",
    ),
    "knob.stl": PartDfamBudget(
        240.0, 570.0, 170.0, 5.5, 0.5,
        "Upright with 5 mm outer brim; internal 19 mm switch bore & NPT socket step",
    ),
    "knob_24mm_arcade.stl": PartDfamBudget(
        240.0, 155.0, 95.0, 4.0, 0.5,
        "Upright with 5 mm outer brim; internal 24 mm arcade button bore & NPT socket step",
    ),
    "tpu_stop_caps_95a.stl": PartDfamBudget(
        290.0, 55.0, 28.0, 1.0, 0.5,
        "2-body 95A TPU stop cap pair; minor chamfer transitions only",
    ),
    "tpu_spring_shims_85a.stl": PartDfamBudget(
        380.0, 1.0, 1.0, 0.5, 0.5,
        "2-body 85A TPU flat spring shim pair; zero overhangs or bridges",
    ),
}


def test_manifest_specs_and_budgets_cover_all_15_printed_stls() -> None:
    expected = set(PRINTED_STL_NAMES)
    assert len(expected) == 15
    assert set(PRINT_SPECS) == expected
    assert set(PART_BUDGETS) == expected


@pytest.mark.parametrize("stl_name", PRINTED_STL_NAMES)
def test_printable_stl_passes_dfam_overhang_bridge_and_adhesion_guardrails(stl_name: str) -> None:
    stl_path = DEFAULT_STL_DIR / stl_name
    assert stl_path.exists(), f"Missing printable STL: {stl_path}"

    audit = audit_stl(stl_path)
    budget = PART_BUDGETS[stl_name]

    # 1. Print-bed contact & zero floating islands
    assert audit.bed_contact_area_mm2 >= budget.min_bed_area_mm2, (
        f"{stl_name}: bed contact {audit.bed_contact_area_mm2:.1f} mm^2 < {budget.min_bed_area_mm2:.1f} mm^2"
    )
    assert audit.bed_footprint_ratio >= 0.18, (
        f"{stl_name}: low bed footprint ratio {audit.bed_footprint_ratio:.3f} (< 0.18)"
    )
    assert len(audit.floating_islands) == 0, (
        f"{stl_name}: detected floating islands: {audit.floating_islands}"
    )
    floating_ceilings = [c for c in audit.ceilings if c.kind == "floating_ceiling"]
    assert not floating_ceilings, f"{stl_name}: unsupported floating ceilings: {floating_ceilings}"

    # 2. Overhang budget
    assert audit.overhang_area_mm2 <= budget.max_overhang_area_mm2, (
        f"{stl_name}: overhang area {audit.overhang_area_mm2:.1f} mm^2 > {budget.max_overhang_area_mm2:.1f} mm^2 "
        f"({budget.allowance_reason})"
    )
    assert audit.largest_overhang_island_mm2 <= budget.max_overhang_island_mm2, (
        f"{stl_name}: largest overhang island {audit.largest_overhang_island_mm2:.1f} mm^2 > "
        f"{budget.max_overhang_island_mm2:.1f} mm^2 ({budget.allowance_reason})"
    )

    # 3. Bridge span & cantilever reach against MK3.5S capability + regression ceiling
    mat_cap = MK35S_MAX_BRIDGE_MM[audit.material]
    assert audit.max_bridge_span_mm <= mat_cap, (
        f"{stl_name}: max bridge {audit.max_bridge_span_mm:.1f} mm exceeds MK3.5S {audit.material} limit {mat_cap:.1f} mm"
    )
    assert audit.max_bridge_span_mm <= budget.max_bridge_span_mm, (
        f"{stl_name}: max bridge {audit.max_bridge_span_mm:.1f} mm > {budget.max_bridge_span_mm:.1f} mm "
        f"({budget.allowance_reason})"
    )
    assert audit.max_cantilever_reach_mm <= budget.max_cantilever_reach_mm, (
        f"{stl_name}: max cantilever {audit.max_cantilever_reach_mm:.1f} mm > {budget.max_cantilever_reach_mm:.1f} mm "
        f"({budget.allowance_reason})"
    )


def _export_box_union(boxes: list[tuple[tuple[float, float, float], tuple[float, float, float]]], path: Path) -> Path:
    """Create a watertight synthetic STL from a list of (extents, center) boxes."""
    meshes = []
    for ext, ctr in boxes:
        b = trimesh.creation.box(extents=ext)
        b.apply_translation(ctr)
        meshes.append(b)
    combined = trimesh.util.concatenate(meshes) if len(meshes) > 1 else meshes[0]
    combined.export(path)
    return path


def test_negative_disconnected_floating_body_is_caught(tmp_path: Path) -> None:
    stl = _export_box_union(
        [
            ((20.0, 20.0, 6.0), (0.0, 0.0, 3.0)),   # Base resting on Z=0
            ((8.0, 8.0, 6.0), (0.0, 0.0, 15.0)),    # Floating cube at Z=12..18
        ],
        tmp_path / "floating_body.stl",
    )
    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert audit.component_count == 2
    assert any(fi.kind == "disconnected_body" and fi.z_mm >= 11.5 for fi in audit.floating_islands)


def test_negative_connected_midair_hanging_stalactite_is_caught(tmp_path: Path) -> None:
    # Single solid: pillar (X=0..8, Z=0..20) + top bar (X=0..28, Z=16..20) + hanging post (X=22..28, Z=8..16)
    pillar = trimesh.creation.box(extents=(8.0, 10.0, 20.0))
    pillar.apply_translation((4.0, 0.0, 10.0))
    top_bar = trimesh.creation.box(extents=(28.0, 10.0, 4.0))
    top_bar.apply_translation((14.0, 0.0, 18.0))
    stalactite = trimesh.creation.box(extents=(6.0, 6.0, 10.0))
    stalactite.apply_translation((25.0, 0.0, 13.0))
    solid = trimesh.boolean.union([pillar, top_bar, stalactite], engine="manifold")
    stl = tmp_path / "hanging_stalactite.stl"
    solid.export(stl)

    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert audit.component_count == 1
    assert any(fi.kind == "midair_slice" and 7.5 <= fi.z_mm <= 9.5 for fi in audit.floating_islands)


def test_negative_excessive_bridge_and_overhang_is_caught(tmp_path: Path) -> None:
    # Two pillars separated by a 34 mm clear gap, spanned by a 44 mm roof at Z=12..16
    left = trimesh.creation.box(extents=(5.0, 12.0, 12.0))
    left.apply_translation((-19.5, 0.0, 6.0))
    right = trimesh.creation.box(extents=(5.0, 12.0, 12.0))
    right.apply_translation((19.5, 0.0, 6.0))
    roof = trimesh.creation.box(extents=(44.0, 12.0, 4.0))
    roof.apply_translation((0.0, 0.0, 14.0))
    solid = trimesh.boolean.union([left, right, roof], engine="manifold")
    stl = tmp_path / "excessive_bridge.stl"
    solid.export(stl)

    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert len(audit.floating_islands) == 0
    assert audit.max_overhang_deg >= 89.0
    assert audit.overhang_area_mm2 >= 390.0
    assert audit.bridge_count >= 1
    assert audit.max_bridge_span_mm > MK35S_MAX_BRIDGE_MM["CF-PLA"]
    assert audit.max_bridge_span_mm >= 32.0


def test_negative_long_unsupported_cantilever_is_caught(tmp_path: Path) -> None:
    # L-shaped cantilever: 6 mm pillar (X=0..6, Z=0..12) + 20 mm unsupported overhang shelf (X=0..26, Z=12..16)
    pillar = trimesh.creation.box(extents=(6.0, 12.0, 12.0))
    pillar.apply_translation((3.0, 0.0, 6.0))
    shelf = trimesh.creation.box(extents=(26.0, 12.0, 4.0))
    shelf.apply_translation((13.0, 0.0, 14.0))
    solid = trimesh.boolean.union([pillar, shelf], engine="manifold")
    stl = tmp_path / "long_cantilever.stl"
    solid.export(stl)

    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert audit.cantilever_count >= 1
    assert audit.max_cantilever_reach_mm >= 19.0


def test_cli_markdown_and_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--only", "tpu_spring_shims_85a"]) == 0
    md = capsys.readouterr().out
    assert "tpu_spring_shims_85a.stl" in md
    assert "| STL |" in md

    assert main(["--only", "tpu_spring_shims_85a", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 1
    assert payload[0]["stl_name"] == "tpu_spring_shims_85a.stl"
