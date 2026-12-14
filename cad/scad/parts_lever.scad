// ============================================================================
// PART 3: Moving Rocker w/ Flat 47065T259 Spine Slot & +X Pivot Wire Shoulder
// ============================================================================
sw_roller_d    = 4.80;                                   // Verified from 7779K62.step (7779K62_2): Ø4.80 x 4.80 mm stainless roller
sw_roller_x    = sw_x_off - 8.478;                        // Verified from 7779K62.step (7779K62_2): roller axle X_local = -8.478 -> X_world = -13.478 mm
sw_roller_z    = sw_z_bot + 22.70;                        // Verified from 7779K62.step (7779K62_2): roller axle Z_world = 34.90 mm (top crown = 37.30 mm free)
sw_pad_dep     = 2.00;                                    // roller depression at the hard stop (Omron PT <= 1.6, OT >= 0.76)

module sw_striker_pad_world(sy) {
    // Pad pose at the hard stop, in world coordinates (-X aligned to -16.15 mm so lever_core sits dead-flat on PEI bed when rotated -90 deg Y!)
    translate([-lever_cheek_x, sy * sw_y - 3.25, sw_roller_z + sw_roller_d / 2 - sw_pad_dep])
        cube([5.45, 6.50, 3.20]);
}

module part_lever_core() {
    // Print Orientation: Lay `-X` cheek flat on bed (`--rotate-y -90`)!
    //   - Continuous XY carbon-fiber loops wrap unbroken around the `5/8"-11` nut housing, `47065T259` spine,
    //     pivot bushing bosses, and `50785K92` hex collar (`0` Z-layer tension under plunger or shift-slam loads!).
    //   - Smooth thread-free `Ø16.20 mm` plunger bore (`Z = 18.20..39.60 mm`, `0` printed threads) + captive `94846A213`
    //     steel nut (`Z = 20.20..30.03 mm`, 100% full steel engagement on `3408A87` threadlocker plunger!) + flat `Z = 18.20 mm`
    //     underside leaving room for an optional 2nd `94846A213` lower jam nut (`Z = 8.37..18.20 mm`).
    difference() {
        union() {
            // 1. Symmetric `X = ±16.15 mm` Central Hub
            hull() {
                translate([-lever_cheek_x, -18.50, 45.50])
                    rbox([2 * lever_cheek_x, 37.00, 3.00], r=2.2);
                translate([-lever_cheek_x, -23.60, 53.20])
                    rbox([2 * lever_cheek_x, 47.80, 15.30], r=2.2);
            }

            // 2. Smoothly Tapered Longitudinal Striker Beam (`Y = ±62.80` matching `sw_y = ±63.40`)
            hull() {
                translate([-lever_cheek_x, -22.50, 53.20])
                    rbox([2 * lever_cheek_x, 45.00, 68.50 - 53.20], r=2.0);
                translate([-lever_cheek_x, -38.00, 53.20])
                    rbox([lever_cheek_x + 9.20, 76.00, 68.50 - 53.20], r=1.6);
            }
            hull() {
                translate([-lever_cheek_x, -38.00, 53.20])
                    rbox([lever_cheek_x + 9.20, 76.00, 68.50 - 53.20], r=1.6);
                translate([-lever_cheek_x, -62.80, 53.20])
                    rbox([lever_cheek_x + 9.20, 125.60, 62.40 - 53.20], r=1.6);
            }

            // 3. Flat Switch Striker Pads (`±13.40°`, exact 2.00 mm depression on Omron roller @ sw_y)
            for (sy = [-1, 1]) {
                hull() {
                    translate([-lever_cheek_x, sy > 0 ? (45.0 + d_base_shift) : -(56.0 + d_base_shift), 53.20])
                        rbox([9.15, 11.00, 8.30], r=1.0);
                    translate([0, 0, pivot_z]) rotate([sy * max_throw_deg, 0, 0]) translate([0, 0, -pivot_z])
                        sw_striker_pad_world(sy);
                }
            }

            // 4. Seamless 1-Piece Coplanar `Z = 81.20 mm` 45°-Chamfered Brass-Hex Coupling Collar (`+0.86 mm` roof clearance!)
            hull() {
                translate([-lever_cheek_x, -16.50, 67.50])
                    rbox([2 * lever_cheek_x, 30.30, 1.00], r=2.2);
                translate([-11.20, -15.20, 73.45])
                    rbox([22.40, 27.00, 7.75], r=2.0);
            }

            // 5. Reinforced Lower `5/8"-11` Nut Housing (`Z = 19.03..48.45 mm`, flat Z = 19.03 clamping face + lower spring taper!)
            hull() {
                translate([-lever_cheek_x, -14.15, 25.00])
                    rbox([2 * lever_cheek_x, 28.30, 23.45], r=2.2);
                translate([-lever_cheek_x, -12.65, 19.03])
                    rbox([2 * lever_cheek_x, 25.30, 2.50], r=2.0);
            }
        }

        // A. Precision `22.48 x 4.95 mm` Full Slide-Through Slot for `McMaster 47065T259.step`
        translate([-11.24, -75.0, 48.35])
            cube([22.48, 150.0, 4.95]);

        // B. Inner `Y = ±12.70 mm` Spine Clamp Bores, Stepped Y-Slot Counterbores (w/ 45° +X Gable!), & +X Open-Top Nyloc Chutes
        for (sy = [-1, 1]) {
            yc = sy * 12.70;
            translate([0, yc, 46.0])
                cylinder(d=6.60, h=17.0);
            hull() {
                translate([0, yc, 41.35])               cylinder(d=14.40, h=7.07);
                translate([0, yc + sy * 8.0, 38.55])    cylinder(d=14.40, h=9.87);
                translate([9.40, yc, 41.35])            cylinder(d=1.20, h=7.07, $fn=12);
                translate([9.40, yc + sy * 8.0, 38.55]) cylinder(d=1.20, h=9.87, $fn=12);
            }
            hull() {
                translate([0, yc + sy * 3.6, 32.00])    cylinder(d=14.40, h=16.42);
                translate([0, yc + sy * 8.8, 22.00])    cylinder(d=14.40, h=26.42);
                translate([9.40, yc + sy * 3.6, 32.00]) cylinder(d=1.20, h=16.42, $fn=12);
                translate([9.40, yc + sy * 8.8, 22.00]) cylinder(d=1.20, h=26.42, $fn=12);
            }
            hull() {
                translate([0, yc, 53.25])               cylinder(d=13.05, h=9.00, $fn=6);
                translate([22.0, yc + sy * 1.5, 53.25]) cylinder(d=13.05, h=9.00, $fn=6);
            }
        }

        // C. `6338K453.step` Flanged Bronze Bushing Bolt-Drawn Seats (`Ø11.35 mm`) + 45° Internal Transition Cones
        for (sx = [-1, 1]) {
            translate([sx * 11.35, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=bushing_od + 0.174, h=10.50, center=true);
            translate([sx * 5.30, 0, pivot_z])
                rotate([0, sx > 0 ? 90 : -90, 0])
                cylinder(d1=8.40, d2=bushing_od + 0.174, h=1.62, center=true);
            translate([sx * (lever_cheek_x - 0.10), 0, pivot_z])
                rotate([0, sx > 0 ? 90 : -90, 0])
                cylinder(d1=bushing_od + 0.174, d2=bushing_od + 1.05, h=0.60, center=true);
            translate([sx * (lever_cheek_x + 1.60), 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=bushing_flg_d + 0.70, h=3.20, center=true);
        }
        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=8.40, h=42.0, center=true);

        // D. Solid Multi-Lot Hex Socket (`16.58 mm` AF) + 45° `+X` Gable Crown + Rear `-Y` M3x12 Set-Screw & `+X` Captive M3 Nut Chute
        translate([0, 0, cpl_bot_z0])
            cylinder(d=19.15, h=13.50, $fn=6);
        translate([0, 0, 80.05])
            cylinder(d1=19.15, d2=20.20, h=1.30, $fn=6);
        hull() {
            translate([6.80, -3.50, cpl_bot_z0]) cube([1.00, 7.00, 13.50]);
            translate([10.30, -0.40, cpl_bot_z0]) cube([0.40, 0.80, 13.50]);
        }
        translate([0, -17.50, 75.60])
            rotate([-90, 0, 0])
            cylinder(d=3.40, h=11.00, $fn=28);
        translate([0, -11.95, 75.60])
            hull() {
                rotate([90, 0, 0]) cylinder(d=6.75, h=2.70, center=true, $fn=6);
                translate([17.00, 0, 0]) rotate([90, 0, 0]) cylinder(d=6.75, h=2.70, center=true, $fn=6);
            }

        // E. Enclosed Self-Supporting 45° `+X`-Peaked Top-Button Wire Conduit (`0` internal supports!)
        translate([0, 0, 67.60])
            cylinder(d1=8.40, d2=11.40, h=2.20);
        teardrop_x_conduit(
            fillet_path_3d([
                [ 0.00,  0.00, 71.00],
                [ 0.00,  0.00, 67.60],
                [ 9.20, 11.80, 64.60],
                [10.40, 20.50, 60.80],
                [16.20, 28.50, 60.80]
            ], r=6.0, n_arc=6),
            d=6.20
        );
        translate([7.20, 8.00, 60.50])
            cube([5.60, 11.50, 3.20]);

        // F. Smooth Thread-Free `Ø16.20 mm` Slip-Fit Plunger Bore (`Z = 19.03..39.60 mm`, `0` printed threads!)
        //    + Captive `94846A213` Steel Nut Pocket (`Z = 21.05..31.05 mm`, 2.02 mm solid clamped flange @ Z=19.03..21.05!)
        translate([0, 0, 18.90])
            cylinder(d=16.20, h=20.70, $fn=48);
        hull() {
            translate([5.55, -3.05, 18.90]) cube([1.00, 6.10, 20.70]);
            translate([9.25, -0.40, 18.90]) cube([0.35, 0.80, 20.70]);
        }
        translate([0, 0, 26.05])
            cylinder(d=27.90, h=10.00, center=true, $fn=6);
        translate([0, -12.08, 21.05])
            cube([18.00, 24.16, 10.00]);
    }
}

