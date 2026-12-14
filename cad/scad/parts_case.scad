// ============================================================================
// PART 4: 1-Piece Motorsport Protective Case & Shaft-Stop Gate Sleeve (0 Supports!)
// ============================================================================
module part_case_sleeve(pico_snap=false) {
    // Print Orientation: Flip 180° onto flat Z = 93.50 mm top deck — ZERO supports anywhere!
    //   - Flush 52.00 mm outer width (`X = -26.00..+26.00 mm`) matches `McMaster 5537T951` anodized
    //     aluminum pillars (`Y = -18.12..+18.12 mm, Z = 0..78.08 mm`) for a billet-cheek motorsport look!
    //   - 8.50 mm thick solid top gate roof (`Z = 85.00..93.50 mm`) transfers ±13.40° shaft stops
    //     directly into the front/rear faces & top edges of the bolted 5537T951 aluminum pillars!
    //   - Fully encloses the front/rear springs, microswitches, X=+16.0 mm flex wire loop, and Pi Pico!
    in_x_neg = case_x_neg - case_wall;       // 26.30 mm -> inner -X wall @ -26.30 mm (+0.30 mm clear of -26.00 mm cheek!)
    in_x_pos = case_x_pos - case_wall;       // 36.30 mm -> inner +X wall @ +36.30 mm (62.60 mm clear internal width!)
    z_bot = 0.20;
    z_top = gate_z0 + gate_h;                // 93.50 mm

    difference() {
        union() {
            // 1. Sculpted 69.0 mm wide (`-29.50..+39.50`, centerline +5.0 mm right) sealed body with 3.0 mm beveled roofline!
            hull() {
                translate([-case_x_neg, case_y_rear, z_bot])
                    rbox([case_x_neg + case_x_pos, case_y_front - case_y_rear, z_top - z_bot - 2.8], r=2.8);
                translate([-(case_x_neg - 2.4), case_y_rear + 2.4, z_bot])
                    rbox([(case_x_neg + case_x_pos) - 4.8, (case_y_front - case_y_rear) - 4.8, z_top - z_bot], r=2.4);
            }
            // 1b. Low-profile 45°-beveled `-X` sealed pivot-head slide cap (`X = -34.20..-29.50, Y = ±11.5, Z = 0.2..72.3`, >=2.2 mm walls everywhere & 0 supports upside-down!)
            hull() {
                translate([-34.20, -6.80, z_bot])
                    cube([5.70, 13.60, 67.40]);
                translate([-29.50, -11.50, z_bot])
                    cube([1.00, 23.00, 72.10]);
            }
        }

        // A. Main Internal Mechanism, Pillars & Front Base-Mounted Electronics Hollow Cavity:
        //    100% passive lift-off dust cover — ZERO wires, ZERO Wago mounts, and ZERO Pico mounts attached to `case_sleeve`!
        difference() {
            union() {
                translate([-in_x_neg, case_y_rear + 3.40, -eps])
                    rbox([in_x_neg + in_x_pos, (case_y_front - 3.40) - (case_y_rear + 3.40), gate_z0 + eps], r=1.6);
                // Internal vertical slide track for `-X` `Ø11.11 mm` pivot shoulder-screw head (`X = -32.00..-26.10, Y = ±6.00`, 1.90 mm outer wall!)
                hull() {
                    translate([-32.00, -6.00, -eps])
                        cube([6.00, 12.00, 66.20]);
                    translate([-26.30, -6.00, -eps])
                        cube([0.30, 12.00, 71.90]);
                }
            }
            for (sx = [-1, 1], yc = [-29.0, 29.0]) {
                xp_in = sx > 0 ? (in_x_pos - 1.60) : -(in_x_neg + 0.20);
                hull() {
                    translate([xp_in, yc - 5.2, 16.8]) cube([1.80, 10.4, 10.4]);
                    translate([sx > 0 ? (in_x_pos - 0.05) : -(in_x_neg + 0.20), yc - 6.8, 15.0]) cube([0.25, 13.6, 14.0]);
                }
            }
        }

        // B. Both `5537T951` aluminum pillars (`±26.0`), `-X` shoulder-screw head (`-31.56`), and `+X` pivot locknut (`+35.27`)
        //    fit completely inside the `±36.30 mm` sealed inner cavity — ZERO side cutouts required!

        // C. Non-Impact ±14.15° Clearance Slot in the 8.50 mm Roof (`20.80 mm` wide for exposed `50785K92` brass hex!):
        hull() {
            for (sa = [-gate_slot_deg, gate_slot_deg]) {
                translate([0, 0, pivot_z])
                    rotate([-sa, 0, 0])
                    translate([0, 0, 18.0])
                    cylinder(d=20.80, h=26.0, $fn=48);
            }
        }
        // Subtle 1.0 mm top chamfer ring around the shaft/coupling slot on Z = 93.50 mm deck
        hull() {
            for (sa = [-gate_slot_deg, gate_slot_deg]) {
                translate([0, 0, z_top - 1.0])
                    translate([0, (z_top - pivot_z) * tan(sa), 0])
                    cylinder(d1=20.80, d2=23.00, h=1.1, $fn=36);
            }
        }

        // D. Rear M8 Rig-Mounting Ear Relief Arch (`X = -13.25..+13.25, Z = 0..6.30 mm`):
        //    Straddles `base_tray`'s solid rear M8 mounting ear cleanly!
        translate([-13.25, case_y_rear - 1.0, -eps])
            cube([26.50, 6.0, 6.30]);

        // E. Open-Bottom Front `-X` Micro-USB Nose Arch (`X = -26.30..-10.35, Z = 0..28.15 mm`):
        //    Flush with `-26.30 mm` inner driver wall; `case_sleeve` lifts straight UP off `base_tray` without unplugging USB or touching wires!
        translate([-in_x_neg, case_y_front - 5.00, -eps])
            cube([15.95, 6.00, 28.15]);

        // F. 4x Flush Side Counterbored M3 SHCS Retaining Screw Holes @ `(Y = ±29.0 mm, Z = 22.0 mm)`:
        //    `up=-1` so the 45° teardrop peak points UP when `case_sleeve` is flipped 180° onto its flat roof!
        for (sx = [-1, 1], yc = [-29.0, 29.0]) {
            x_ex = sx > 0 ? case_x_extra : case_x_extra_neg;
            translate([sx * (23.0 + x_ex), yc, 22.0])
                teardrop_x(d=3.4, h=8.0, up=-1);
            xc_cb = sx > 0 ? (case_x_pos - 1.55) : -(case_x_neg - 1.55);
            translate([xc_cb, yc, 22.0])
                teardrop_x(d=6.2, h=3.20, up=-1);
        }

        // G. Subtle Motorsport Exterior Accent Grooves & Recessed `-` / `+` Shift Indicators on Top Deck:
        //    `-` Forward (Downshift, Y = +36 mm) and `+` Rearward (Upshift, Y = -36 mm), 0.6 mm deep!
        translate([-4.5, 35.0, z_top - 0.6])
            cube([9.0, 2.2, 0.8]);
        translate([-4.5, -37.2, z_top - 0.6])
            cube([9.0, 2.2, 0.8]);
        translate([-1.1, -40.6, z_top - 0.6])
            cube([2.2, 9.0, 0.8]);

        // Subtle side grip flutes on front/rear flanks (`0.7 mm` shallow vertical accent lines — 0° overhang!)
        for (sx = [-1, 1], yf = [-42.0, -34.0, 58.0, 68.0, 108.0, 118.0]) {
            xf = sx > 0 ? (case_x_pos - 0.7) : -(case_x_neg + 0.3);
            translate([xf, yf - 1.2, 34.0])
                cube([1.0, 2.4, 44.0]);
        }
    }
}

module part_case_sleeve_snap() {
    part_case_sleeve(pico_snap=true);
}

// ============================================================================
// PART 4B: 2-Piece Hinged Fore/Aft Conforming Clamshell (`case_rear` + `case_front`)
//   - Splits cleanly at `Y = 0` (shifter shaft centerline) -> opens without removing knob!
//   - No extra lip piece: 4x flush Ø6x3mm magnet pairs at `Y = 0` + 2x 45° cone alignment nubs!
//   - 45° fastback nose (`Y = +88 -> +137.75, Z = 89 -> 39.25 mm`) -> BOTH halves print
//     upside-down on flat `Z = 89.00 mm` roof with ZERO supports and ~50% less filament/time!
// ============================================================================
module _clamshell_outer_body(is_front=true) {
    // Sculpted soft-curve motorsport shell (`2.40 mm` walls, `4.00 mm` roof, `X = -28.70..+38.70 mm`):
    //   - Multi-step <=45° shoulder blend (`45° -> 28° -> 12°`) along top roofline = soft R~8mm curve w/ ZERO supports upside-down!
    //   - Convex 5-station curved GT fastback nose (`Y = +86 -> +137.75`, every step <=45° overhang upside-down!)
    //   - Generous `r = 7.0 mm` vertical corner radii on rear & front flanks (0° overhang!)
    ox_neg = 28.70;
    ox_pos = 38.70;
    z_bot  = 0.40;
    z_top  = clamshell_z_top; // 89.00 mm

    // Helper: horizontal rounded-rect slice at Z with side inset `ix`, end inset `iy_end`, corner radius `cr`
    module _slice(y0, y1, z0, h, ix, cr) {
        translate([-(ox_neg - ix), y0, z0])
            rbox([(ox_neg + ox_pos) - 2*ix, y1 - y0, h], r=cr);
    }

    union() {
        if (!is_front) {
            // Rear sculpted body: vertical walls w/ r=7.0 corners -> 3-step <=45° soft crown above Z=79.0 pillar top
            hull() {
                _slice(case_y_rear,        2.0, z_bot,      78.6, 0.0, 7.0); // Z=0.4..79.0 (clears Z=78.08 pillars!)
                _slice(case_y_rear + 0.8,  2.0, 79.0,        4.0, 0.7, 6.5); // 10° tumblehome
                _slice(case_y_rear + 2.4,  2.0, 83.0,        3.0, 2.1, 5.6); // 25° shoulder
                _slice(case_y_rear + 5.0,  2.0, 86.0,        3.0, 4.6, 4.4); // 40° top bevel (<=45°!)
            }
        } else {
            // Front turret (`Y = -2..+86`) + convex 5-station curved GT fastback nose (`Y = +86..+137.75`, all steps <=45°!)
            hull() {
                // Lower full-length sculpted skirt (`Z = 0.4..34.0`)
                _slice(-2.0, case_y_front,        z_bot, 33.6, 0.0, 7.0);
                // Convex fastback curve stations (strictly <=45° overhang when flipped upside-down!)
                _slice(-2.0, 134.5 + d_base_shift, 34.0,  6.0, 0.0, 6.8);
                _slice(-2.0, 127.0 + d_base_shift, 40.0, 11.0, 0.0, 6.6);
                _slice(-2.0, 116.5 + d_base_shift, 51.0, 13.0, 0.0, 6.4);
                _slice(-2.0, 104.5 + d_base_shift, 64.0, 15.0, 0.0, 6.2);
                _slice(-2.0,  93.5 + d_base_shift, 79.0,  4.0, 0.7, 6.0);
                _slice(-2.0,  89.5 + d_base_shift, 83.0,  3.0, 2.1, 5.4);
                _slice(-2.0,  86.5 + d_base_shift, 86.0,  3.0, 4.6, 4.4);
            }
        }
        // Sleek compact <=45° local `-X` pivot-head dome (`Z = 47.0..73.0`, replaces 72 mm slide chimney, 0 supports upside-down!)
        hull() {
            translate([-34.00,  -6.80, 52.80]) cube([5.50, 13.60, 14.40]);
            translate([-28.70, -12.40, 47.00]) cube([1.00, 24.80, 26.00]);
        }
        // Flush `2.65 mm` X-extruded 45° tangent outer clevis hinge ears (`-28.70..-26.05` & `+36.05..+38.70`)
        hy = is_front ? hinge_front_y : hinge_rear_y;
        hz = is_front ? hinge_front_z : hinge_rear_z;
        sy = is_front ? 1 : -1;
        for (ex = [-28.70, 36.05]) {
            translate([ex, 0, 0])
            rotate([0, 90, 0])
            linear_extrude(height=2.65, convexity=4)
            hull() {
                translate([-hz, hy]) circle(d=10.60, $fn=36);
                translate([-(hz + 11.50), hy - sy * 5.20]) square([4.00, 4.80], center=true);
                translate([-(hz + 6.50),  hy - sy * 4.00]) square([4.00, 4.80], center=true);
            }
        }
    }
}

module _clamshell_inner_cavity() {
    in_x_neg = 26.30; // +0.30 mm clear of -26.00 pillar cheek
    in_x_pos = 36.30; // +0.30 mm clear of +36.00 base lugs & +35.27 pivot locknut

    module _in_slice(y0, y1, z0, h, ix, cr) {
        translate([-(in_x_neg - ix), y0, z0])
            rbox([(in_x_neg + in_x_pos) - 2*ix, y1 - y0, h], r=cr);
    }

    union() {
        // Matching sculpted inner cavity (maintains >=2.4 mm uniform wall thickness & 4.0 mm roof, 0 supports upside-down!)
        hull() {
            _in_slice(case_y_rear + 2.6, case_y_front - 2.6,  -eps, 33.0, 0.0, 4.6);
            _in_slice(case_y_rear + 2.6, 131.0 + d_base_shift, 33.0,  6.0, 0.0, 4.4);
            _in_slice(case_y_rear + 2.6, 123.5 + d_base_shift, 39.0, 11.0, 0.0, 4.2);
            _in_slice(case_y_rear + 2.6, 113.0 + d_base_shift, 50.0, 13.0, 0.0, 4.0);
            _in_slice(case_y_rear + 2.6, 101.0 + d_base_shift, 63.0, 16.0, 0.0, 3.8);
            _in_slice(case_y_rear + 3.0,  90.0 + d_base_shift, 79.0,  3.5, 0.5, 3.6);
            _in_slice(case_y_rear + 4.4,  86.0 + d_base_shift, 82.5,  2.5, 1.8, 3.2);
        }
        // Matching compact <=45° local `-X` internal dome pocket for Ø11.11 mm pivot shoulder-screw head (`X = -31.56`)
        hull() {
            translate([-31.80, -6.20, 53.60]) cube([5.70, 12.40, 12.80]);
            translate([-26.30, -9.80, 49.80]) cube([0.40, 19.60, 20.40]);
        }
    }
}

module _clamshell_magnet_bosses(is_front=true) {
    // 4x internal magnet bosses right at Y = 0 (45° tapered into walls so they print upside-down with 0 supports!)
    // Positions strictly clear of aluminum pillars (Z<=78.08 at ±26.0) & Ø20.8 gate slot (X=±10.4):
    //   1. (-19.5, Z=81.5) top-left  2. (+18.0, Z=81.5) top-right-inner
    //   3. (+31.0, Z=81.5) top-far   4. (+31.0, Z=38.0) mid-far
    sy = is_front ? 1 : -1;
    y0 = is_front ? 0.15 : -8.15;
    // Upper bosses anchored to Z = 85.0 roof (`Z >= 78.50`, strictly clear above Z = 78.08 aluminum pillars!)
    for (mx = [-19.50, 18.00, 31.00]) {
        hull() {
            translate([mx - 4.6, y0, 78.50]) cube([9.2, 8.0, 7.5]);
            translate([mx - 5.2, is_front ? 0.15 : -13.15, 84.50]) cube([10.4, 13.0, 2.0]);
        }
    }
    // Mid-far boss anchored to `+36.30` inner wall with 45° gusset toward roof (`Z = 38 -> 48`)
    hull() {
        translate([26.80, y0, 33.40]) cube([10.0, 8.0, 9.2]);
        translate([34.50, is_front ? 0.15 : -13.15, 33.40]) cube([2.5, 13.0, 16.0]);
    }
}

module _part_case_half(is_front=true) {
    y_split_gap = 0.15; // 0.30 mm total seam gap at Y = 0 for crisp magnetic closure
    hy = is_front ? hinge_front_y : hinge_rear_y;
    hz = is_front ? hinge_front_z : hinge_rear_z;

    difference() {
        union() {
            intersection() {
                difference() {
                    _clamshell_outer_body(is_front=is_front);
                    _clamshell_inner_cavity();
                }
                // Clean half-space clip at Y = ±0.15 mm
                if (is_front)
                    translate([-50, y_split_gap, -10]) cube([110, 200, 120]);
                else
                    translate([-50, -120, -10]) cube([110, 120 - y_split_gap, 120]);
            }
            // Add internal magnet bosses (clipped to this half)
            intersection() {
                _clamshell_magnet_bosses(is_front=is_front);
                if (is_front)
                    translate([-50, y_split_gap, -10]) cube([110, 200, 120]);
                else
                    translate([-50, -120, -10]) cube([110, 120 - y_split_gap, 120]);
            }
            // 2x 45° self-centering alignment cones embedded directly in the 4.0 mm top roof (`Z = 87.0`) flanking the gate slot!
            if (is_front) {
                for (ax = [-14.50, 14.50]) {
                    translate([ax, y_split_gap + 0.5, 87.00])
                        rotate([90, 0, 0]) cylinder(d1=3.6, d2=1.2, h=2.2, $fn=24);
                }
            }
        }

        // 1. Non-Impact ±14.15° Clearance Slot in Roof (`20.80 mm` wide for exposed brass hex!)
        hull() {
            for (sa = [-gate_slot_deg, gate_slot_deg]) {
                translate([0, 0, pivot_z])
                    rotate([-sa, 0, 0])
                    translate([0, 0, 18.0])
                    cylinder(d=20.80, h=26.0, $fn=48);
            }
        }
        hull() {
            for (sa = [-gate_slot_deg, gate_slot_deg]) {
                translate([0, 0, clamshell_z_top - 0.9])
                    translate([0, (clamshell_z_top - pivot_z) * tan(sa), 0])
                    cylinder(d1=20.80, d2=22.60, h=1.1, $fn=36);
            }
        }

        // 2. 4x Flush Ø6x3mm Magnet Pockets facing Y = 0
        for (mp = [[-19.50, 82.10], [18.00, 82.10], [31.00, 82.10], [31.00, 38.00]]) {
            translate([mp[0], is_front ? (y_split_gap - 0.2) : -(y_split_gap + case_mag_h), mp[1]])
                rotate([-90, 0, 0])
                    cylinder(d=case_mag_d, h=case_mag_h + 0.2, $fn=32);
        }

        // 3. Mating alignment dimples in rear half roof (+0.25 mm clearance)
        if (!is_front) {
            for (ax = [-14.50, 14.50]) {
                translate([ax, -(y_split_gap - 0.1), 87.00])
                    rotate([90, 0, 0]) cylinder(d1=4.1, d2=1.7, h=2.1, $fn=24);
            }
        }

        // 4. Rear M8 Ear + Bolt-Head Rounded Swing-Arch (rear) OR Straight Micro-USB Open U-Slot + Hinge Lug Reliefs (front)
        if (!is_front) {
            // Smooth rounded arch (`27.6 mm` wide, `R = 13.8 mm` centered @ `Z = 16.5 mm`, peak `Z = 30.3 mm`):
            // Clears both the `26 mm` rear M8 ear (`Z_swept = 20.5`) & `Ø14.8 mm` M8 bolt head (`Z_swept = 23.9`) across full 0°..90° swing!
            hull() {
                translate([-13.80, case_y_rear - 1.5, -eps]) cube([27.60, 6.0, 16.50]);
                translate([0, case_y_rear - 1.5, 16.50]) rotate([-90, 0, 0]) cylinder(r=13.80, h=6.0, $fn=48);
            }
            for (lx = [-26.05, 27.90])
                translate([lx, case_y_rear - 6.0, -eps]) cube([8.15, 14.0, 12.20]);
            // Trim narrow 4.1 mm dangling tab between -X hinge lug (-17.90) & M8 arch (-13.80) cleanly up to Z = 12.20!
            translate([-18.50, case_y_rear - 2.0, -eps]) cube([5.50, 6.0, 12.20]);
        } else {
            // Neat front Micro-USB port arch (`X = -25.90..-10.35, Z = 0..28.15 mm`, fastback roof stays 100% solid!)
            translate([-25.90, case_y_front - 5.5, -eps]) cube([15.55, 7.0, 28.15]);
            // Trim bottom of front wall cleanly at hinge axis (`Z = 6.0 mm`) so nothing below hinge swings inward into `base_electronics`!
            translate([-26.05, case_y_front - 4.0, -eps]) cube([62.10, 6.0, 6.20]);
            for (lx = [-26.05, 27.90])
                translate([lx, case_y_front - 7.5, -eps]) cube([8.15, 13.5, 15.50]);
        }

        // 5. Outer M3 Fixed-Axle Free-Running Pivot Bores (`Ø3.60 mm` oversized so lid rotates freely on fixed M3 screw!)
        for (ex = [-27.38, 37.38]) {
            translate([ex, hy, hz]) teardrop_x(d=3.60, h=5.0, up=-1);
        }

        // 6. Recessed `-` (front) / `+` (rear) Shift Indicators on Top Deck (0.6 mm deep)
        if (is_front) {
            translate([-4.5, 35.0, clamshell_z_top - 0.6]) cube([9.0, 2.2, 0.8]);
        } else {
            translate([-4.5, -37.2, clamshell_z_top - 0.6]) cube([9.0, 2.2, 0.8]);
            translate([-1.1, -40.6, clamshell_z_top - 0.6]) cube([2.2, 9.0, 0.8]);
        }

        // Keep hinge ears strictly above Z = 0.20 mm so they never scrape the extrusion!
        translate([-50, -120, -15]) cube([110, 300, 15.20]);
    }
}

module part_case_rear()  { _part_case_half(is_front=false); }
module part_case_front() { _part_case_half(is_front=true);  }

module part_case_clamshell_assembled(open_deg=0) {
    // Visualizes both halves closed (open_deg=0) or hinged open (e.g. open_deg=85) around real M3 hinge axes!
    translate([0, hinge_rear_y, hinge_rear_z])
        rotate([open_deg, 0, 0])
            translate([0, -hinge_rear_y, -hinge_rear_z])
                color([0.18, 0.22, 0.30]) part_case_rear();
    translate([0, hinge_front_y, hinge_front_z])
        rotate([-open_deg, 0, 0])
            translate([0, -hinge_front_y, -hinge_front_z])
                color([0.14, 0.26, 0.36]) part_case_front();
}

