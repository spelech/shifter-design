"""Shared OpenSCAD CLI helper enforcing the Manifold CSG backend and volume-based intersection checks."""
from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import shutil
import struct
import subprocess

import numpy as np


@lru_cache(maxsize=1)
def find_openscad() -> str:
    """Locate the OpenSCAD binary (prefers OPENSCAD_BIN, openscad-nightly, then openscad)."""
    for candidate in (os.environ.get("OPENSCAD_BIN"), "openscad-nightly", "openscad"):
        if not candidate:
            continue
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError("OpenSCAD CLI not found in PATH")


@lru_cache(maxsize=1)
def supports_manifold() -> bool:
    """Return True if the active OpenSCAD binary supports --backend=Manifold."""
    res = subprocess.run([find_openscad(), "--help"], capture_output=True, text=True)
    help_text = (res.stdout or "") + (res.stderr or "")
    return "--backend" in help_text and "Manifold" in help_text


def openscad_cmd(*args: str, require_manifold: bool = True) -> list[str]:
    """Build an OpenSCAD command list with --backend=Manifold enabled."""
    exe = find_openscad()
    if supports_manifold():
        return [exe, "--backend=Manifold", *args]
    if require_manifold:
        raise RuntimeError(
            f"OpenSCAD at {exe} does not support --backend=Manifold (likely legacy 2021.01). "
            "Install an OpenSCAD nightly build."
        )
    return [exe, *args]


def stl_volume_mm3(stl_path: Path) -> float:
    """Compute unsigned mesh volume (mm^3) of a binary STL; returns 0.0 for missing/empty/planar meshes."""
    if not stl_path.exists() or stl_path.stat().st_size <= 84:
        return 0.0
    data = stl_path.read_bytes()
    tri_count = struct.unpack("<I", data[80:84])[0]
    if tri_count == 0:
        return 0.0
    dt = np.dtype([
        ("normal", "<f4", 3),
        ("v0", "<f4", 3),
        ("v1", "<f4", 3),
        ("v2", "<f4", 3),
        ("attr", "<u2"),
    ])
    arr = np.frombuffer(data, dtype=dt, count=tri_count, offset=84)
    v0 = arr["v0"].astype(np.float64)
    v1 = arr["v1"].astype(np.float64)
    v2 = arr["v2"].astype(np.float64)
    return float(abs(np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6.0))
