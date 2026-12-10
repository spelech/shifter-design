// Direct manifold mesh wrapper for genuine McMaster-Carr `7618K614.step` (`Molex M800-01-06-5-M1`).
// Loaded via `use <vendor/mcmaster_7618K614_mesh.scad>` so OpenSCAD always resolves `import()`
// relative to `cad/vendor/` even when `sequential_shifter.scad` is `include`d from `/tmp` tests!

module vendor_7618K614_housing() {
    import("mcmaster_7618K614_housing.stl", convexity=10);
}

module vendor_7618K614_hardware() {
    import("mcmaster_7618K614_hardware.stl", convexity=10);
}
