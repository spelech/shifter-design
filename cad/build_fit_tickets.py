#!/usr/bin/env python3
"""Export and manifold-verify the 4 individual pre-flight fit-ticket STLs + combined plates."""
from __future__ import annotations

import struct
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

from cad.build_colored_assembly import check_manifold
from cad.openscad_cli import openscad_cmd

CAD_DIR = Path(__file__).resolve().parent
FIT_SCAD = CAD_DIR / "fit_tickets.scad"
OUT_DIR = CAD_DIR / "stl" / "fit_tickets"
SLICER_DIR = CAD_DIR / "slicer" / "mk35s"
HIGH_RISK_3MF = SLICER_DIR / "00_fit_tickets_high_risk_cf_pla.3mf"

TICKETS = [
    "ticket_a_pico_wago_sleeve",
    "ticket_b_lever_core_hub",
    "ticket_c_knob_24mm_arcade",
    "ticket_d_switch_flag_bay",
    "ticket_e_base_dovetail_joint",
    "all_plate",
]

HIGH_RISK_PLATE_SPECS = [
    (
        "ticket_a_pico_wago_sleeve",
        (92.0, 105.0),
        {
            "perimeters": "4",
            "fill_density": "15%",
            "fill_pattern": "gyroid",
            "support_material": "0",
            "brim_width": "0",
        },
    ),
    (
        "ticket_d_switch_flag_bay",
        (158.0, 105.0),
        {
            "perimeters": "4",
            "fill_density": "15%",
            "fill_pattern": "cubic",
            "support_material": "0",
            "brim_width": "0",
        },
    ),
]


def _load_centered_stl(stl_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load binary STL, deduplicate vertices, center X/Y at 0, and seat Z_min at 0."""
    raw = stl_path.read_bytes()
    ntri = struct.unpack_from("<I", raw, 80)[0]
    dt = np.dtype([("n", "<3f4"), ("v", "<3f4", (3,)), ("a", "<u2")])
    tris = np.frombuffer(raw, dtype=dt, offset=84, count=ntri)["v"].astype(np.float64)
    flat = tris.reshape(-1, 3)
    bmin = flat.min(axis=0)
    bmax = flat.max(axis=0)
    shift = np.array([(bmin[0] + bmax[0]) / 2.0, (bmin[1] + bmax[1]) / 2.0, bmin[2]])
    flat = flat - shift
    quant = np.round(flat * 10000.0).astype(np.int64)
    _, uniq_idx, inv = np.unique(quant, axis=0, return_index=True, return_inverse=True)
    verts = flat[uniq_idx]
    faces = inv.reshape(-1, 3)
    size = bmax - bmin
    return verts, faces, size


def build_high_risk_3mf_plate() -> Path:
    """Build a PrusaSlicer 2.9 .3mf plate with Tickets A & D using representative per-object settings."""
    base_cfg = (SLICER_DIR / "resolved" / "base_tray_cf_pla.ini").read_text(encoding="utf-8")
    obj_xml_parts: list[str] = []
    build_items: list[str] = []
    model_cfg_objs: list[str] = []

    for oid, (name, (bx, by), overrides) in enumerate(HIGH_RISK_PLATE_SPECS, start=1):
        stl_path = OUT_DIR / f"{name}.stl"
        verts, faces, size = _load_centered_stl(stl_path)
        v_lines = "\n".join(
            f'          <vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}"/>' for v in verts
        )
        t_lines = "\n".join(
            f'          <triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}"/>' for f in faces
        )
        obj_xml_parts.append(
            f'    <object id="{oid}" type="model">\n'
            f"      <mesh>\n"
            f"        <vertices>\n{v_lines}\n        </vertices>\n"
            f"        <triangles>\n{t_lines}\n        </triangles>\n"
            f"      </mesh>\n"
            f"    </object>"
        )
        build_items.append(
            f'    <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {bx:.2f} {by:.2f} 0" printable="1"/>'
        )
        meta_lines = "\n".join(
            f'    <metadata type="object" key="{k}" value="{v}"/>' for k, v in overrides.items()
        )
        model_cfg_objs.append(
            f'  <object id="{oid}" instances_count="1">\n'
            f'    <metadata type="object" key="name" value="{name}.stl"/>\n'
            f"{meta_lines}\n"
            f'    <volume firstid="0" lastid="{len(faces) - 1}">\n'
            f'      <metadata type="volume" key="name" value="{name}.stl"/>\n'
            f'      <metadata type="volume" key="volume_type" value="ModelPart"/>\n'
            f"    </volume>\n"
            f"  </object>"
        )
        print(
            f"3MF obj {oid} {name:28s}: {len(faces):5d} tris @ ({bx:.0f}, {by:.0f}) "
            f"size={size[0]:.1f}x{size[1]:.1f}x{size[2]:.1f} mm"
        )

    model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">\n'
        '  <metadata name="Application">PrusaSlicer-2.9.2</metadata>\n'
        "  <resources>\n"
        + "\n".join(obj_xml_parts)
        + "\n  </resources>\n"
        "  <build>\n"
        + "\n".join(build_items)
        + "\n  </build>\n"
        "</model>\n"
    )
    model_cfg_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        "<config>\n"
        + "\n".join(model_cfg_objs)
        + "\n</config>\n"
    )
    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        '  <Default Extension="config" ContentType="text/plain"/>\n'
        "</Types>\n"
    )
    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        "</Relationships>\n"
    )
    ET.fromstring(model_xml)
    ET.fromstring(model_cfg_xml)

    with zipfile.ZipFile(HIGH_RISK_3MF, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("3D/3dmodel.model", model_xml)
        zf.writestr("Metadata/Slic3r_PE.config", base_cfg)
        zf.writestr("Metadata/Slic3r_PE_model.config", model_cfg_xml)

    print(f"Wrote {HIGH_RISK_3MF} ({HIGH_RISK_3MF.stat().st_size // 1024} KB)")
    return HIGH_RISK_3MF


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name in TICKETS:
        out_stl = OUT_DIR / f"{name}.stl"
        res = subprocess.run(
            openscad_cmd(
                "--export-format",
                "binstl",
                "-D",
                "$fn=48",
                "-D",
                f'ticket_select="{name}"',
                "-o",
                str(out_stl),
                str(FIT_SCAD),
            ),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 or not out_stl.exists():
            raise RuntimeError(f"OpenSCAD failed on fit ticket {name}:\n{res.stderr}\n{res.stdout}")
        nt, bad = check_manifold(out_stl)
        if bad != 0:
            raise AssertionError(f"Fit ticket {out_stl.name} has {bad} non-manifold edges!")
        print(f"FitTicket {out_stl.name:32s}: {nt:6d} tris | non-manifold edges: {bad}")
    build_high_risk_3mf_plate()


if __name__ == "__main__":
    main()
