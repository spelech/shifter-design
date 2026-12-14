// Direct manifold mesh wrapper for genuine McMaster-Carr `3408A125.step` (`3408A87` 5/8"-11 ball plunger)
// and `94846A213.step` (`5/8"-11` Grade-5 thin hex jam nut).
// Loaded via `use <vendor/mcmaster_3408A125_mesh.scad>` so OpenSCAD resolves `import()` relative to `cad/vendor/`.

module vendor_3408A125_body() {
    import("mcmaster_3408A125_body.stl", convexity=12);
}

module vendor_94846A213_nut() {
    import("mcmaster_94846A213_nut.stl", convexity=12);
}
