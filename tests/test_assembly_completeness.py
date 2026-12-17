"""Reality checks: vendor STEP identity, 1-to-1 BOM-to-build123d completeness, and symmetric switch actuation."""
from __future__ import annotations

import hashlib
import math
import re
import struct
from pathlib import Path

import pytest

from cad.b123d import params as P
from cad.b123d.registry import _ots_builders

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = REPO_ROOT / "cad" / "vendor"
BOM_FILE = REPO_ROOT / "BOM.md"

# Every McMaster SKU in BOM.md -> the build123d OTS registry target(s) that model it.
BOM_SKU_TARGETS: dict[str, tuple[str, ...]] = {
    "5537T951": ("ots_pillars", "ots_bolts", "ots_tnuts"),
    "47065T259": ("ots_yoke", "ots_yoke_bolts", "ots_stop_bolts"),
    "9573K32": ("ots_return_springs",),
    "9584K32": ("ots_return_springs",),
    "7779K62": ("ots_switches",),
    "3408A87": ("ots_ball_plunger",),
    "4830K138": ("ots_stick",),
    "50785K142": ("ots_couplings",),
    "91259A617": ("ots_spring_pins",),
    "91259A591": ("ots_bolts",),
    "6338K453": ("ots_bearings",),
    "94846A213": ("ots_ball_plunger",),
    "98023A114": ("ots_detent_washers",),
    "95615A120": ("ots_yoke_bolts", "ots_stop_bolts", "ots_bolts"),
    "7820K11": ("ots_switches",),
    "7618K614": ("ots_wagos", "ots_bolts"),
    "5862K103": ("ots_case_magnets_rear", "ots_case_magnets_front"),
}

BENCH_ITEM_TARGETS: dict[str, tuple[str, ...]] = {
    "M3 SHCS + captive M3 hex nuts": ("ots_bolts", "ots_yoke_bolts", "ots_pico_screws", "ots_dovetail_bolts"),
    "Raspberry Pi Pico": ("ots_pico",),
    "22 AWG switch leads": ("ots_base_wires",),
    "22 AWG lighted-button harness": ("ots_wire_harness", "ots_sloop_wires"),
    "22 AWG Pico pigtails": ("ots_pico_pigtails",),
    "Momentary (lighted) pushbutton": ("ots_top_button",),
    "Micro-USB cable": ("ots_usb_cable",),
    "Sim-Lab 40x80 rig arm": ("ots_simlab",),
}


@pytest.mark.parametrize("step_path", sorted(VENDOR_DIR.glob("mcmaster_*.step")), ids=lambda p: p.name)
def test_vendor_step_product_matches_filename(step_path: Path) -> None:
    sku = step_path.stem.removeprefix("mcmaster_")
    text = step_path.read_text(encoding="latin-1", errors="ignore")
    m = re.search(r"PRODUCT\s*\(\s*'([^']*)'", text)
    assert m, f"No PRODUCT entity in {step_path.name}"
    assert m.group(1).strip().upper() == sku.upper(), (
        f"{step_path.name} contains PRODUCT '{m.group(1)}', not '{sku}' -- wrong vendor model saved under this name!"
    )


def test_1_to_1_bom_step_inventory_and_manifest_checksums() -> None:
    """Every McMaster SKU in BOM.md must have a verified STEP in vendor_manifest.yaml, and zero orphan STEPs may remain."""
    bom_skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", BOM_FILE.read_text()))
    manifest_txt = (VENDOR_DIR / "vendor_manifest.yaml").read_text(encoding="utf-8")
    manifest_skus = set(re.findall(r"^\s*-\s*sku:\s*([A-Z0-9]+)\s*$", manifest_txt, re.M))
    missing_from_manifest = bom_skus - manifest_skus
    assert not missing_from_manifest, f"BOM SKUs missing from vendor_manifest.yaml: {sorted(missing_from_manifest)}"

    step_entries = re.findall(
        r"step_file:\s*(cad/vendor/[A-Za-z0-9_.-]+\.step)\s*\n\s*size_bytes:\s*(\d+)\s*\n\s*sha256:\s*([0-9a-f]{64})",
        manifest_txt,
    )
    assert len(step_entries) == 18, f"Expected 18 STEP entries (17 McMaster + 1 Pico), found {len(step_entries)}"

    registered_files = set()
    for rel_path, sz_str, expected_sha in step_entries:
        p = REPO_ROOT / rel_path
        assert p.exists(), f"Manifest STEP file missing on disk: {rel_path}"
        raw = p.read_bytes()
        assert len(raw) == int(sz_str), f"Size mismatch on {rel_path}: {len(raw)} != {sz_str}"
        actual_sha = hashlib.sha256(raw).hexdigest()
        assert actual_sha == expected_sha, f"SHA-256 mismatch on {rel_path}: {actual_sha} != {expected_sha}"
        registered_files.add(p.name)

    actual_files = {p.name for p in VENDOR_DIR.glob("*.step")}
    orphans = actual_files - registered_files
    assert not orphans, f"Unregistered orphan .step files in cad/vendor/: {sorted(orphans)}"


def test_every_bom_part_is_modeled_in_build123d_registry() -> None:
    bom = BOM_FILE.read_text()
    skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", bom))
    assert skus, "Could not parse any McMaster part numbers from BOM.md"
    unmapped = skus - BOM_SKU_TARGETS.keys()
    assert not unmapped, f"BOM.md lists SKUs with no modeled assembly component: {sorted(unmapped)}"

    registered_ots = _ots_builders()
    missing = [
        f"{item}: target {target!r} missing from cad.b123d.registry"
        for item, targets in {**BOM_SKU_TARGETS, **BENCH_ITEM_TARGETS}.items()
        for target in targets
        if target not in registered_ots
    ]
    assert not missing, "Unmodeled BOM components:\n  " + "\n  ".join(missing)


def test_every_registry_ots_part_is_in_motion_simulator() -> None:
    """Every OTS part/fastener in registry.py must appear in MESH_SPECS (unless split or animated in WebGL)."""
    from cad.build_motion_simulator import MESH_SPECS

    sim_reg_names = {spec.target_name for spec in MESH_SPECS}
    # Only parts that are split into sub-meshes or procedurally animated in WebGL are excluded.
    dynamic_or_split_aliases = {
        "ots_ball_plunger",   # split into ots_plunger_body + ots_plunger_ball
        "ots_top_button",     # split into ots_btn_bezel + ots_btn_cap
        "ots_return_springs", # procedurally animated helical coils in sim_render_loop.js
        "ots_sloop_wires",    # procedurally animated Bezier flex loop in sim_render_loop.js
    }
    missing = sorted(set(_ots_builders().keys()) - sim_reg_names - dynamic_or_split_aliases)
    assert not missing, (
        "OTS hardware/fasteners registered in cad.b123d.registry are missing from "
        f"cad.build_motion_simulator.MESH_SPECS: {missing}"
    )


def test_simulator_vendor_parts_match_step_geometry() -> None:
    """Anti-mock guardrail: split plunger and clamshell magnets must match real vendor .STEP B-Rep volumes."""
    from cad.b123d.vendor import load_vendor_step
    from cad.b123d.vendor_aux import vendor_plunger_ball, vendor_plunger_body
    from cad.b123d.registry import build_named_shape

    plunger_step_vol = load_vendor_step("mcmaster_3408A125.step").volume
    nut_step_vol = load_vendor_step("mcmaster_94846A213.step").volume
    split_plunger_vol = vendor_plunger_body().volume + vendor_plunger_ball().volume
    assert abs(split_plunger_vol - (plunger_step_vol + nut_step_vol)) < 0.5, (
        f"Split simulator plunger volume ({split_plunger_vol:.2f} mm^3) drifted from real "
        f"3408A125.step + 94846A213.step ({plunger_step_vol + nut_step_vol:.2f} mm^3) — mock detected?"
    )

    mag_step_vol = load_vendor_step("mcmaster_5862K103.step").volume
    for target in ("ots_case_magnets_rear", "ots_case_magnets_front"):
        actual_vol = build_named_shape(target).volume
        assert abs(actual_vol - 4.0 * mag_step_vol) < 0.5, (
            f"{target} volume ({actual_vol:.2f} mm^3) != 4x 5862K103.step ({4.0 * mag_step_vol:.2f} mm^3)"
        )


def test_assembly_md_accounts_for_every_bom_sku_and_printed_part() -> None:
    """Every BOM SKU and every active printed STL must be explicitly accounted for in ASSEMBLY.md with live assets."""
    from cad.b123d.manifest import PRINTED_STL_NAMES

    asm_text = (REPO_ROOT / "ASSEMBLY.md").read_text(encoding="utf-8")
    bom_skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", BOM_FILE.read_text(encoding="utf-8")))
    missing_skus = sorted(sku for sku in bom_skus if sku not in asm_text)
    assert not missing_skus, f"BOM.md SKUs not accounted for in ASSEMBLY.md: {missing_skus}"

    missing_stls = sorted(stl for stl in PRINTED_STL_NAMES if stl not in asm_text)
    assert not missing_stls, f"Printable STLs not accounted for in ASSEMBLY.md: {missing_stls}"

    assert "(BOM.md)" in asm_text, "ASSEMBLY.md must link directly to BOM.md in its step parts tables"
    for rel_img in re.findall(r"\((docs/assembly_assets/[^)]+)\)", asm_text):
        assert (REPO_ROOT / rel_img).exists(), f"ASSEMBLY.md references missing image: {rel_img}"


def _read_stl_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    data = path.read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    tris = []
    off = 84
    for _ in range(n):
        v = struct.unpack("<12fH", data[off : off + 50])
        tris.append(((v[3], v[4], v[5]), (v[6], v[7], v[8]), (v[9], v[10], v[11])))
        off += 50
    return tris


def _min_z_at_xy(tris: list[tuple[tuple[float, float, float], ...]], px: float, py: float, z_max: float = 55.0) -> float | None:
    best: float | None = None
    for (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) in tris:
        if min(z0, z1, z2) > z_max:
            continue
        if px < min(x0, x1, x2) - 1e-6 or px > max(x0, x1, x2) + 1e-6:
            continue
        if py < min(y0, y1, y2) - 1e-6 or py > max(y0, y1, y2) + 1e-6:
            continue
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-9:
            continue
        a = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / denom
        b = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / denom
        c = 1.0 - a - b
        if a >= -1e-6 and b >= -1e-6 and c >= -1e-6:
            z = a * z0 + b * z1 + c * z2
            if z < z_max and (best is None or z < best):
                best = z
    return best


def test_lever_striker_pads_engage_switch_rollers_symmetrically() -> None:
    """Flat lever_core striker pads press straight down across both STEP-verified Omron 7779K62 rollers at +-13.4 deg."""
    stl = REPO_ROOT / "cad" / "stl" / "lever_core.stl"
    assert stl.exists(), f"Missing {stl}"
    tris = _read_stl_triangles(stl)
    pivot_z = P.PIVOT_Z
    sw_roller_x, sw_y, sw_roller_z_top = P.SW_ROLLER_X, P.SW_Y, P.SW_ROLLER_Z_TOP

    def rot_x(deg: float) -> list[tuple[tuple[float, float, float], ...]]:
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        return [
            tuple((x, y * c - (z - pivot_z) * s, pivot_z + y * s + (z - pivot_z) * c) for x, y, z in tri)
            for tri in tris
        ]

    tris0 = rot_x(0.0)
    for sy in (-1, 1):
        yc = sy * sw_y
        for dy in (-2.0, 0.0, 2.0):
            z = _min_z_at_xy(tris0, sw_roller_x, yc + dy)
            assert z is None or z > sw_roller_z_top + 0.8, f"Lever touches sy={sy} roller at neutral (Z={z:.2f})"

    deps: dict[int, float] = {}
    for sy, angle in ((1, -P.MAX_THROW_DEG), (-1, P.MAX_THROW_DEG)):
        rtris = rot_x(angle)
        yc = sy * sw_y
        sample_deps = []
        for dy in (-2.0, -1.0, 0.0, 1.0, 2.0):
            z = _min_z_at_xy(rtris, sw_roller_x, yc + dy)
            assert z is not None, f"Striker pad misses sy={sy} roller at dy={dy:+.1f} mm ({angle} deg)"
            dep = sw_roller_z_top - z
            assert 1.60 <= dep <= 2.30, f"sy={sy} roller depression {dep:.2f} mm at dy={dy:+.1f} outside 1.60..2.30 mm"
            sample_deps.append(dep)
        assert max(sample_deps) - min(sample_deps) <= 0.15, f"sy={sy} striker pad tilted across roller: {sample_deps}"
        deps[sy] = sum(sample_deps) / len(sample_deps)

        opp_yc = -sy * sw_y
        for dy in (-2.0, 0.0, 2.0):
            opp_z = _min_z_at_xy(rtris, sw_roller_x, opp_yc + dy)
            assert opp_z is None or opp_z > sw_roller_z_top + 1.0, f"Opposite roller touched at {angle} deg"

    assert abs(deps[1] - deps[-1]) <= 0.15, f"Asymmetric striker depression: +Y={deps[1]:.2f} vs -Y={deps[-1]:.2f}"
