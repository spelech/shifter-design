"""Reality checks: vendor STEP identity, BOM-to-assembly completeness, and wire/cable routing clearance."""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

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
    "8904T11": ("ots_wagos",),
}

# Non-McMaster bench items from BOM.md section 3 -> modules.
BENCH_ITEM_MODULES: dict[str, tuple[str, ...]] = {
    "M3 SHCS + captive M3 hex nuts": ("ots_bolts", "ots_yoke_bolts"),
    "M2 x 6 mm Pico screws": ("ots_pico_screws",),
    "Raspberry Pi Pico": ("ots_pico",),
    "22 AWG switch leads": ("ots_base_wires",),
    "22 AWG lighted-button harness": ("ots_wire_harness", "ots_sloop_wires"),
    "22 AWG Pico pigtails": ("ots_pico_pigtails",),
    "Momentary (lighted) pushbutton": ("ots_top_button",),
    "Micro-USB cable": ("ots_usb_cable",),
    "Zip ties": ("ots_zip_ties",),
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


def test_every_bom_part_is_modeled_in_full_assembly() -> None:
    bom = BOM_FILE.read_text()
    skus = set(re.findall(r"\|\s*\*\*([0-9]{3,5}[A-Z][0-9]{1,4})\*\*\s*\|", bom))
    assert skus, "Could not parse any McMaster part numbers from BOM.md"
    unmapped = skus - BOM_SKU_MODULES.keys()
    assert not unmapped, f"BOM.md lists SKUs with no modeled assembly component: {sorted(unmapped)}"

    src = SCAD_FILE.read_text()
    assembled = _module_body(src, "full_assembly") + _module_body(src, "moving_lever_group")
    missing = []
    for item, modules in {**BOM_SKU_MODULES, **BENCH_ITEM_MODULES}.items():
        for mod in modules:
            if f"module {mod}(" not in src:
                missing.append(f"{item}: module {mod}() is not defined")
            elif not re.search(rf"\b{mod}\s*\(", assembled):
                missing.append(f"{item}: {mod}() is not placed in full_assembly()/moving_lever_group()")
    assert not missing, "Unmodeled BOM components:\n  " + "\n  ".join(missing)


def _scad_is_empty(body: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as td:
        src, stl = Path(td) / "probe.scad", Path(td) / "probe.stl"
        src.write_text(f"include <{SCAD_FILE}>\n{body}\n")
        res = subprocess.run(
            ["openscad", "--export-format", "binstl", "-D", "$fn=20", "-D", 'part_select="none"', "-o", str(stl), str(src)],
            capture_output=True,
            text=True,
        )
        comb = res.stdout + res.stderr
        empty = ("Current top level object is empty" in comb) or (not stl.exists()) or (stl.stat().st_size <= 84)
        return empty, comb[-600:]


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_button_harness_stays_inside_pipe_and_lever_conduit() -> None:
    empty, log = _scad_is_empty(
        "intersection() { ots_wire_harness(); union() { part_lever_core(); part_knob(); ots_couplings(); ots_stick();"
        " ots_top_button(0); ots_yoke(); ots_bearings(); ots_yoke_bolts(); ots_ball_plunger(0); } }"
    )
    assert empty, f"Lighted-button harness cuts through solid lever/knob/pipe material!\n{log}"


@pytest.mark.skipif(shutil.which("openscad") is None, reason="OpenSCAD CLI not installed")
def test_fixed_wiring_cables_and_pico_screws_clear_all_fixed_parts() -> None:
    empty, log = _scad_is_empty(
        "intersection() {\n"
        "  union() { ots_sloop_wires(0); ots_base_wires(); ots_pico_pigtails(); ots_usb_cable(); ots_zip_ties(); ots_pico_screws(); }\n"
        "  union() { part_base_tray(); part_detent_insert(); part_case_sleeve(); ots_pillars(); ots_simlab(); ots_spring_pins();\n"
        "            ots_return_springs(0); ots_stop_bolts(); ots_bolts(); ots_wagos(); ots_pico(); }\n"
        "}"
    )
    assert empty, f"Wires / USB cable / zip ties / Pico screws collide with fixed hardware!\n{log}"
