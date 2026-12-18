"""Anti-Test-Theatre mechanical CAD, STEP B-Rep, GLB, DfAM, and WebGL simulator verification suite."""
from __future__ import annotations

import base64
import json
import re
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

import pytest

from cad.b123d.manifest import PRINTED_STL_NAMES, SIM_EXPLODE_VECTORS
from cad.b123d.params import sim_kinematics_payload
from cad.build_colored_assembly import check_manifold
from cad.build_motion_simulator import render_simulator_html

REPO_ROOT = Path(__file__).resolve().parent.parent
STL_DIR = REPO_ROOT / "cad" / "stl"
VENDOR_DIR = REPO_ROOT / "cad" / "vendor"

EXPECTED_STLS = list(PRINTED_STL_NAMES)

REQUIRED_VENDOR_STEPS = [
    Path(m.group(1).strip()).name
    for m in re.finditer(
        r"^\s*step_file:\s*(.+)$",
        (VENDOR_DIR / "vendor_manifest.yaml").read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
]


@pytest.mark.parametrize("stl_name", EXPECTED_STLS)
def test_printable_stl_is_watertight_manifold(stl_name: str) -> None:
    stl_path = STL_DIR / stl_name
    assert stl_path.exists(), f"Missing printable STL: {stl_path}"
    tri_count, non_manifold_edges = check_manifold(stl_path)
    assert tri_count >= 200, f"Unexpectedly small mesh in {stl_name}: {tri_count} tris"
    assert non_manifold_edges == 0, f"{stl_name} has {non_manifold_edges} non-manifold directed edges"


@pytest.mark.parametrize("step_name", REQUIRED_VENDOR_STEPS)
def test_vendor_step_archive_has_valid_iso10303_solid(step_name: str) -> None:
    step_path = VENDOR_DIR / step_name
    assert step_path.exists(), f"Missing McMaster STEP archive: {step_path}"
    head_bytes = step_path.read_bytes()[:4096].decode("latin-1")
    tail_bytes = step_path.read_bytes()[-1024:].decode("latin-1")
    assert "ISO-10303-21;" in head_bytes, f"Invalid STEP header in {step_name}"
    assert "END-ISO-10303-21;" in tail_bytes, f"Truncated STEP footer in {step_name}"


@pytest.mark.parametrize(
    "glb_name",
    ["sequential_shifter_colored.glb", "sequential_shifter_colored_exploded.glb"],
)
def test_colored_glb_assemblies_valid_gltf2_binary(glb_name: str) -> None:
    glb_path = REPO_ROOT / "cad" / glb_name
    assert glb_path.exists(), f"Missing GLB assembly: {glb_path}"
    raw = glb_path.read_bytes()
    magic, version, total_len = struct.unpack("<III", raw[:12])
    assert magic == 0x46546C67 and version == 2 and total_len == len(raw)
    json_len, json_type = struct.unpack("<II", raw[12:20])
    assert json_type == 0x4E4F534A
    gltf = json.loads(raw[20 : 20 + json_len].decode("utf-8"))
    assert len(gltf["nodes"]) >= 23
    assert len(gltf["meshes"]) >= 23


def test_simulator_html_payload_decompresses_all_articulated_groups() -> None:
    from cad.build_motion_simulator import MESH_SPECS

    sim_html = (REPO_ROOT / "cad" / "motion_simulator.html").read_text(encoding="utf-8")
    meta_match = re.search(r"const META = (\[.*?\]);", sim_html)
    b64_match = re.search(r'const GEOM_B64 = "([A-Za-z0-9+/=]+)";', sim_html)
    params_match = re.search(r"const SIM_PARAMS = (\{.*?\});", sim_html)
    explode_match = re.search(r"const EXPLODE_VEC = (\{.*?\});", sim_html)
    assert meta_match and b64_match and params_match and explode_match, (
        "Simulator HTML missing META, GEOM_B64, SIM_PARAMS, or EXPLODE_VEC payload"
    )

    assert json.loads(params_match.group(1)) == sim_kinematics_payload()
    assert json.loads(explode_match.group(1)) == SIM_EXPLODE_VECTORS

    meta = json.loads(meta_match.group(1))
    assert len(meta) == len(MESH_SPECS) and len(meta) >= 37, (
        f"Simulator META count {len(meta)} does not match MESH_SPECS ({len(MESH_SPECS)})"
    )

    raw_buf = zlib.decompress(base64.b64decode(b64_match.group(1)))
    off = 0
    for item in meta:
        nv, nt = struct.unpack_from("<II", raw_buf, off)
        assert nv > 0 and nt > 0, f"Empty packed mesh for {item['id']}"
        off += 8 + (nv * 3 * 2) + (nt * 3 * 2)
    assert off == len(raw_buf), "Packed geometry byte offset mismatch"

    rebuilt = render_simulator_html(meta, b64_match.group(1))
    assert "async function init()" in rebuilt and "drawForceChart()" in rebuilt


def test_prebuilt_rp2040_uf2_firmware_and_c_unit_tests() -> None:
    uf2_path = REPO_ROOT / "firmware" / "prebuilt" / "shifter_pico.uf2"
    assert uf2_path.exists(), f"Missing prebuilt firmware UF2: {uf2_path}"
    data = uf2_path.read_bytes()
    assert len(data) >= 512 and len(data) % 512 == 0
    magic0, magic1, flags, _target_addr, _payload_sz, _blk_no, _num_blks, family_id = struct.unpack_from("<8I", data, 0)
    magic_end = struct.unpack_from("<I", data, 508)[0]
    assert (magic0, magic1, magic_end) == (0x0A324655, 0x9E5D5157, 0x0AB16F30)
    assert flags & 0x2000 and family_id == 0xE48BFF56, "UF2 must target RP2040 family ID 0xE48BFF56"

    assert shutil.which("gcc") is not None, "gcc is required to compile and run firmware/tests/test_shifter_logic.c"
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "test_shifter_logic"
        subprocess.run(
            [
                "gcc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                str(REPO_ROOT / "firmware" / "shifter_logic.c"),
                str(REPO_ROOT / "firmware" / "tests" / "test_shifter_logic.c"),
                "-o", str(exe),
            ],
            check=True,
        )
        res = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
        assert "All shifter_logic C tests passed." in res.stdout


def test_dfam_structural_wall_thickness_guardrails() -> None:
    from scripts.verify_sliced_gcode_fit import assert_mesh_min_structural_walls

    assert_mesh_min_structural_walls(STL_DIR / "base_core.stl", min_wall_mm=1.65)
    assert_mesh_min_structural_walls(STL_DIR / "base_core_rear.stl", min_wall_mm=1.65)
    assert_mesh_min_structural_walls(STL_DIR / "base_core_center.stl", min_wall_mm=1.65)
    assert_mesh_min_structural_walls(STL_DIR / "base_core_front.stl", min_wall_mm=1.65)
    assert_mesh_min_structural_walls(STL_DIR / "base_electronics.stl", min_wall_mm=1.65)
    assert_mesh_min_structural_walls(STL_DIR / "lever_core.stl", min_wall_mm=1.50, min_facet_area_mm2=4.0)
    assert_mesh_min_structural_walls(STL_DIR / "knob.stl", min_wall_mm=1.50, min_facet_area_mm2=4.0)
    assert_mesh_min_structural_walls(STL_DIR / "knob_24mm_arcade.stl", min_wall_mm=1.50, min_facet_area_mm2=4.0)
    assert_mesh_min_structural_walls(STL_DIR / "detent_insert.stl", min_wall_mm=1.65, allow_zones=[(0.0, 5.5)])
    assert_mesh_min_structural_walls(STL_DIR / "case_rear.stl", min_wall_mm=1.20)
    assert_mesh_min_structural_walls(STL_DIR / "case_front.stl", min_wall_mm=1.20)

    # Radial wall-thickness guard around M8 rig mounting bores (catches thin curved bore walls missed by >=8 mm^2 planar raycast)
    import trimesh
    from cad.b123d import params as P

    for stl_name, by in (("base_core_rear.stl", P.REAR_BOLT_Y), ("base_core.stl", P.REAR_BOLT_Y), ("base_core_front.stl", P.FRONT_BOLT_Y)):
        mesh = trimesh.load(STL_DIR / stl_name, force="mesh")
        y_min, y_max = float(mesh.bounds[0][1]), float(mesh.bounds[1][1])
        bore_r = 4.25
        if by < 0:
            rear_wall = (by - bore_r) - y_min
            assert rear_wall >= 3.50, f"{stl_name}: thin rear M8 bolt wall {rear_wall:.2f} mm (< 3.50 mm)"
        else:
            front_wall = y_max - (by + bore_r)
            assert front_wall >= 3.50, f"{stl_name}: thin front M8 bolt wall {front_wall:.2f} mm (< 3.50 mm)"


def test_dfam_no_flimsy_cantilever_posts(tmp_path: Path) -> None:
    from scripts.verify_sliced_gcode_fit import assert_mesh_no_flimsy_posts

    for stl_name in (
        "base_core.stl",
        "base_core_rear.stl",
        "base_core_center.stl",
        "base_core_front.stl",
        "base_electronics.stl",
        "detent_insert.stl",
        "lever_core.stl",
        "case_rear.stl",
        "case_front.stl",
    ):
        assert_mesh_no_flimsy_posts(STL_DIR / stl_name)

    x0, x1, y0, y1, z0, z1 = 0.0, 3.3, 0.0, 2.2, 0.0, 13.0
    v = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6),
        (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5),
    ]
    buf = bytearray(b"flimsy_post_regression".ljust(80, b"\x00"))
    buf += struct.pack("<I", len(tris))
    for a, b, c in tris:
        buf += struct.pack("<12fH", 0.0, 0.0, 0.0, *v[a], *v[b], *v[c], 0)
    bad_stl = tmp_path / "flimsy_post.stl"
    bad_stl.write_bytes(bytes(buf))
    with pytest.raises(AssertionError, match="Flimsy tall post"):
        assert_mesh_no_flimsy_posts(bad_stl)


def test_all_pairs_and_swept_collision_matrix() -> None:
    """SolidWorks-style all-pairs static/moving + swept ROM collision matrix over exported STLs."""
    pytest.importorskip("manifold3d")
    from cad.collision_check import _fmt_hit, run_collision_matrix

    failures, allowed = run_collision_matrix()
    assert not failures, "Unexpected 3D collisions detected:\n" + "\n".join(_fmt_hit(h) for h in failures)
    assert len(allowed) > 0, "Expected allowlisted mating contacts to be evaluated"

    sub_failures, sub_allowed = run_collision_matrix(only_parts={"lever_core"})
    assert not sub_failures
    assert all("lever_core" in h.pair for h in sub_allowed)
