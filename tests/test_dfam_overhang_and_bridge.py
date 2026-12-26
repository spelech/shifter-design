"""Dynamic Real-STL DfAM guardrails: floating holes, steep overhangs, +0.35 mm bridge sag, and PrusaSlicer CLI."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import manifold3d as m3d
import numpy as np
import pytest
import trimesh

from cad.b123d.manifest import PART_TARGETS, PRINTED_STL_NAMES
from cad.dfam_overhang_audit import (
    DEFAULT_STL_DIR,
    MK35S_MAX_BRIDGE_MM,
    PRINT_SPECS,
    _cluster_faces,
    audit_stl,
    main,
    orient_for_print_bed,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
OTS_STL_DIR = REPO_ROOT / "cad" / "ots_stl"
SLICER_RESOLVED_DIR = REPO_ROOT / "cad" / "slicer" / "mk35s" / "resolved"


def _slicer_profile_for_stl(stl_name: str) -> str:
    if stl_name.startswith("case_"):
        return "clamshell_cf_pla.ini"
    if stl_name.startswith("knob"):
        return "knob_cf_pla.ini"
    if stl_name == "lever_core.stl":
        return "lever_detent_cf_pla.ini"
    if stl_name == "detent_insert.stl":
        return "detent_insert_cf_pla.ini"
    if stl_name == "pico_keeper.stl":
        return "modular_base_petg_plus.ini"
    return "modular_base_cf_pla.ini"


def _print_to_cad_matrix(raw_mesh: trimesh.Trimesh, orientation: str) -> np.ndarray:
    """Exact 4x4 transform mapping oriented print-bed coordinates back to CAD coordinates."""
    if orientation == "rot_y_neg90":
        rot = trimesh.transformations.rotation_matrix(-math.pi / 2.0, [0.0, 1.0, 0.0])
    elif orientation == "rot_y_pos90":
        rot = trimesh.transformations.rotation_matrix(+math.pi / 2.0, [0.0, 1.0, 0.0])
    elif orientation == "rot_x_pos90":
        rot = trimesh.transformations.rotation_matrix(+math.pi / 2.0, [1.0, 0.0, 0.0])
    elif orientation == "flip_x_180":
        rot = trimesh.transformations.rotation_matrix(math.pi, [1.0, 0.0, 0.0])
    else:
        rot = np.eye(4)
    m_rot = raw_mesh.copy()
    m_rot.apply_transform(rot)
    tz = trimesh.transformations.translation_matrix([0.0, 0.0, -float(m_rot.bounds[0][2])])
    return np.linalg.inv(tz @ rot)


def _extrude_ceiling_droop_manifold(
    oriented_mesh: trimesh.Trimesh,
    to_cad: np.ndarray,
    asm_z_offset: float,
    sag_mm: float = 0.35,
    min_island_mm2: float = 10.0,
) -> m3d.Manifold | None:
    """Extrude every unsupported horizontal ceiling (nz < -0.95, z > 0.40 mm) downward by `sag_mm`."""
    normals = oriented_mesh.face_normals
    tris = oriented_mesh.triangles
    areas = oriented_mesh.area_faces
    z_cent = tris[:, :, 2].mean(axis=1)
    ceil_idx = np.where((normals[:, 2] < -0.95) & (z_cent > 0.40))[0]
    if len(ceil_idx) == 0:
        return None

    islands = _cluster_faces(oriented_mesh, ceil_idx)
    prisms: list[m3d.Manifold] = []
    for fids in islands.values():
        if float(areas[fids].sum()) < min_island_mm2:
            continue
        for fi in fids:
            top_pts = tris[fi]
            bot_pts = top_pts.copy()
            bot_pts[:, 2] -= sag_mm
            pts_p = np.vstack([top_pts, bot_pts])
            pts_h = np.hstack([pts_p, np.ones((6, 1))])
            pts_cad = (pts_h @ to_cad.T)[:, :3]
            pts_cad[:, 2] += asm_z_offset
            # Ensure positive outward volume orientation for triangular prism
            e1 = pts_cad[1] - pts_cad[0]
            e2 = pts_cad[2] - pts_cad[0]
            ez = pts_cad[3] - pts_cad[0]
            if float(np.dot(np.cross(e1, e2), ez)) > 0:
                faces = np.array(
                    [[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]],
                    dtype=np.uint32,
                )
            else:
                faces = np.array(
                    [[0, 1, 2], [3, 5, 4], [0, 4, 1], [0, 3, 4], [1, 5, 2], [1, 4, 5], [2, 3, 0], [2, 5, 3]],
                    dtype=np.uint32,
                )
            prisms.append(m3d.Manifold(m3d.Mesh(np.ascontiguousarray(pts_cad, dtype=np.float32), faces)))
    if not prisms:
        return None
    acc = prisms[0]
    for p in prisms[1:]:
        acc = acc + p
    return acc


def test_manifest_specs_cover_all_11_printed_stls() -> None:
    """All 13 printable rigid STLs in manifest.py must have DfAM print specs."""
    expected = set(PRINTED_STL_NAMES)
    assert len(expected) == 13
    assert set(PRINT_SPECS) == expected


@pytest.mark.parametrize("stl_name", PRINTED_STL_NAMES)
def test_printable_stl_passes_dynamic_dfam_overhang_and_ceiling_guardrails(stl_name: str) -> None:
    """Universal physical printability guardrails (zero per-part overhang debt allowances)."""
    stl_path = DEFAULT_STL_DIR / stl_name
    assert stl_path.exists(), f"Missing printable STL: {stl_path}"

    audit = audit_stl(stl_path)
    min_bed_area = 60.0 if stl_name == "pico_keeper.stl" else 200.0
    assert audit.bed_contact_area_mm2 >= min_bed_area, f"{stl_name}: low bed contact {audit.bed_contact_area_mm2:.1f} mm^2"
    assert audit.bed_footprint_ratio >= 0.18, f"{stl_name}: low bed footprint ratio {audit.bed_footprint_ratio:.3f}"
    assert len(audit.floating_islands) == 0, f"{stl_name}: floating islands: {audit.floating_islands}"

    floating_ceilings = [c for c in audit.ceilings if c.kind == "floating_ceiling"]
    assert not floating_ceilings, f"{stl_name}: unsupported floating ceilings: {floating_ceilings}"

    mat_cap = MK35S_MAX_BRIDGE_MM[audit.material]
    assert audit.max_bridge_span_mm <= mat_cap, (
        f"{stl_name}: bridge span {audit.max_bridge_span_mm:.1f} mm > MK3.5S {mat_cap:.1f} mm"
    )

    if not audit.uses_supports:
        # 1. Support-free parts must NEVER have un-stepped interior bore loops piercing flat ceilings
        pierced = [c for c in audit.ceilings if c.kind == "pierced_ceiling"]
        assert not pierced, (
            f"{stl_name} (0-support): flat ceiling(s) pierced by floating interior hole loop "
            f"(causes PrusaSlicer 'Floating bridge anchors'; use 2-stage sequential stepped bridge or 45-deg cone): {pierced}"
        )
        # 2. Support-free parts must NEVER have large >60-deg sloped shell overhangs (causes 'Collapsing overhang')
        assert audit.largest_steep_sloped_island_mm2 <= 65.0, (
            f"{stl_name} (0-support): steep >60-deg sloped overhang island "
            f"{audit.largest_steep_sloped_island_mm2:.1f} mm^2 > 65.0 mm^2 (causes 'Collapsing overhang')"
        )
        # 3. Universal support-free bridge & cantilever limits
        assert audit.max_bridge_span_mm <= 16.0, f"{stl_name}: support-free bridge {audit.max_bridge_span_mm:.1f} mm > 16.0 mm"
        assert audit.max_cantilever_reach_mm <= 6.5, (
            f"{stl_name}: support-free cantilever {audit.max_cantilever_reach_mm:.1f} mm > 6.5 mm"
        )


def test_zero_support_parts_have_zero_bridge_sag_mating_interference() -> None:
    """Extruding every 0-support horizontal ceiling downward by 0.35 mm FDM droop must hit 0 mating parts/hardware."""
    loaded: dict[str, m3d.Manifold] = {}
    specs_by_name = {s.name: s for s in PART_TARGETS}
    for s in PART_TARGETS:
        if s.name in {"ots_return_springs", "ots_sloop_wires"}:
            continue  # skip procedural animated meshes
        p = (DEFAULT_STL_DIR if s.is_printed else OTS_STL_DIR) / f"{s.name}.stl"
        if not p.exists():
            continue
        tm = trimesh.load(p, force="mesh")
        verts = np.ascontiguousarray(tm.vertices, dtype=np.float32)
        verts[:, 2] += float(s.asm_z_offset)
        loaded[s.name] = m3d.Manifold(m3d.Mesh(verts, np.ascontiguousarray(tm.faces, dtype=np.uint32)))

    sag_hits: list[str] = []
    for stl_name, pspec in PRINT_SPECS.items():
        part_name = stl_name[:-4]
        if pspec.uses_supports:
            continue
        raw_tm = trimesh.load(DEFAULT_STL_DIR / stl_name, force="mesh")
        oriented = orient_for_print_bed(raw_tm, pspec.orientation)
        to_cad = _print_to_cad_matrix(raw_tm, pspec.orientation)
        droop_m = _extrude_ceiling_droop_manifold(
            oriented, to_cad, asm_z_offset=specs_by_name[part_name].asm_z_offset, sag_mm=0.35
        )
        if droop_m is None:
            continue
        dbb = droop_m.bounding_box()
        for other_name, other_m in loaded.items():
            if other_name == part_name:
                continue
            # Alternate knob variants do not coexist simultaneously
            if {part_name, other_name} == {"knob", "knob_24mm_arcade"}:
                continue
            if part_name == "knob" and other_name == "ots_top_button":
                continue  # ots_top_button models the 24mm illuminated arcade switch for knob_24mm_arcade.stl
            obb = other_m.bounding_box()
            if dbb[3] < obb[0] or obb[3] < dbb[0] or dbb[4] < obb[1] or obb[4] < dbb[1] or dbb[5] < obb[2] or obb[5] < dbb[2]:
                continue
            vol = float((droop_m ^ other_m).volume())
            if vol > 0.15:
                ibb = (droop_m ^ other_m).bounding_box()
                sag_hits.append(
                    f"{part_name} (+0.35mm ceiling sag) x {other_name}: {vol:.2f} mm^3 "
                    f"@ Z=[{ibb[2]:.2f}..{ibb[5]:.2f}]"
                )

    assert not sag_hits, "0.35 mm FDM ceiling bridge-sag interference into mating parts/hardware:\n  " + "\n  ".join(sag_hits)


def test_headless_prusaslicer_zero_print_stability_warnings(tmp_path: Path) -> None:
    """Slice all 11 oriented printable STLs via real PrusaSlicer CLI and forbid print stability warnings."""
    native_cli = shutil.which("prusa-slicer")
    has_docker_cli = False
    if native_cli is None and shutil.which("docker") is not None:
        probe = subprocess.run(
            ["docker", "image", "inspect", "prusa-connect-local:0.1.0-beta.3"],
            capture_output=True,
            check=False,
        )
        has_docker_cli = probe.returncode == 0
    if native_cli is None and not has_docker_cli:
        pytest.skip("Neither native prusa-slicer nor prusa-connect-local:0.1.0-beta.3 image available")

    for stl_name, spec in PRINT_SPECS.items():
        oriented = orient_for_print_bed(trimesh.load(DEFAULT_STL_DIR / stl_name, force="mesh"), spec.orientation)
        oriented.export(tmp_path / stl_name)

    bad_tokens = (
        "Floating bridge anchors",
        "Collapsing overhang",
        "Loose extrusions",
        "Long bridging extrusions",
        "Low bed adhesion",
        "Detected print stability issues",
    )
    failures: list[str] = []

    if native_cli is not None:
        for stl_name in PRINTED_STL_NAMES:
            ini = SLICER_RESOLVED_DIR / _slicer_profile_for_stl(stl_name)
            res = subprocess.run(
                [native_cli, "--export-gcode", "--binary-gcode=0", "--load", str(ini), "--output", str(tmp_path / f"{stl_name}.gcode"), str(tmp_path / stl_name)],
                capture_output=True, text=True, check=False,
            )
            out = res.stdout + "\n" + res.stderr
            hits = [tok for tok in bad_tokens if tok in out]
            if res.returncode != 0 or hits:
                failures.append(f"{stl_name} ({ini.name}): rc={res.returncode} warnings={hits}")
    else:
        script_lines = ["set -e"]
        for stl_name in PRINTED_STL_NAMES:
            ini_name = _slicer_profile_for_stl(stl_name)
            script_lines.append(
                f'echo "=== {stl_name} ===" && prusa-slicer --export-gcode --binary-gcode=0 '
                f'--load "/work/cad/slicer/mk35s/resolved/{ini_name}" '
                f'--output "/oriented/{stl_name}.gcode" "/oriented/{stl_name}" 2>&1'
            )
        res = subprocess.run(
            [
                "docker", "run", "--rm", "-u", f"{os.getuid()}:{os.getgid()}",
                "-v", f"{REPO_ROOT}:/work:ro",
                "-v", f"{tmp_path}:/oriented",
                "--entrypoint", "sh", "prusa-connect-local:0.1.0-beta.3",
                "-c", "\n".join(script_lines),
            ],
            capture_output=True, text=True, check=False,
        )
        assert res.returncode == 0, f"PrusaSlicer container batch failed:\n{res.stdout}\n{res.stderr}"
        chunks = (res.stdout + "\n" + res.stderr).split("=== ")
        for chunk in chunks[1:]:
            stl_name = chunk.split(" ===", 1)[0].strip()
            hits = [tok for tok in bad_tokens if tok in chunk]
            if hits:
                failures.append(f"{stl_name} ({_slicer_profile_for_stl(stl_name)}): {hits}")

    assert not failures, "PrusaSlicer detected print stability issues:\n  " + "\n  ".join(failures)

    # Verify real sliced G-code extrusions of base_core and lever_core against OTS hardware & multi-wall backing
    from scripts.verify_sliced_gcode_fit import verify_base_core_sliced, verify_lever_core_sliced_flat_x

    verify_base_core_sliced(tmp_path / "base_core.stl.gcode")
    verify_lever_core_sliced_flat_x(tmp_path / "lever_core.stl.gcode")


def _export_box_union(boxes: list[tuple[tuple[float, float, float], tuple[float, float, float]]], path: Path) -> Path:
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
        [((20.0, 20.0, 6.0), (0.0, 0.0, 3.0)), ((8.0, 8.0, 6.0), (0.0, 0.0, 15.0))],
        tmp_path / "floating_body.stl",
    )
    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert audit.component_count == 2
    assert any(fi.kind == "disconnected_body" and fi.z_mm >= 11.5 for fi in audit.floating_islands)


def test_negative_connected_midair_hanging_stalactite_is_caught(tmp_path: Path) -> None:
    pillar = trimesh.creation.box(extents=(8.0, 10.0, 20.0)).apply_translation((4.0, 0.0, 10.0))
    top_bar = trimesh.creation.box(extents=(28.0, 10.0, 4.0)).apply_translation((14.0, 0.0, 18.0))
    stalactite = trimesh.creation.box(extents=(6.0, 6.0, 10.0)).apply_translation((25.0, 0.0, 13.0))
    stl = tmp_path / "hanging_stalactite.stl"
    trimesh.boolean.union([pillar, top_bar, stalactite], engine="manifold").export(stl)
    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert audit.component_count == 1
    assert any(fi.kind == "midair_slice" and 7.5 <= fi.z_mm <= 9.5 for fi in audit.floating_islands)


def test_negative_pierced_ceiling_floating_hole_is_caught(tmp_path: Path) -> None:
    outer = trimesh.creation.box(extents=(24.0, 24.0, 14.0)).apply_translation((0.0, 0.0, 7.0))
    cavity = trimesh.creation.box(extents=(16.0, 20.0, 10.0)).apply_translation((0.0, -3.0, 5.0))
    hole = trimesh.creation.cylinder(radius=4.5, height=20.0, sections=32).apply_translation((0.0, 0.0, 10.0))
    stl = tmp_path / "pierced_ceiling.stl"
    trimesh.boolean.difference([outer, cavity, hole], engine="manifold").export(stl)
    audit = audit_stl(stl, orientation="upright", material="CF-PLA", uses_supports=False)
    assert any(c.kind == "pierced_ceiling" for c in audit.ceilings)


def test_cli_markdown_and_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--only", "detent_insert"]) == 0
    assert "detent_insert.stl" in capsys.readouterr().out
    assert main(["--only", "detent_insert", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 1 and payload[0]["stl_name"] == "detent_insert.stl"
