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
    "47065T259": ("ots_yoke", "ots_yoke_bolts"),
    "9573K32": ("ots_return_springs",),
    "9584K32": ("ots_return_springs",),
    "7779K62": ("ots_switches",),
    "3408A87": ("ots_ball_plunger",),
    "4830K138": ("ots_stick",),
    "50785K142": ("ots_couplings",),
    "91259A621": ("ots_spring_pins",),
    "91259A591": ("ots_bolts",),
    "6338K453": ("ots_bearings",),
    "94846A213": ("ots_ball_plunger",),
    "98023A114": ("ots_detent_washers",),
    "95615A120": ("ots_bolts",),
    "7820K11": ("ots_switches",),
    "7618K614": ("ots_wagos", "ots_bolts"),
    "5862K103": ("ots_case_magnets_rear", "ots_case_magnets_front"),
}

BENCH_ITEM_TARGETS: dict[str, tuple[str, ...]] = {
    "M3 SHCS + captive M3 hex nuts": ("ots_bolts", "ots_pico_screws", "ots_dovetail_bolts"),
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
    """Real-STEP hinge-rotation verification of VERT_TABS_UP YZ trailing-link cam, dwell invariance, arm/clip/flag & H1 clearances."""
    import build123d as bd
    import manifold3d as m3d
    import numpy as np
    import trimesh

    from cad.b123d.part_case import build_case_front, build_case_rear
    from cad.b123d.part_lever import build_lever_core
    from cad.b123d.vendor import load_vendor_step, switch_placement, vendor_switches

    stl = REPO_ROOT / "cad" / "stl" / "lever_core.stl"
    assert stl.exists(), f"Missing {stl}"
    tm_lc = trimesh.load(stl, force="mesh")
    pivot_z = P.PIVOT_Z
    r_rol = P.SW_ROLLER_D / 2.0
    sw_raw = load_vendor_step("mcmaster_7779K62.step")

    def _seg_dist(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
        ab = b - a
        t = np.clip(((p - a) * ab).sum(axis=1) / np.maximum((ab * ab).sum(axis=1), 1e-12), 0.0, 1.0)
        return float(np.sqrt(((a + ab * t[:, None] - p) ** 2).sum(axis=1)).min())

    def _inside(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> bool:
        y0, z0 = float(p[0]), float(p[1])
        za, zb = a[:, 1], b[:, 1]
        m = (za > z0) != (zb > z0)
        yi = a[m, 0] + (z0 - za[m]) * (b[m, 0] - a[m, 0]) / (zb[m] - za[m])
        return int((yi > y0).sum()) % 2 == 1

    # 1. Real-STEP hinge-rotation sweep on BOTH front (+Y) and rear (-Y) switches across roller X slices
    dwell_means: dict[int, float] = {}
    for sy in (1, -1):
        sw_sols = sw_raw.moved(switch_placement(float(sy))).solids()
        bb_rol, bb_h = sw_sols[3].bounding_box(), sw_sols[7].bounding_box()
        rc = (float(bb_rol.center().Y), float(bb_rol.center().Z))
        hc = (float(bb_h.center().Y), float(bb_h.center().Z))

        def _c_dep(alpha_deg: float, _sy: int = sy, _rc: tuple[float, float] = rc, _hc: tuple[float, float] = hc) -> np.ndarray:
            # +alpha_deg rotates trailing-link arm in the true plunger-depress direction into the switch body
            b = math.radians(_sy * alpha_deg)
            vy, vz = _rc[0] - _hc[0], _rc[1] - _hc[1]
            return np.array([_hc[0] + vy * math.cos(b) - vz * math.sin(b), _hc[1] + vy * math.sin(b) + vz * math.cos(b)])

        sec = tm_lc.section(plane_origin=[P.SW_X_CTR, 0.0, 0.0], plane_normal=[1.0, 0.0, 0.0])
        assert sec is not None, "lever_core YZ slice at SW_X_CTR is empty"
        segs = sec.vertices[sec.vertex_nodes]
        a0, b0 = segs[:, 0, 1:], segs[:, 1, 1:]

        def _pen_at(throw_deg: float, alpha_deg: float, _sy: int = sy, _a0: np.ndarray = a0, _b0: np.ndarray = b0) -> float:
            b = math.radians(-_sy * throw_deg)
            cr, sr = math.cos(b), math.sin(b)
            a = np.stack([_a0[:, 0] * cr - (_a0[:, 1] - pivot_z) * sr, pivot_z + _a0[:, 0] * sr + (_a0[:, 1] - pivot_z) * cr], axis=1)
            bb = np.stack([_b0[:, 0] * cr - (_b0[:, 1] - pivot_z) * sr, pivot_z + _b0[:, 0] * sr + (_b0[:, 1] - pivot_z) * cr], axis=1)
            p = _c_dep(alpha_deg)
            d = _seg_dist(p, a, bb)
            if _inside(p, a, bb):
                d = -d
            return r_rol - d

        # 1a. Zero contact across 0.0..6.5 deg (>= 0.25 mm clear of real STEP roller surface)
        for deg in (0.0, 3.0, 6.5):
            assert _pen_at(deg, 0.0) < -0.25, f"sy={sy} cam touches free roller at {deg} deg (pen={_pen_at(deg, 0.0):.3f})"

        # 1b. Non-jamming condition: d(pen)/d(alpha) < -0.10 mm/deg across full engagement (7.0..14.5 deg)
        for deg in (7.0, 7.5, 8.0, 9.0, 9.5, 10.0, 11.5, 13.4, 14.5):
            dpen = _pen_at(deg, 1.0) - _pen_at(deg, 0.0)
            assert dpen < -0.10, f"sy={sy} cam jams roller at {deg} deg: dpen/dalpha={dpen:+.3f} (must be < -0.10)"

        # 1c. Click threshold (datasheet plunger-axis Y travel >= 1.60 mm) reached by <= 10.0 deg
        esc_10 = next((k * 0.05 for k in range(0, 400) if _pen_at(10.0, k * 0.05) <= 0.0), None)
        assert esc_10 is not None
        dy_10 = sy * (float(_c_dep(esc_10)[0]) - rc[0])
        assert dy_10 >= 1.60, f"sy={sy} plunger-axis Y travel {dy_10:.3f} mm at 10.0 deg < 1.60 mm Omron max pretravel"

        # 1d. True hinge-arc dwell invariance across 10.5..14.5 deg: spread <= 0.05 mm, plunger-axis dY in 1.80..2.15 mm (OT margin)
        dwell_dys = []
        for k in range(21, 30):
            deg = k * 0.5
            esc = next((j * 0.05 for j in range(0, 400) if _pen_at(deg, j * 0.05) <= 0.0), None)
            assert esc is not None, f"sy={sy} roller cannot clear cam at {deg} deg"
            dy_travel = sy * (float(_c_dep(esc)[0]) - rc[0])
            assert 1.80 <= dy_travel <= 2.15, f"sy={sy} dwell plunger-axis dY {dy_travel:.3f} mm at {deg} deg outside 1.80..2.15 mm"
            dwell_dys.append(dy_travel)
        spread = max(dwell_dys) - min(dwell_dys)
        assert spread <= 0.05, f"sy={sy} true hinge-arc dwell spread {spread:.3f} mm > 0.05 mm ({dwell_dys})"
        dwell_means[sy] = sum(dwell_dys) / len(dwell_dys)

        # 1e. Opposite throw (-13.4 deg) leaves roller well clear
        assert _pen_at(-P.MAX_THROW_DEG, 0.0) < -5.0, f"sy={sy} opposite roller grazed at -13.4 deg"

    assert abs(dwell_means[1] - dwell_means[-1]) <= 0.05, f"Asymmetric dwell: +Y={dwell_means[1]:.3f} vs -Y={dwell_means[-1]:.3f}"

    # 2. Zero cam rub on roller clips (solid[4]/[5]) at +-13.4 deg, AND 0 roller-vs-base overlap across FULL press sweep (0..13.5 deg)!
    lc_m = m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(tm_lc.vertices, np.float32), tri_verts=np.asarray(tm_lc.faces, np.uint32)))
    for sy, base_name in ((1, "base_core_front.stl"), (-1, "base_core_rear.stl")):
        tm_b = trimesh.load(REPO_ROOT / "cad" / "stl" / base_name, force="mesh")
        base_m = m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(tm_b.vertices, np.float32), tri_verts=np.asarray(tm_b.faces, np.uint32)))
        rol_stl = REPO_ROOT / "cad" / "ots_stl" / f"ots_sw_roller_{'f' if sy > 0 else 'r'}.stl"
        tm_r = trimesh.load(rol_stl, force="mesh")
        rol_m = m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(tm_r.vertices, np.float32), tri_verts=np.asarray(tm_r.faces, np.uint32)))
        sw_sols = sw_raw.moved(switch_placement(float(sy))).solids()
        bb_h = sw_sols[7].bounding_box()
        hy, hz = float(bb_h.center().Y), float(bb_h.center().Z)
        for alpha in (0.0, 2.0, 6.0, 10.0, 13.5):
            rol_rot = rol_m.translate([0.0, -hy, -hz]).rotate([sy * alpha, 0.0, 0.0]).translate([0.0, hy, hz])
            ov = float((rol_rot ^ base_m).volume())
            assert ov < 0.05, f"sy={sy} roller lever overlaps {base_name} at alpha={alpha:.1f} deg by {ov:.2f} mm^3"
        # 2b. N1 gate: lever_core must have 0.000 mm^3 overlap with FULL roller subassembly (arm + wheel + clips) across 0..6.5 deg and opposite throws
        for deg in (-P.MAX_THROW_DEG, -6.0, -3.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 6.5):
            lc_rot = lc_m.translate([0.0, 0.0, -pivot_z]).rotate([-sy * deg, 0.0, 0.0]).translate([0.0, 0.0, pivot_z])
            ov_arm = float((lc_rot ^ rol_m).volume())
            assert ov_arm < 0.01, f"N1 regression: sy={sy} lever_core overlaps 7779K62 roller/arm at {deg:+.1f} deg by {ov_arm:.3f} mm^3"
        for clip_idx in (4, 5):
            cbb = sw_sols[clip_idx].bounding_box()
            assert cbb.max.X < -17.20 or cbb.min.X > -12.40
            lc_rot = lc_m.translate([0, 0, -pivot_z]).rotate([-sy * P.MAX_THROW_DEG, 0, 0]).translate([0, 0, pivot_z])
            clip_box = m3d.Manifold.cube([cbb.size.X, cbb.size.Y, cbb.size.Z], False).translate([cbb.min.X, cbb.min.Y, cbb.min.Z])
            assert float((lc_rot ^ clip_box).volume()) < 0.01, f"sy={sy} lever_core rubs roller clip[{clip_idx}] at +-13.4 deg"

    # 3. Zero 7820K11 flag overlap with 7779K62 switch bodies (solid[8])
    sw_all = vendor_switches(include_roller=False)
    bodies = [s for s in sw_all.solids() if s.volume > 2500.0]
    flags = [s for s in sw_all.solids() if 400.0 <= s.volume <= 700.0]
    assert len(bodies) == 2 and len(flags) == 4, f"Expected 2 switch bodies + 4 flags, got {len(bodies)} bodies, {len(flags)} flags"
    for f_idx, fl in enumerate(flags):
        for b_idx, bd_sol in enumerate(bodies):
            ov = (fl & bd_sol).volume
            assert ov < 0.05, f"7820K11 flag[{f_idx}] overlaps 7779K62 body[{b_idx}] by {ov:.2f} mm^3"

    # 4. H1 gate: exact B-Rep clearance of lever_core at +-13.40 deg to case_front & case_rear must be >= 1.00 mm
    lc_brep = build_lever_core()
    cf, cr = build_case_front(), build_case_rear()
    for throw_deg in (-P.MAX_THROW_DEG, P.MAX_THROW_DEG):
        lc_t = lc_brep.moved(bd.Pos(0.0, 0.0, -pivot_z)).rotate(bd.Axis.X, throw_deg).moved(bd.Pos(0.0, 0.0, pivot_z))
        for cname, csol in (("case_front", cf), ("case_rear", cr)):
            d_case = float(lc_t.distance_to(csol))
            assert d_case >= 1.00, f"H1 regression: lever_core at {throw_deg:+.2f} deg clears {cname} by only {d_case:.3f} mm (< 1.00 mm)"
