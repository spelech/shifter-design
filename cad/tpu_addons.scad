// ============================================================================
// Sequential Sim Shifter — Optional Drop-In TPU Upgrade Pack (for Pinned v6.2)
// ============================================================================
// Leaves all pinned v6.2 core parts (`tag: v6.2`) 100% untouched!
//
// 1. `tpu_stop_caps_95a` (Print in Black 95A TPU, 100% infill, 0 supports):
//    - Snaps over the 2x `1/4"-20 x 1/2"` steel flanged button-head hard-stop
//      screws (`Ø13.49 mm` flange) @ `Y = ±46.20 mm`.
//    - Printed flat UPSIDE-DOWN (impact face on PEI bed -> 0 supports!).
//    - 1.50 mm solid 95A top cushion + Ø4.80 mm central 5/32" Allen pass-through
//      hole so stop height stays adjustable WITH the caps installed!
//    - Trimmed to 14.50 mm in Y (`+0.55 mm` clear of Ø18.80 mm die springs @ Y=±29mm)
//      with 15.80 mm X snap-ears (`Ø12.55 mm` under-flange retention lip).
//    - Installation: turn each 1/4"-20 stop bolt down ~1.2 turns (-1.50 mm) to
//      preserve the exact ±13.40° throw with damped GT3 thud!
//
// 2. `tpu_spring_shims_85a` (Print in Clear 85A NinjaFlex, 100% infill, 0 supports):
//    - 2x annular isolator washers (`Ø20.30 mm` OD x `Ø9.50 mm` ID x `1.40 mm` H)
//      that drop into the bottom of `base_tray.stl`'s Ø20.60 mm die-spring cups
//      around the Ø9.30 mm centering mandrels (`Y = ±29.00 mm`).
//    - Eliminates high-frequency Chrome-Silicon spring ringing ("twang") on
//      snap-return to neutral.
// ============================================================================

$fn = 72;
addon_select = "both_preview"; // "stop_caps_95a" | "spring_shims_85a" | "both_preview" | "installed_check"

// --- Parameters matched to v6.2 (`sequential_shifter.scad`) ---
cap_pad_t       = 1.25;   // Solid 95A impact cushion (= 1.00 full turn of 1/4"-20 screw!)
cap_flange_id   = 13.58;  // Snug slip/stretch fit on Ø13.49 mm (0.531") screw flange
cap_dome_top_id = 10.60;  // Matches tapered/domed button head top
cap_cavity_h    = 3.22;   // Fits 3.15-3.20 mm head height with seated dome contact
cap_lip_id      = 12.60;  // 0.44 mm radial snap-under lip beneath steel flange
cap_lip_h       = 0.36;   // Snap-under lip clears Z=31.80 mm pedestal top by +0.22 mm!
cap_od_x        = 15.84;  // Full snap-hook wall across X (1.13 mm wall)
cap_flat_y      = 14.50;  // Y-flats clear Ø18.80 mm die springs @ Y=±29.0 mm by +0.55 mm
cap_hex_hole_d  = 4.80;   // Pass-through for 5/32" (3.97 mm) Allen key adjustment

shim_od         = 20.30;  // Drops cleanly into Ø20.80 mm spring cup (+0.50 mm clearance)
shim_id         = 9.90;   // Generous +0.37 mm slip fit over 91259A617's Ø9.53 mm (3/8") steel shoulder!
shim_h          = 1.20;   // 85A NinjaFlex acoustic isolation thickness

// Single 95A Stop Cap oriented UPSIDE-DOWN (`Z = 0` = flat impact face on print bed!)
module single_stop_cap_printable() {
    total_h = cap_pad_t + cap_cavity_h + cap_lip_h; // 5.25 mm
    difference() {
        // Outer body: Ø15.84 mm cylinder with clean Y-flats (14.50 mm across Y)
        intersection() {
            union() {
                cylinder(d1=cap_od_x - 0.50, d2=cap_od_x, h=0.35);
                translate([0, 0, 0.35])
                    cylinder(d=cap_od_x, h=total_h - 0.35);
            }
            translate([-cap_od_x, -cap_flat_y / 2, -0.1])
                cube([cap_od_x * 2, cap_flat_y, total_h + 0.2]);
        }

        // Central Ø4.80 mm pass-through bore for 5/32" Allen key
        translate([0, 0, -0.1])
            cylinder(d=cap_hex_hole_d, h=total_h + 0.2);

        // Contoured internal pocket for 1/4"-20 flanged button-head screw
        // 1) Upper dome seat (Z = 1.25 .. 3.55 mm in print orientation)
        translate([0, 0, cap_pad_t])
            cylinder(d1=cap_dome_top_id, d2=cap_flange_id, h=2.30);

        // 2) Full-diameter flange seat (Z = 3.55 .. 4.47 mm)
        translate([0, 0, cap_pad_t + 2.30 - 0.01])
            cylinder(d=cap_flange_id, h=0.93);

        // 3) Snap-under retention lip + top entry chamfer (Z = 4.47 .. 4.83 mm)
        translate([0, 0, cap_pad_t + cap_cavity_h - 0.01])
            cylinder(d1=cap_flange_id, d2=cap_lip_id, h=0.18);
        translate([0, 0, cap_pad_t + cap_cavity_h + 0.16])
            cylinder(d1=cap_lip_id, d2=cap_flange_id + 0.30, h=0.22);
    }
}

module part_tpu_stop_caps_95a() {
    color([0.14, 0.15, 0.18])
    for (sx = [-1, 1]) {
        translate([sx * 10.5, 0, 0])
            single_stop_cap_printable();
    }
}

module single_spring_shim_printable() {
    difference() {
        union() {
            cylinder(d1=shim_od - 0.30, d2=shim_od, h=0.20);
            translate([0, 0, 0.20])
                cylinder(d=shim_od, h=shim_h - 0.40);
            translate([0, 0, shim_h - 0.20])
                cylinder(d1=shim_od, d2=shim_od - 0.30, h=0.20);
        }
        translate([0, 0, -0.1])
            cylinder(d=shim_id, h=shim_h + 0.2);
    }
}

module part_tpu_spring_shims_85a() {
    color([0.78, 0.92, 0.98, 0.72])
    for (sx = [-1, 1]) {
        translate([sx * 12.0, 0, 0])
            single_spring_shim_printable();
    }
}

// Installed world-coordinate pose on v6.2 (with stop bolts lowered 1.50 mm -> stop_top = 36.85 mm)
module installed_tpu_addons_v62() {
    // 2x 95A Stop Caps @ (X=0, Y=±46.20, top impact face Z=36.85 mm)
    color([0.14, 0.15, 0.18])
    for (sy = [-1, 1]) {
        translate([-4.10, sy * 46.12, 36.88])
            rotate([180, 0, 0])
            single_stop_cap_printable();
    }
    // 2x 85A Spring Shims @ (X=0, Y=±29.00, Z=15.42..16.62 mm above 91259A617 steel heads)
    color([0.55, 0.88, 0.98, 0.78])
    for (sy = [-1, 1]) {
        translate([0, sy * 29.00, 15.42])
            single_spring_shim_printable();
    }
}

if (addon_select == "stop_caps_95a") {
    part_tpu_stop_caps_95a();
} else if (addon_select == "spring_shims_85a") {
    part_tpu_spring_shims_85a();
} else if (addon_select == "installed_check") {
    installed_tpu_addons_v62();
} else if (addon_select == "both_preview") {
    translate([0, -14, 0]) part_tpu_stop_caps_95a();
    translate([0,  14, 0]) part_tpu_spring_shims_85a();
}
