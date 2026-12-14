"""Reality checks: vendor STEP identity, BOM-to-assembly completeness, and wire/cable routing clearance."""
from __future__ import annotations

import math
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

import pytest

from cad.openscad_cli import openscad_cmd, stl_volume_mm3

REPO_ROOT = Path(__file__).resolve().parent.parent
VENDOR_DIR = REPO_ROOT / "cad" / "vendor"
SCAD_FILE = REPO_ROOT / "cad" / "sequential_shifter.scad"
BOM_FILE = REPO_ROOT / "BOM.md"

# Every McMaster SKU in BOM.md -> the OpenSCAD module(s) that model it in the full assembly.
BOM_SKU_MODULES: dict[str, tuple[str, ...]] = {
    "5537T951": ("ots_pillars", "ots_bolts", "ots_tnuts"),
    "47065T259": ("ots_yoke", "ots_yoke_bolts", "ots_stop_bolts"),
    "9573K32": ("ots_return_springs",),
    "9584K32": ("ots_return_springs",),  # optional heavy springs share the 3/4" x 1.5" envelope
    "7779K62": ("ots_switches",),
    "3408A87": ("ots_ball_plunger",),
    "4830K138": ("ots_stick",),
    "50785K92": ("ots_couplings",),
    "91259A617": ("ots_spring_pins",),
    "91259A591": ("ots_bolts",),
    "6338K453": ("ots_bearings",),
    "94846A213": ("ots_ball_plunger",),
    "98023A114": ("ots_detent_washers",),
    "95615A120": ("ots_yoke_bolts", "ots_stop_bolts", "ots_bolts"),
    "7820K11": ("ots_switches",),  # flags are modeled inside ots_sw_base(), placed via ots_switches()
    "7618K614": ("ots_wagos", "ots_bolts"),
}

# Non-McMaster bench items from BOM.md section 3 -> modules.
BENCH_ITEM_MODULES: dict[str, tuple[str, ...]] = {
    "M3 SHCS + captive M3 hex nuts": ("ots_bolts", "ots_yoke_bolts", "ots_pico_screws"),
    "Raspberry Pi Pico": ("ots_pico",),
    "22 AWG switch leads": ("ots_base_wires",),
    "22 AWG lighted-button harness": ("ots_wire_harness", "ots_sloop_wires"),
    "22 AWG Pico pigtails": ("ots_pico_pigtails",),
    "Momentary (lighted) pushbutton": ("ots_top_button",),
    "Micro-USB cable": ("ots_usb_cable",),
    "Sim-Lab 40x80 rig arm": ("ots_simlab",),
}


def _module_body(src: str, name: str) -> str:
    start = src.index(f"module {name}(")
    depth, i = 0, src.index("{", start)
    for j in range(i, len(src)):
        depth += {"{": 1, "}": -1}.get(src[j], 0)
        if depth == 0:
            return src[i : j + 1]
    raise AssertionError(f"Unbalanced braces in module {name}")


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
    import hashlib

    bom_skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", BOM_FILE.read_text()))
    manifest_txt = (VENDOR_DIR / "vendor_manifest.yaml").read_text(encoding="utf-8")
    manifest_skus = set(re.findall(r"^\s*-\s*sku:\s*([A-Z0-9]+)\s*$", manifest_txt, re.M))
    missing_from_manifest = bom_skus - manifest_skus
    assert not missing_from_manifest, f"BOM SKUs missing from vendor_manifest.yaml: {sorted(missing_from_manifest)}"

    step_entries = re.findall(
        r"step_file:\s*(cad/vendor/[A-Za-z0-9_.-]+\.step)\s*\n\s*size_bytes:\s*(\d+)\s*\n\s*sha256:\s*([0-9a-f]{64})",
        manifest_txt,
    )
    assert len(step_entries) == 17, f"Expected 17 STEP entries (16 McMaster + 1 Pico), found {len(step_entries)}"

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


def test_every_bom_part_is_modeled_in_full_assembly() -> None:
    bom = BOM_FILE.read_text()
    skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", bom))
    assert skus, "Could not parse any McMaster part numbers from BOM.md"
    unmapped = skus - BOM_SKU_MODULES.keys()
    assert not unmapped, f"BOM.md lists SKUs with no modeled assembly component: {sorted(unmapped)}"

    src = SCAD_FILE.read_text()
    all_scad = src + "\n" + "\n".join(p.read_text() for p in sorted((SCAD_FILE.parent / "scad").glob("*.scad")))
    assembled = _module_body(src, "full_assembly") + _module_body(src, "moving_lever_group")
    missing = []
    for item, modules in {**BOM_SKU_MODULES, **BENCH_ITEM_MODULES}.items():
        for mod in modules:
            if f"module {mod}(" not in all_scad:
                missing.append(f"{item}: module {mod}() is not defined")
            elif not re.search(rf"\b{mod}\s*\(", assembled):
                missing.append(f"{item}: {mod}() is not placed in full_assembly()/moving_lever_group()")
    assert not missing, "Unmodeled BOM components:\n  " + "\n  ".join(missing)


def _scad_is_empty(body: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as td:
        src, stl = Path(td) / "probe.scad", Path(td) / "probe.stl"
        src.write_text(f"include <{SCAD_FILE}>\n{body}\n")
        res = subprocess.run(
            openscad_cmd("--export-format", "binstl", "-D", "$fn=20", "-D", 'part_select="none"', "-o", str(stl), str(src)),
            capture_output=True,
            text=True,
        )
        comb = res.stdout + res.stderr
        vol = stl_volume_mm3(stl)
        empty = ("Current top level object is empty" in comb) or (vol <= 0.01)
        return empty, f"vol={vol:.4f} mm^3\n" + comb[-600:]


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_button_harness_stays_inside_pipe_and_lever_conduit() -> None:
    empty, log = _scad_is_empty(
        "intersection() { ots_wire_harness(); union() { part_lever_core(); part_knob(); ots_couplings(); ots_stick();"
        " ots_top_button(0); ots_yoke(); ots_bearings(); ots_yoke_bolts(); ots_ball_plunger(0); } }"
    )
    assert empty, f"Lighted-button harness cuts through solid lever/knob/pipe material!\n{log}"


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_fixed_wiring_cables_and_pico_screws_clear_all_fixed_parts() -> None:
    # Note: ots_usb_cable() intentionally mates inside ots_pico()'s genuine STEP Micro-USB receptacle,
    # so we test ots_usb_cable() against all non-Pico hardware separately from the other wires/screws.
    empty_wires, log_wires = _scad_is_empty(
        "intersection() {\n"
        "  union() { ots_sloop_wires(0); ots_base_wires(); ots_pico_pigtails(); ots_pico_screws(); }\n"
        "  union() { part_base_core(); part_base_electronics(); part_switch_cartridge(1,false); part_switch_cartridge(-1,false);\n"
        "            part_detent_insert(); part_case_rear(); part_case_front(); ots_pillars(); ots_simlab(); ots_spring_pins();\n"
        "            ots_return_springs(0); ots_stop_bolts(); ots_bolts(); ots_wagos(); ots_pico(); }\n"
        "}"
    )
    assert empty_wires, f"Wires / M3 Pico keepers collide with fixed modular hardware!\n{log_wires}"

    empty_usb, log_usb = _scad_is_empty(
        "intersection() {\n"
        "  ots_usb_cable();\n"
        "  union() { part_base_core(); part_base_electronics(); part_switch_cartridge(1,false); part_switch_cartridge(-1,false);\n"
        "            part_detent_insert(); part_case_rear(); part_case_front(); ots_pillars(); ots_simlab(); ots_spring_pins();\n"
        "            ots_return_springs(0); ots_stop_bolts(); ots_bolts(); ots_wagos(); }\n"
        "}"
    )
    assert empty_usb, f"USB cable collides with fixed modular hardware!\n{log_usb}"


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_lever_spine_bolts_have_real_5_32_allen_driver_access() -> None:
    """Enforce real 5/32\" (3.97 mm) ball-end Allen driver access (<=17 deg, well inside 25 deg ball-end spec) to both Y=+-12.70 mm spine bolts."""
    empty, log = _scad_is_empty(
        "intersection() {\n"
        "  part_lever_core();\n"
        "  for (sy = [-1, 1]) hull() {\n"
        "    translate([0, sy * 12.70, 44.8]) sphere(d=3.97, $fn=20);\n"
        "    translate([0, sy * 22.60, 12.0]) sphere(d=3.97, $fn=20);\n"
        "  }\n"
        "}"
    )
    assert empty, f"5/32\" Allen driver is blocked from reaching the Y=+-12.70 mm spine bolts!\n{log}"


def _read_stl_triangles(path: Path) -> list[tuple[tuple[float, float, float], ...]]:
    data = path.read_bytes()
    if data[:5] == b"solid" and b"facet normal" in data[:500]:
        verts = []
        for line in data.decode("utf-8", errors="ignore").splitlines():
            s = line.strip()
            if s.startswith("vertex "):
                _, x, y, z = s.split()
                verts.append((float(x), float(y), float(z)))
        return [tuple(verts[i : i + 3]) for i in range(0, len(verts), 3)]
    n = struct.unpack("<I", data[80:84])[0]
    tris = []
    off = 84
    for _ in range(n):
        v = struct.unpack("<12fH", data[off : off + 50])
        tris.append(((v[3], v[4], v[5]), (v[6], v[7], v[8]), (v[9], v[10], v[11])))
        off += 50
    return tris


def _min_z_at_xy(tris: list[tuple[tuple[float, float, float], ...]], px: float, py: float, z_max: float = 55.0) -> float | None:
    """Exact vertical ray intersection: lowest mesh Z directly above/at (px, py) below z_max."""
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
    pivot_z = 60.0
    sw_roller_x, sw_y, sw_roller_z_top = -13.478, 63.40, 37.30

    def rot_x(deg: float) -> list[tuple[tuple[float, float, float], ...]]:
        rad = math.radians(deg)
        c, s = math.cos(rad), math.sin(rad)
        return [
            tuple((x, y * c - (z - pivot_z) * s, pivot_z + y * s + (z - pivot_z) * c) for x, y, z in tri)
            for tri in tris
        ]

    # 1. Neutral (0 deg): striker pads stay well above both free rollers
    tris0 = rot_x(0.0)
    for sy in (-1, 1):
        yc = sy * sw_y
        for dy in (-2.0, 0.0, 2.0):
            z = _min_z_at_xy(tris0, sw_roller_x, yc + dy)
            assert z is None or z > sw_roller_z_top + 0.8, f"Lever touches sy={sy} roller at neutral (Z={z:.2f})"

    # 2. Hard stop (+-13.4 deg): full-face vertical depression inside Omron PT<=1.6 / OT>=0.76 window (1.60..2.30 mm)
    deps: dict[int, float] = {}
    for sy, angle in ((1, -13.4), (-1, 13.4)):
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

        # Opposite switch must remain completely clear
        opp_yc = -sy * sw_y
        for dy in (-2.0, 0.0, 2.0):
            opp_z = _min_z_at_xy(rtris, sw_roller_x, opp_yc + dy)
            assert opp_z is None or opp_z > sw_roller_z_top + 1.0, f"Opposite roller touched at {angle} deg"

    assert abs(deps[1] - deps[-1]) <= 0.15, f"Asymmetric striker depression: +Y={deps[1]:.2f} vs -Y={deps[-1]:.2f}"


def _eval_scad_wire_paths() -> dict[str, list[list[list[float]]]]:
    """Evaluate live OpenSCAD 3D wire centerline functions directly via `openscad -o probe.echo`."""
    import json

    probe = (
        f"include <{SCAD_FILE}>\n"
        'echo("GROUP_HARNESS", wire_harness_paths());\n'
        'echo("GROUP_BASE", base_wire_paths());\n'
        'echo("GROUP_PIGTAILS", pico_pigtail_paths());\n'
        'for (a = [-13.40, -13.15, 0.0, 13.15, 13.40]) echo(str("GROUP_SLOOP_", a), sloop_wire_paths(a));\n'
    )
    with tempfile.TemporaryDirectory() as td:
        src, out = Path(td) / "wires.scad", Path(td) / "wires.echo"
        src.write_text(probe, encoding="utf-8")
        res = subprocess.run(
            openscad_cmd("-D", 'part_select="none"', "-o", str(out), str(src)),
            capture_output=True,
            text=True,
            check=True,
        )
        text = out.read_text(encoding="utf-8") if out.exists() else (res.stdout + res.stderr)

    groups: dict[str, list[list[list[float]]]] = {}
    for line in text.splitlines():
        m = re.match(r'^ECHO:\s*"([^"]+)",\s*(\[.*\])\s*$', line.strip())
        if m:
            groups[m.group(1)] = json.loads(m.group(2))
    return groups


def _curve_min_bend_radius(pts: list[list[float]]) -> tuple[float, list[float] | None]:
    """Exact 3-point discrete circumcircle radius R = a*b*c / (2 * |(p1-p0) x (p2-p1)|) along a 3D polyline."""
    r_min = float("inf")
    worst: list[float] | None = None
    for i in range(1, len(pts) - 1):
        x0, y0, z0 = pts[i - 1]
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[i + 1]
        ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
        vx, vy, vz = x2 - x1, y2 - y1, z2 - z1
        wx, wy, wz = x2 - x0, y2 - y0, z2 - z0
        a = math.sqrt(ux * ux + uy * uy + uz * uz)
        b = math.sqrt(vx * vx + vy * vy + vz * vz)
        c = math.sqrt(wx * wx + wy * wy + wz * wz)
        if a < 1e-5 or b < 1e-5:
            continue
        cx = uy * vz - uz * vy
        cy = uz * vx - ux * vz
        cz = ux * vy - uy * vx
        area2 = math.sqrt(cx * cx + cy * cy + cz * cz)
        if area2 < 1e-7:
            continue
        r = (a * b * c) / (2.0 * area2)
        if r < r_min:
            r_min = r
            worst = [round(x1, 2), round(y1, 2), round(z1, 2)]
    return r_min, worst


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_wire_harness_minimum_bend_radii_across_full_throw() -> None:
    """Every 22 AWG (1.65 mm OD) wire must obey minimum bend radius: >= 5.5 mm static (>3.3x OD), >= 8.25 mm dynamic (>5x OD)."""
    groups = _eval_scad_wire_paths()
    assert {"GROUP_HARNESS", "GROUP_BASE", "GROUP_PIGTAILS"} <= groups.keys()

    for gname in ("GROUP_HARNESS", "GROUP_BASE", "GROUP_PIGTAILS"):
        for idx, path in enumerate(groups[gname]):
            r_min, pt = _curve_min_bend_radius(path)
            assert r_min >= 5.50, f"Static wire {gname}[{idx}] violates 5.50 mm min bend radius: R={r_min:.2f} mm at {pt}"

    sloop_keys = [k for k in groups if k.startswith("GROUP_SLOOP_")]
    assert len(sloop_keys) == 5, f"Expected 5 dynamic S-loop poses, got {sloop_keys}"
    for gname in sorted(sloop_keys):
        for idx, path in enumerate(groups[gname][:4]):
            r_min, pt = _curve_min_bend_radius(path)
            assert r_min >= 8.25, f"Dynamic flexing wire {gname}[{idx}] violates 8.25 mm min bend radius: R={r_min:.2f} mm at {pt}"


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_no_chassis_or_switch_wiring_routed_in_case_sleeve() -> None:
    """100% of Pico, Wagos, pigtails, and switch wires stay on base_tray (Z <= 55 mm; lever S-loop <= 68 mm); case_sleeve is passive."""
    groups = _eval_scad_wire_paths()
    for gname, paths in groups.items():
        if gname == "GROUP_HARNESS":
            continue
        z_lim = 68.0 if gname.startswith("GROUP_SLOOP_") else 55.0
        for idx, path in enumerate(paths):
            z_max = max(p[2] for p in path)
            assert z_max <= z_lim, f"{gname}[{idx}] climbs toward case_sleeve roof (Z_max={z_max:.2f} mm > {z_lim:.1f} mm)!"

    empty, log = _scad_is_empty(
        "union() {\n"
        "  intersection() { union() { ots_wagos(); ots_pico(); } translate([-50, -100, 50.0]) cube([100, 260, 50]); }\n"
        "  intersection() { part_case_sleeve_snap(); translate([-24.5, -68.0, 30.0]) cube([59.0, (case_y_front - 5.0) + 68.0, 54.8]); }\n"
        "}"
    )
    assert empty, f"case_sleeve still contains internal electronics/wire brackets or elevated Pico/terminal strip!\n{log}"
