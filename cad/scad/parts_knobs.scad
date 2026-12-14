// ============================================================================
// PART 5: Motorsport Barrel Knob (Zero-Wire-Twist Axial Hex Socket for 50785K92!)
// ============================================================================
module part_knob() {
    bezel_seat_d = btn_mount_d + 3.6;
    dish_top_d   = max(26.8, bezel_seat_d + 4.2);
    z_cpl_top    = cpl_top_z0 + cpl_len + 0.10; // 242.85 mm ceiling above upper 50785K92

    difference() {
        union() {
            translate([0, 0, knob_z0])
                cylinder(d1=25.8, d2=28.4, h=14.0);
            translate([0, 0, knob_z0 + 14.0])
                cylinder(d1=28.4, d2=36.5, h=16.0);
            translate([0, 0, knob_z0 + 30.0])
                cylinder(d=36.5, h=65.0);
            translate([0, 0, knob_z0 + 95.0])
                cylinder(d1=36.5, d2=31.5, h=12.0);
        }

        // Top thumb-button flush dish & thread bore
        translate([0, 0, knob_z0 + knob_h - 2.8])
            cylinder(d1=bezel_seat_d, d2=dish_top_d, h=2.9);

        translate([0, 0, knob_z0 + knob_h - 9.8])
            metric_thread_bore(d_major=btn_mount_d + 0.25, pitch=btn_pitch, length=7.3);

        // Internal button body chamber (`Z = 259.75 .. 274.40 mm`) + 45° Hourglass Axial-Stop & Wire Funnel (`ZERO supports!`)
        //   - Tapers IN at exact 45° (`19.50 -> Ø14.20 mm`) so BOTH `15.88 mm` (5/8") AND `16.51 mm` brass couplings positively bottom out,
        //     then flares OUT at exact 45° (`Ø14.20 -> Ø23.0 mm`) into the button solder cavity below the `Z = 260.20 mm` button barrel!
        translate([0, 0, 259.75])
            cylinder(d=23.0, h=14.65);
        translate([0, 0, 255.40])
            cylinder(d1=14.20, d2=23.0, h=4.40);
        translate([0, 0, z_cpl_top - 0.05])
            cylinder(d1=19.50, d2=14.20, h=2.75);

        // Zero-Wire-Twist Multi-Lot Hex Chimney (`16.85 mm` AF base = `d = 19.46 mm, $fn=6` + 6x `16.02 mm` AF crush ribs @ top `22 mm`!)
        //   - Fits BOTH `5/8"` (`15.88 mm`) catalog lots AND `16.51 mm` STEP lots without binding down the long skirt,
        //     while the rear `M3` SHCS lock screw + captive M3 hex nut locks any lot dead-tight against the opposite hex walls!
        difference() {
            translate([0, 0, knob_z0 - eps])
                cylinder(d=19.46, h=(z_cpl_top - knob_z0) + eps, $fn=6);
            for (ang_r = [30, 90, 150, 210, 270, 330]) {
                rotate([0, 0, ang_r])
                hull() {
                    translate([8.01, -0.70, cpl_top_z0 + 2.50])
                        cube([0.85, 1.40, cpl_len - 3.00]);
                    translate([8.45, -0.70, cpl_top_z0 + 0.20])
                        cube([0.42, 1.40, 0.50]);
                }
            }
        }

        // Flush Rear `M3` SHCS Axial Lock-Screw Bore + Captive M3 Hex Nut Slot @ `Z = 241.40 mm` (bears directly on `-Y` flat of `50785K92`!)
        translate([0, -13.0, 241.40])
            teardrop_y(d=3.4, h=14.0);
        translate([0, -16.8, 241.40])
            teardrop_y(d=6.2, h=4.4);
        translate([-2.85, -13.2, 238.00])
            cube([5.70, 2.60, 9.40]);
    }
}

// ============================================================================
// PART 5B: Alternate Barrel Knob Variant for 24 mm Arcade Pushbutton (M24 x 2.0, 26 mm Deep)
// ============================================================================
module part_knob_24mm_arcade() {
    // Tailored to standard 24 mm illuminated/momentary arcade pushbuttons (M24 x P=2.0 mm thread,
    // Ø27.6 mm bezel, Ø19.6 mm cap, 26.0 mm total depth below bezel including 2.8 mm quick-connect lugs).
    // Drops onto the exact same upper 50785K92 brass hex coupling & rear M3 SHCS lock as `knob.stl`!
    knob_h_24    = 116.00; // Top deck @ Z = 293.00 mm (+9.0 mm taller for 26.0 mm button + wire clearance)
    z_cpl_top    = cpl_top_z0 + cpl_len + 0.10; // 252.70 mm ceiling above upper 50785K92

    difference() {
        union() {
            translate([0, 0, knob_z0])
                cylinder(d1=25.8, d2=28.4, h=14.0);
            translate([0, 0, knob_z0 + 14.0])
                cylinder(d1=28.4, d2=36.5, h=16.0);
            translate([0, 0, knob_z0 + 30.0])
                cylinder(d=36.5, h=74.0);
            translate([0, 0, knob_z0 + 104.0])
                cylinder(d1=36.5, d2=33.8, h=12.0);
        }

        // Top bezel flush dish (`Ø28.2 -> Ø30.2 mm` frames Ø27.6 mm rounded arcade bezel)
        translate([0, 0, knob_z0 + knob_h_24 - 2.4])
            cylinder(d1=28.2, d2=30.2, h=2.5);

        // Coarse M24 x 2.0 mm internal printed threads (`11.0 mm` = 5.5 full turns, zero locknut required!)
        translate([0, 0, knob_z0 + knob_h_24 - 13.2])
            metric_thread_bore(d_major=24.35, pitch=2.0, length=11.0);

        // Deep internal button & 2.8 mm lug chamber (`Z = 260.90..280.20 mm`, clears 26.0 mm button by +3.70 mm!)
        // + Support-free 45° hourglass axial-stop & wire funnel (`Ø19.50 -> Ø14.20 -> Ø25.20 mm`)
        translate([0, 0, 260.90])
            cylinder(d=25.20, h=19.30);
        translate([0, 0, 255.40])
            cylinder(d1=14.20, d2=25.20, h=5.55);
        translate([0, 0, z_cpl_top - 0.05])
            cylinder(d1=19.50, d2=14.20, h=2.75);

        // Zero-Wire-Twist Multi-Lot Hex Chimney (`16.85 mm` AF + 6x `16.02 mm` AF crush ribs)
        difference() {
            translate([0, 0, knob_z0 - eps])
                cylinder(d=19.46, h=(z_cpl_top - knob_z0) + eps, $fn=6);
            for (ang_r = [30, 90, 150, 210, 270, 330]) {
                rotate([0, 0, ang_r])
                hull() {
                    translate([8.01, -0.70, cpl_top_z0 + 2.50])
                        cube([0.85, 1.40, cpl_len - 3.00]);
                    translate([8.45, -0.70, cpl_top_z0 + 0.20])
                        cube([0.42, 1.40, 0.50]);
                }
            }
        }

        // Flush Rear `M3` SHCS Axial Lock-Screw Bore + Captive M3 Hex Nut Slot @ `Z = 241.40 mm`
        translate([0, -13.0, 241.40])
            teardrop_y(d=3.4, h=14.0);
        translate([0, -16.8, 241.40])
            teardrop_y(d=6.2, h=4.4);
        translate([-2.85, -13.2, 238.00])
            cube([5.70, 2.60, 9.40]);
    }
}

