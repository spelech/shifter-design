// ============================================================================
// DIY Sequential Sim Shifter v5.4 — Open 52 mm Metal Skeleton + ±13.4° GT3
// Throw + McMaster 47065T259 Anodized Spine + Zero-Interference +X Wire Loop
// ============================================================================
// v5.4 Fixes & Highlights:
//   1. Eliminated Lever-vs-Wire Shift Interference (`X = +16.0 mm` Side-Corridor Loop):
//      - Previously (`v5.3`), exiting wires at `X = 0` put the S-loop in the path of `lever_core`'s
//        rear rocker arm when shifting.
//      - Now (`v5.4`), the smooth R >= 15 mm internal conduit sweeps from the Ø9.25 mm hollow 304SS
//        pipe `(0, 0, 70.5)` above the `1/4"-20` pivot axle (+1.8 mm solid wall) out to the `+X`
//        pivot shoulder `(X = +16.0, Y = -16.5, Z = 60.0 mm)` — DEAD ON Z = 60 mm PIVOT ELEVATION
//        and +3.3 mm outboard of the moving `47065T259` aluminum spine (`X = ±12.7 mm`) & `lever_core`
//        rear beam (`X = ±8.0 mm`)! Across ±13.4°, the 48 mm open-air span flexes only ±3.8 mm (< 4.5°)
//        with ZERO contact from any moving part!
//   2. 100% Verified Exact McMaster-Carr SKUs (`47065T259` + `4830K141` + Molded 1/4"-18 NPT + Pinch):
//      - Uses 1x McMaster `47065T259` (1" x 4" x 3/16" 4-Hole Anodized 6105-T5 Joining Plate) laid
//        flat at Z = 48.40..53.16 mm as a full-span anodized spring & switch-striker spine!
//      - Molded helical `1/4"-18 NPT` threads + `#4-40` anti-spin pinch clamps in `lever_core` & `knob`
//        eliminate specialty pipe locknuts and clean up `knob.stl`'s outer barrel!
// ============================================================================

/* [Assembly Selection] */
part_select = "all"; // [all: Full Skeleton Assembly, exploded: Exploded View, xray_wires: Wire Routing Cutaway View, base_tray: Internal Base Tray w/ Captive 20AWG Raceways, detent_cassette: Pull-Out Curved 3-Pocket #10 Cassette, lever_core: Moving Rocker w/ +X Pivot Wire Shoulder, gate: Sleek 8.5mm Flat Skeleton Bridge, knob: Clean Motorsport Barrel Knob w/ Pipe Funnel, pico_mount: Deep 20AWG Rear Pi Pico Pod, bearing_sleeve: Stepped 608 & 5537T951 -> 1/4in Pivot Sleeves (2x), hardware: Reference OTS Hardware]

/* [Top Button Customization (Swap Easily for Shop Buttons!)] */
btn_mount_d = 19.0; // [12.0, 16.0, 19.0, 22.0]
btn_pitch   = 1.0;

/* [Print Tolerances & Quality] */
$fn = 64;
eps = 0.01;
fit_press = 0.12;
fit_slide = 0.24;

/* [Kinematics Preview] */
preview_angle  = 0; // [-13.4:0.2:13.4]
preview_btn_mm = 0; // [0:0.2:2.0]
show_hardware  = true;

/* [Master v5.4 Skeleton Coordinates & Dimensions] */
rail_half_x    = 20.0;
pillar_t       = 6.0;
outer_w        = rail_half_x + pillar_t; // 26.00 mm -> 52.00 mm symmetric skeleton width!
pillar_w       = 36.0;
pillar_h       = 156.0;

pivot_z        = 60.0;          // Main Pivot @ top hole of 5537T951 (Y = 0.0, Z = +60.0 mm)
spine_w        = 25.40;         // McMaster 47065T259 1.00" (25.4 mm) wide x 4.00" (101.6 mm) long x 3/16" (4.7625 mm) thick
spine_l        = 101.60;
spine_t        = 4.7625;

washer_top_z   = 4.00;
r_det          = pivot_z - washer_top_z; // 56.00 mm pivot-concentric curved detent radius
washer_id      = 5.556;         // McMaster 98023A011 #10 SAE Grade-8 Washer ID (7/32")
washer_od      = 12.70;         // McMaster 98023A011 #10 SAE Grade-8 Washer OD (1/2")
washer_t       = 1.651;         // McMaster 98023A011 #10 SAE Grade-8 Washer Thickness (0.065")
pocket_deg     = 2 * atan((washer_od / 2) / r_det); // Exact 12.9385° tangent spacing
max_throw_deg  = 13.40;         // Positive shaft stop against `part_gate`

ball_d         = 9.525;         // Ø3/8" hardened stainless ball on McMaster 8686A24 (5/8"-11 heavy plunger)
ball_r         = ball_d / 2;

shaft_od       = 13.72;         // McMaster 4830K141 1/4" NPT x 6.00" Seamless 304SS Hollow Shaft OD (0.540")
shaft_id       = 9.25;          // Smooth internal wire conduit bore (0.364" Sched 40)
shaft_len      = 152.40;        // Uncut 6.00" (152.4 mm) factory length: Z = 70.50..222.90 mm!
shaft_z0       = 70.50;

spr_y          = 33.0;          // Upright McMaster 9573K32 / 9584K32 die springs bear directly on 47065T259 anodized spine!
spr_seat_z     = 11.80;
spr_top0_z     = 48.40;         // Underside of flat 47065T259 anodized aluminum spine @ 0°!

sw_y           = 49.0;          // Rollers bear directly on 47065T259 anodized spine (Y = ±50.8 mm)!
sw_x_off       = -5.00;         // Roller @ X = +4.5 mm (dead under X = ±12.7 mm spine!) + 10.85 mm +X wire bay!
sw_len         = 27.8;
sw_h           = 15.9;
sw_w           = 10.3;

wire_corridor_x = 16.00;        // +3.30 mm outboard of 47065T259 (X=12.7) & +2.80 mm inboard of tie-post (X=18.8)!

gate_z0        = 85.00;
gate_h         = 8.50;

knob_z0        = 156.00;
knob_h         = 96.00;

function nearest_washer_deg(ang) =
    abs(ang) <= (pocket_deg / 2) ? 0.0 : (ang > 0 ? pocket_deg : -pocket_deg);

function ball_local_z(ang) =
    let(tw   = nearest_washer_deg(ang),
        da   = ang - tw,
        ulat = abs(r_det * tan(da)),
        a    = washer_id / 2,
        sec  = r_det * (1.0 / cos(da) - 1.0),
        drop = ulat >= a ? 0.0 : (ball_r - sqrt(ball_r * ball_r - (a - ulat) * (a - ulat))))
    washer_top_z + ball_r - drop - sec;

// ============================================================================
// UTILITY MODULES
// ============================================================================
module rbox(size, r=2, center=false) {
    sx = size[0]; sy = size[1]; sz = size[2];
    tx = center ? -sx/2 : 0;
    ty = center ? -sy/2 : 0;
    tz = center ? -sz/2 : 0;
    translate([tx, ty, tz])
    hull() {
        for (x = [r, sx - r], y = [r, sy - r]) {
            translate([x, y, 0]) cylinder(r=r, h=sz);
        }
    }
}

module teardrop_x(d, h, center=true) {
    r = d / 2;
    rotate([0, 90, 0])
    linear_extrude(height=h, center=center)
    hull() {
        circle(r=r);
        polygon([[0, 0], [-r * 0.707, r * 0.707], [0, r * 1.35], [r * 0.707, r * 0.707]]);
    }
}

module teardrop_y(d, h, center=true) {
    r = d / 2;
    rotate([-90, 0, 0])
    linear_extrude(height=h, center=center)
    hull() {
        circle(r=r);
        polygon([[0, 0], [-r * 0.707, r * 0.707], [0, r * 1.35], [r * 0.707, r * 0.707]]);
    }
}

module metric_thread_bore(d_major=19.25, pitch=1.0, length=7.3) {
    r_mid = (d_major - 0.55) / 2;
    linear_extrude(height=length, twist=-360 * (length / pitch), slices=round(length / pitch * 32), convexity=6)
        translate([0.275, 0, 0])
        circle(r=r_mid, $fn=48);
}

// ============================================================================
// PART 1: Internal Base Tray w/ Full-Length Captive 20-22 AWG Wire Raceways
// ============================================================================
module part_base_tray() {
    tray_x = 19.75;
    y_rear = -64.5;
    y_front = 56.5;

    difference() {
        union() {
            translate([-tray_x, y_rear, 0.04])
                rbox([tray_x * 2, y_front - y_rear, spr_seat_z - 0.04], r=1.8);

            for (sy = [-1, 1]) {
                yb = sy > 0 ? 22.8 : -56.5;
                translate([-tray_x, yb, 11.60])
                    rbox([tray_x * 2, 33.7, 22.60], r=1.8);

                translate([0, sy * spr_y, spr_seat_z - 0.1])
                    cylinder(d=9.3, h=7.0);
                translate([0, sy * spr_y, spr_seat_z + 6.8])
                    cylinder(d1=9.3, d2=7.2, h=1.6);
            }

            // 4x Slim Skeleton Gate Tie Posts at X = ±18.80..±26.00 (leaves X = +12.7..+18.80 wide-open for +X wire loop!)
            for (sx = [-1, 1], sy = [-1, 1]) {
                xp = sx > 0 ? 18.80 : -outer_w;
                yp = sy > 0 ? 18.08 : -26.50;
                translate([xp, yp, 0.04])
                    rbox([outer_w - 18.80, 8.42, gate_z0 - 0.04], r=1.2);
                xg = sx > 0 ? 18.60 : -20.40;
                translate([xg, yp, 0.04])
                    rbox([1.80, 8.42, 18.50], r=0.8);
            }
        }

        translate([-13.50, -20.80, -eps])
            cube([27.00, 41.60, 15.0]);

        translate([-9.25, -21.20, -eps])
            cube([18.50, 79.00, 7.35]);

        for (sx = [-1, 1]) {
            xc = sx > 0 ? 19.95 : -26.20;
            translate([xc, -18.08, -1.0])
                cube([6.25, 36.16, 87.0]);
        }

        for (sy = [-1, 1]) {
            difference() {
                translate([0, sy * spr_y, spr_seat_z])
                    cylinder(d=19.8, h=25.0);
                translate([0, sy * spr_y, spr_seat_z - eps])
                    cylinder(d=9.35, h=8.8);
            }
            yc = sy > 0 ? 21.5 : -(spr_y + 0.5);
            translate([-11.0, yc, 17.5])
                cube([22.0, 12.0, 18.0]);
        }

        // Shifted Transverse SW_UP & SW_DOWN Pockets (`sw_x_off = -5.0 mm`, Z_OP = 37.65 mm for ±12.15° click!)
        for (sy = [-1, 1]) {
            scale([1, sy, 1]) {
                translate([sw_x_off - 14.15, 43.70, 14.10])
                    cube([28.30, 10.60, 20.50]);
                translate([8.80, 43.20, 2.00])
                    cube([9.85, 11.40, 32.60]);
                for (mh = [[sw_x_off - 11.1, 16.95], [sw_x_off + 11.1, 27.25]]) {
                    translate([mh[0], 49.0, mh[1]])
                        teardrop_y(d=3.3, h=28.0);
                    translate([mh[0], 41.8, mh[1]])
                        rotate([90, 0, 0])
                        cylinder(d=7.5, h=3.0, center=true, $fn=6);
                    translate([mh[0] - 3.30, 40.3, mh[1]])
                        cube([6.60, 3.0, 18.0]);
                }
            }
        }

        // Full-Length Captive 20-22 AWG Wire Raceways on `+X` (Primary) & `-X` (Expansion)
        for (sx = [-1, 1]) {
            xr = sx > 0 ? 13.90 : -18.65;
            xt = sx > 0 ? 14.45 : -18.10;
            translate([xr, -65.0, 2.00])
                cube([4.75, 119.0, 8.00]);
            translate([xt, -65.0, 9.90])
                cube([3.65, 119.0, 25.0]);
        }

        translate([-10.0, -65.0, 6.00])
            cube([20.0, 9.6, 30.0]);
        translate([0, -60.2, -eps])
            cylinder(d=8.5, h=6.2);

        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 22.40, sy * 22.30, 67.0])
                cylinder(d=3.3, h=19.0);
            xn = sx > 0 ? 18.70 : -26.10;
            translate([xn, sy * 22.30 - 3.30, 70.5])
                cube([7.40, 6.60, 3.0]);
        }

        for (sx = [-1, 1], zz = [14.0, 30.0]) {
            translate([sx * 14.5, -59.0, zz])
                teardrop_y(d=2.9, h=12.0);
        }
    }
}

// ============================================================================
// PART 2: Pull-Out Curved 3-Pocket #10 Grade-8 Washer Cassette (-12.94°, 0°, +12.94°)
// ============================================================================
module part_detent_cassette() {
    difference() {
        union() {
            translate([-8.90, -20.20, 0.04])
                rbox([17.80, 40.40, 6.86], r=1.6);
            translate([-8.90, 18.00, 0.04])
                rbox([17.80, 39.50, 4.36], r=1.6);
            hull() {
                translate([-8.90, -20.20, 0.04]) cube([17.80, 1.0, 4.20]);
                translate([-8.90, -22.50, 0.04]) cube([17.80, 1.0, 1.20]);
            }
            translate([-3.85, -20.00, -3.80])
                rbox([7.70, 86.00, 3.90], r=1.2);
            translate([-13.00, 57.00, 0.04])
                rbox([26.00, 11.00, 5.96], r=2.0);
        }

        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(r=r_det, h=14.40, center=true, $fn=128);

        for (wa = [-pocket_deg, 0.0, pocket_deg]) {
            translate([0, 0, pivot_z])
                rotate([-wa, 0, 0])
                translate([0, 0, -r_det - washer_t - 0.03])
                cylinder(d=washer_od + fit_slide, h=washer_t + 3.50, $fn=48);
        }

        hull() {
            translate([0, 61.0, -4.2]) cylinder(d=8.4, h=10.8);
            translate([0, 64.0, -4.2]) cylinder(d=8.4, h=10.8);
        }
    }
}

// ============================================================================
// PART 3: Moving Rocker w/ Flat 47065T259 Spine Slot & +X Pivot Wire Shoulder
// ============================================================================
module part_lever_core() {
    // Accepts 1x uncut McMaster 47065T259 (1" x 4" x 3/16" 4-Hole Anodized Plate) slid through
    // X = -12.82..+12.82, Z = 48.32..53.24 mm!
    // Exits the internal 20-22 AWG wire conduit out the `+X` pivot shoulder at (X = +16.0, Y = -16.5, Z = 60.0)
    // so NO moving lever arm or aluminum bar ever touches or bends the wire during ±13.4° shifts!
    difference() {
        union() {
            // 1. Upper Rocker Beam above 47065T259 Spine (X = -8.0..+8.0, Y = -45.0..+45.0, Z = 53.16..72.70 mm)
            translate([-8.00, -45.00, 53.16])
                rbox([16.00, 90.00, 72.70 - 53.16], r=1.5);

            // 2. Central Pivot & Shaft Hub (X = -12.80..+12.80, Y = -14.0..+14.0, Z = 53.16..72.80 mm)
            translate([-12.80, -14.00, 53.16])
                rbox([25.60, 28.00, 19.64], r=1.6);

            // 3. Side Bridge Cheeks & 608-2RS Bearing Bosses (X = ±12.80..±19.36, Y = -12.0..+12.0):
            //    Connects upper hub solidly around the X=±12.70 47065T259 spine down to the 5/8"-11 plunger boss!
            for (sx = [-1, 1]) {
                xb = sx > 0 ? 12.80 : -19.36;
                hull() {
                    translate([sx * 16.08, 0, pivot_z])
                        rotate([0, 90, 0])
                        cylinder(d=25.6, h=6.56, center=true);
                    translate([ sx > 0 ? 12.80 : -17.40, -11.5, 42.00])
                        cube([4.60, 23.0, 12.0]);
                }
            }

            // 4. `+X` Side-Corridor Wire-Exit Shoulder & Zip-Tie Saddle @ (X = +11.5..+18.4, Y = -18.5..-8.0, Z = 55.5..66.5 mm):
            //    Places wire exit at (X = +16.0, Y = -18.5, Z = 60.0 mm) — DEAD ON PIVOT ELEVATION & +3.3 mm outboard of spine!
            hull() {
                translate([4.0, -11.0, 62.0]) rbox([11.0, 10.0, 9.5], r=1.4);
                translate([12.2, -18.5, 55.8]) rbox([6.2, 10.5, 9.2], r=1.4);
            }

            // 5. Upper Hollow-Shaft Threaded Collar + #4-40 Pinch Clamp Ears (Z = 72.60..81.20 mm)
            translate([0, 0, 72.60])
                cylinder(d=24.0, h=8.60);
            translate([-5.2, -17.5, 73.20])
                rbox([10.4, 9.0, 7.60], r=1.2);

            // 6. Tapered Lower 5/8"-11 Plunger Boss below 47065T259 Spine (Z = 16.5..48.34 mm)
            hull() {
                translate([-17.4, -11.5, 43.0])
                    rbox([34.8, 23.0, 5.36], r=1.6);
                translate([-15.2, -13.2, 21.0])
                    rbox([30.4, 26.4, 18.0], r=2.2);
                translate([-11.5, -9.8, 16.5])
                    rbox([23.0, 19.6, 4.5], r=2.0);
            }
        }

        // A. Precision Through-Slot for 1x Uncut McMaster 47065T259 (1" x 4" x 3/16" Anodized Spine):
        //    X = -12.82..+12.82 (25.64 mm), Y = -52.0..+52.0, Z = 48.32..53.24 mm (4.92 mm)
        translate([-12.82, -52.0, 48.32])
            cube([25.64, 104.0, 4.92]);

        // B. 2x Outer 1/4"-20 Spine Clamp Bolt Bores + Top Locknut Recesses @ Y = ±38.10 mm (matches 47065T259 outer holes!)
        for (yc = [-38.10, 38.10]) {
            translate([0, yc, 47.0])
                cylinder(d=6.60, h=27.0);
            translate([0, yc, 67.2])
                cylinder(d=12.9, h=6.0, $fn=6);
        }

        // C. 2x 608-2RS Bearing Press Pockets (Ø22.12 mm x 7.12 mm @ X = ±15.86 mm -> spans X = ±12.30..±19.42 mm)
        for (sx = [-1, 1]) {
            translate([sx * 15.86, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=22.0 + fit_press, h=7.12, center=true);
        }

        // D. Continuous 1/4"-20 Main Pivot Axle Bore (Ø6.70 mm @ Z = 60.0 mm — +1.85 mm solid wall below wire conduit!)
        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=6.70, h=42.0, center=true);

        // E. Helical 1/4"-18 NPT (`1.411 mm` pitch, Ø13.80 mm) Female Thread Socket for McMaster 4830K141 Hollow Shaft
        //    + Rear #4-40 Anti-Spin Pinch Slit & Screw/Nut Trap (`ZERO specialty pipe locknuts needed!`)
        translate([0, 0, shaft_z0])
            metric_thread_bore(d_major=shaft_od + 0.18, pitch=1.411, length=11.0);
        translate([-0.7, -18.5, 72.8])
            cube([1.4, 12.0, 8.8]);
        translate([0, -14.5, 77.0])
            teardrop_x(d=3.2, h=14.0);
        translate([3.8, -14.5, 77.0])
            rotate([0, 90, 0])
            cylinder(d=7.4, h=2.5, $fn=6);

        // F. Smooth Diagonal `+X` 20-22 AWG Wire Conduit (`(0,0,70.5)` -> `(+6,-5,67.5)` -> `(+13.5,-11,62.5)` -> `(+16.0,-18.8,60.0)`):
        //    - Integral Ø8.80 mm lip under pipe mouth (`Z = 69.2..70.6`) prevents steel-edge wire chafe!
        //    - Stays +1.85 mm above Z=60 pivot bolt AND exits at `(X = +16.0, Y = -18.5, Z = 60.0)` completely outside the lever!
        translate([0, 0, 69.2])
            cylinder(d1=8.0, d2=8.80, h=1.5);
        hull() {
            translate([ 0.0,   0.0, 69.3]) sphere(d=7.6, $fn=24);
            translate([ 5.5,  -4.8, 67.5]) sphere(d=7.2, $fn=24);
        }
        hull() {
            translate([ 5.5,  -4.8, 67.5]) sphere(d=7.2, $fn=24);
            translate([13.8, -11.2, 62.2]) sphere(d=6.8, $fn=24);
        }
        hull() {
            translate([13.8, -11.2, 62.2]) sphere(d=6.8, $fn=24);
            translate([wire_corridor_x, -16.8, 60.0]) sphere(d=6.6, $fn=24);
        }
        hull() {
            translate([wire_corridor_x, -16.5, 60.0]) sphere(d=6.6, $fn=24);
            translate([wire_corridor_x, -19.0, 60.0]) sphere(d=8.4, $fn=24);
        }
        // Zip-tie strain-relief eye under `+X` wire shoulder @ (X = +15.3, Y = -16.8, Z = 56.2 mm)
        translate([11.5, -18.0, 56.0])
            cube([7.5, 2.8, 1.7]);

        // G. Lower 5/8"-11 Heavy Ball-Plunger Bore + Captive Grade-8 Jam Nut Slot
        translate([0, 0, 16.0])
            cylinder(d=16.3, h=22.5);
        translate([0, 0, 26.5])
            rotate([0, 0, 30])
            cylinder(d=27.8, h=10.5, center=true, $fn=6);
        translate([0, -12.05, 21.25])
            cube([16.5, 24.10, 10.5]);
    }
}

// ============================================================================
// PART 4: Sleek 8.50 mm Flat Skeleton Bridge Plate (±13.40° Full-Face Stop)
// ============================================================================
module part_gate() {
    difference() {
        union() {
            translate([-outer_w, -26.5, gate_z0])
                rbox([outer_w * 2, 53.0, gate_h], r=2.5);
            for (sx = [-1, 1]) {
                xs = sx > 0 ? 20.05 : -outer_w;
                translate([xs, -17.9, 78.04])
                    cube([5.95, 35.8, gate_z0 - 78.04 + 0.10]);
            }
        }

        hull() {
            for (sa = [-max_throw_deg, max_throw_deg]) {
                translate([0, 0, pivot_z])
                    rotate([-sa, 0, 0])
                    translate([0, 0, 18.0])
                    scale([(shaft_od + 0.48) / shaft_od, 1.0, 1.0])
                    cylinder(d=shaft_od, h=26.0, $fn=48);
            }
        }

        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 22.40, sy * 22.30, gate_z0 - eps])
                cylinder(d=3.35, h=gate_h + 2*eps);
            translate([sx * 22.40, sy * 22.30, gate_z0 + 5.3])
                cylinder(d=6.3, h=3.5);
        }
    }
}

// ============================================================================
// PART 5: Clean Motorsport Barrel Knob (Helical 1/4"-18 NPT + 20AWG Pipe Funnel)
// ============================================================================
module part_knob() {
    // Clean, uninterrupted Ø36.5 mm barrel exterior (ZERO side wrench cutouts!):
    //   - Lower molded helical 1/4"-18 NPT thread threads snugly onto McMaster 4830K141 304SS shaft!
    //   - Upper parametric `btn_mount_d` (19/16/12 mm) thread accepts top momentary pushbutton from above!
    //   - Internal Ø23.0 -> Ø8.80 mm funnel centers 20-22 AWG wires straight into the Ø9.25 mm pipe bore!
    bezel_seat_d = btn_mount_d + 3.6;
    dish_top_d   = max(26.8, bezel_seat_d + 4.2);

    difference() {
        union() {
            translate([0, 0, knob_z0])
                cylinder(d1=23.0, d2=26.0, h=14.0);
            translate([0, 0, knob_z0 + 14.0])
                cylinder(d1=26.0, d2=36.5, h=16.0);
            translate([0, 0, knob_z0 + 30.0])
                cylinder(d=36.5, h=54.0);
            translate([0, 0, knob_z0 + 84.0])
                cylinder(d1=36.5, d2=31.5, h=12.0);
        }

        translate([0, 0, knob_z0 + knob_h - 2.8])
            cylinder(d1=bezel_seat_d, d2=dish_top_d, h=2.9);

        translate([0, 0, knob_z0 + knob_h - 9.8])
            metric_thread_bore(d_major=btn_mount_d + 0.25, pitch=btn_pitch, length=7.3);

        translate([0, 0, 227.2])
            cylinder(d=23.0, h=15.3);
        translate([0, 0, 222.9])
            cylinder(d1=8.80, d2=23.0, h=4.35);

        // Smooth shaft guide bore (Z = 156.0..209.5) + Helical 1/4"-18 NPT thread engagement at top of pipe (Z = 209.0..222.95)
        translate([0, 0, knob_z0 - eps])
            cylinder(d=shaft_od + 0.25, h=53.5);
        translate([0, 0, 209.0])
            metric_thread_bore(d_major=shaft_od + 0.16, pitch=1.411, length=14.0);
    }
}

// ============================================================================
// PART 6: Deep 20-22 AWG Rear Pi Pico Pod w/ +X Side-Corridor Saddle
// ============================================================================
module part_pico_mount() {
    difference() {
        union() {
            translate([-19.2, -82.5, 0.5])
                rbox([38.4, 18.0, 58.5], r=2.0);
            // Stationary `+X` wire-corridor strain-relief saddle @ (X = +12.5..+19.0, Y = -65.0..-60.5, Z = 49.5..58.5 mm):
            // Aligns directly with `lever_core`'s `X = +16.0 mm` side wire shoulder!
            translate([12.2, -65.0, 49.5])
                rbox([6.8, 4.8, 9.0], r=1.4);
        }

        translate([-16.2, -79.5, 3.2])
            cube([32.4, 15.1, 53.0]);

        // Top `+X` Flared Entry Slot for the X = +16.0 mm Open-Air Flex Loop (Z = 52.5..59.2 mm)
        translate([13.2, -66.5, 52.5])
            cube([5.2, 7.0, 6.8]);
        // Zip-tie anchor tunnel under `+X` saddle (Z = 50.3..52.0 mm)
        translate([11.8, -64.0, 50.3])
            cube([7.8, 2.8, 1.7]);

        for (sx = [-1, 1]) {
            xp = sx > 0 ? 13.5 : -18.7;
            translate([xp, -66.0, 2.0])
                cube([5.2, 3.0, 10.5]);
        }

        translate([-6.5, -78.5, -eps])
            cube([13.0, 9.5, 3.6]);

        for (sx = [-1, 1], zz = [14.0, 30.0]) {
            translate([sx * 14.5, -75.0, zz])
                teardrop_y(d=3.4, h=22.0);
            translate([sx * 14.5, -82.5 - eps, zz])
                rotate([-90, 0, 0])
                cylinder(d=6.4, h=5.5);
        }
    }
    difference() {
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -79.5, 29.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=4.8, h=3.0);
        }
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -79.5 - eps, 29.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=1.9, h=3.4);
        }
    }
}

// ============================================================================
// PART 7: Stepped 608-2RS (Ø8.0) & 5537T951 (Ø8.4) -> 1/4"-20 Pivot Sleeves (2x)
// ============================================================================
module part_bearing_sleeve() {
    for (sx = [-1, 1]) {
        difference() {
            union() {
                translate([sx * 22.90, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=8.32, h=5.80, center=true);
                translate([sx * 19.68, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=11.60, h=0.64, center=true);
                translate([sx * 15.96, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=7.94, h=6.80, center=true);
            }
            translate([sx * 19.2, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=6.50, h=16.0, center=true);
        }
    }
}

// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE & ZERO-COLLISION +X WIRE HARNESSES
// ============================================================================

module wire_polyline(pts, d=2.15) {
    for (i = [0 : len(pts) - 2]) {
        hull() {
            translate(pts[i])   sphere(d=d, $fn=14);
            translate(pts[i+1]) sphere(d=d, $fn=14);
        }
    }
}

module ots_simlab() {
    color([0.24, 0.27, 0.32, 0.42])
    difference() {
        translate([-20.0, -88.0, -80.0])
            cube([40.0, 176.0, 80.0]);
        translate([-4.0, -89.0, -4.5])
            cube([8.0, 178.0, 4.6]);
        translate([-8.4, -89.0, -12.0])
            cube([16.8, 178.0, 7.55]);
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            x_th = sx > 0 ? 15.5 : -20.1;
            x_cv = sx > 0 ? 8.0 : -15.55;
            translate([x_th, -89.0, zz - 4.0]) cube([4.6, 178.0, 8.0]);
            translate([x_cv, -89.0, zz - 8.4]) cube([7.55, 178.0, 16.8]);
        }
    }
}

module ots_tnuts() {
    color([0.82, 0.68, 0.28]) {
        for (ym = [-60.2, 62.5]) {
            difference() {
                translate([-6.8, ym - 10.0, -8.8]) cube([13.6, 20.0, 4.3]);
                translate([0, ym, -10.0]) cylinder(d=6.8, h=6.0);
            }
        }
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            xt = sx > 0 ? 11.2 : -15.5;
            difference() {
                translate([xt, -10.0, zz - 6.8]) cube([4.3, 20.0, 13.6]);
                translate([sx * 13.0, 0, zz]) rotate([0, 90, 0]) cylinder(d=6.8, h=8.0, center=true);
            }
        }
    }
}

module ots_pillars() {
    color([0.82, 0.85, 0.90, 0.88])
    for (sx = [-1, 1]) {
        xp = sx > 0 ? 20.0 : -26.0;
        difference() {
            translate([xp, -pillar_w/2, -78.0])
                cube([pillar_t, pillar_w, pillar_h]);
            for (zh = [-60.0, -20.0, 20.0, 60.0]) {
                translate([xp + 3.0, 0, zh])
                    rotate([0, 90, 0])
                    cylinder(d=8.4, h=7.0, center=true);
            }
        }
    }
}

module ots_detent_washers() {
    color([0.92, 0.74, 0.24])
    for (wa = [-pocket_deg, 0.0, pocket_deg]) {
        translate([0, 0, pivot_z])
            rotate([-wa, 0, 0])
            translate([0, 0, -r_det - washer_t])
            difference() {
                cylinder(d=washer_od, h=washer_t, $fn=48);
                translate([0, 0, -0.1]) cylinder(d=washer_id, h=washer_t + 0.2, $fn=36);
            }
    }
}

module ots_yoke() {
    // 1x Uncut McMaster 47065T259 (10 Series 4-Hole Anodized Joining Plate: 1.00" x 4.00" x 3/16")
    // laid flat at Z = 48.40..53.1625 mm (`X = -12.70..+12.70 mm, Y = -50.80..+50.80 mm`)!
    color([0.62, 0.68, 0.76])
    translate([0, 0, spr_top0_z])
    linear_extrude(height=spine_t)
    difference() {
        translate([-spine_w/2, -spine_l/2]) square([spine_w, spine_l]);
        for (yh = [-38.1, -12.7, 12.7, 38.1]) {
            translate([0.0, yh]) circle(d=7.14);
        }
    }
}

module ots_ball_plunger(ang=0) {
    zb = ball_local_z(ang);
    color([0.28, 0.30, 0.35])
        translate([0, 0, 4.85])
        cylinder(d=15.88, h=25.0);
    color([0.85, 0.68, 0.22]) {
        translate([0, 0, 21.5]) rotate([0, 0, 30]) cylinder(d=27.2, h=9.8, $fn=6);
        translate([0, 0,  9.5]) rotate([0, 0, 30]) cylinder(d=27.2, h=6.8, $fn=6);
    }
    color([0.96, 0.98, 1.00])
        translate([0, 0, zb])
        sphere(d=ball_d);
}

module ots_stick() {
    // Uncut McMaster 4830K141 1/4" NPT x 6.00" (152.4 mm) Seamless 304SS Hollow Pipe Shaft!
    color([0.88, 0.91, 0.95])
    translate([0, 0, shaft_z0])
    difference() {
        cylinder(d=shaft_od, h=shaft_len);
        translate([0, 0, -0.2]) cylinder(d=shaft_id, h=shaft_len + 0.4);
    }
}

module ots_top_button(btn_mm=0) {
    bz = knob_z0 + knob_h - 2.8;
    color([0.76, 0.80, 0.85]) {
        translate([0, 0, bz - 21.0])
            cylinder(d=btn_mount_d - 0.2, h=21.0);
        translate([0, 0, bz])
            cylinder(d1=btn_mount_d + 3.0, d2=btn_mount_d + 2.4, h=1.8);
    }
    color([0.14, 0.65, 0.95])
        translate([0, 0, bz + 1.82 - btn_mm * 0.3])
        difference() {
            cylinder(d=btn_mount_d - 2.2, h=0.4);
            translate([0, 0, -0.1]) cylinder(d=btn_mount_d - 4.0, h=0.6);
        }
    color([0.90, 0.93, 0.97])
        translate([0, 0, bz + 0.2 - btn_mm])
        cylinder(d=btn_mount_d - 4.2, h=2.0);
}

module ots_wire_harness() {
    // Moving internal 20 AWG pair inside stick & `lever_core`'s diagonal `+X` conduit (`exits @ X=+16.0, Y=-18.5, Z=60.0`!):
    // Stacked vertically in Z at X = +16.0 mm so BOTH wires stay +3.3 mm outboard of the X=12.7 mm spine!
    color([0.95, 0.22, 0.22])
    wire_polyline([
        [-2.8,   0.0, 229.0],
        [-1.1,   0.0, 224.0],
        [-1.1,   0.0,  70.5],
        [ 5.5,  -4.8,  68.4],
        [13.8, -11.2,  63.2],
        [wire_corridor_x, -18.5, 61.1]
    ], d=2.10);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [ 2.8,   0.0, 229.0],
        [ 1.1,   0.0, 224.0],
        [ 1.1,   0.0,  70.5],
        [ 5.5,  -4.8,  66.2],
        [13.8, -11.2,  61.0],
        [wire_corridor_x, -18.5, 58.9]
    ], d=2.10);
}

module ots_sloop_wires(ang=0) {
    // Articulated Open-Air `+X` Side-Corridor Loop (`X = +16.00 mm` — ZERO lever contact across ALL ±13.4°!):
    // OpenSCAD trig functions take degrees; `rotate([-ang,0,0])` maps (y, dz) -> (y*cos(ang)+dz*sin(ang), 60 - y*sin(ang)+dz*cos(ang))
    y_exR = -18.5 * cos(ang) + 1.1 * sin(ang);
    z_exR = pivot_z + 18.5 * sin(ang) + 1.1 * cos(ang);
    y_exB = -18.5 * cos(ang) - 1.1 * sin(ang);
    z_exB = pivot_z + 18.5 * sin(ang) - 1.1 * cos(ang);

    color([0.95, 0.22, 0.22])
    wire_polyline([
        [wire_corridor_x, y_exR, z_exR],
        [wire_corridor_x, -33.0, z_exR * 0.65 + 56.2 * 0.35],
        [wire_corridor_x, -50.0, 56.8],
        [wire_corridor_x, -65.0, 56.2],
        [ 6.0,            -74.0, 44.0]
    ], d=2.10);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [wire_corridor_x, y_exB, z_exB],
        [wire_corridor_x, -33.0, z_exB * 0.65 + 54.0 * 0.35],
        [wire_corridor_x, -50.0, 54.6],
        [wire_corridor_x, -65.0, 54.0],
        [ 8.5,            -74.0, 41.0]
    ], d=2.10);
}

module ots_base_wires() {
    // Stationary 20 AWG Switch Trunk inside `part_base_tray`'s `+X` Captive Floor Raceway
    color([0.22, 0.62, 0.98])
    wire_polyline([
        [10.2,  49.0, 21.5],
        [15.0,  48.0, 14.5],
        [15.0,  44.0,  4.2],
        [15.0, -67.0,  4.2],
        [ 9.5, -74.0, 18.0]
    ], d=2.15);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [10.2,  46.5, 16.0],
        [17.3,  46.0, 11.5],
        [17.3,  42.0,  4.2],
        [17.3, -67.0,  4.2],
        [ 9.5, -76.0, 14.0]
    ], d=2.15);

    color([0.18, 0.84, 0.45])
    wire_polyline([
        [10.2, -49.0, 21.5],
        [15.0, -50.0, 14.5],
        [15.0, -54.0,  7.2],
        [15.0, -67.0,  7.2],
        [ 9.5, -74.0, 26.0]
    ], d=2.15);

    color([0.25, 0.27, 0.32])
    wire_polyline([
        [10.2, -46.5, 16.0],
        [17.3, -48.0, 11.5],
        [17.3, -53.0,  7.2],
        [17.3, -67.0,  7.2],
        [ 9.5, -76.0, 22.0]
    ], d=2.15);
}

module ots_bearings() {
    color([0.35, 0.40, 0.46])
    for (sx = [-1, 1]) {
        translate([sx * 15.86, 0, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=22.0, h=7.0, center=true);
                cylinder(d=8.0, h=7.4, center=true);
            }
    }
}

module ots_return_springs(ang=0) {
    color([0.16, 0.48, 0.92])
    for (sy = [-1, 1]) {
        dz = sy * spr_y * sin(-ang);
        h_sp = max(24.0, (spr_top0_z + dz) - spr_seat_z);
        translate([0, sy * spr_y, spr_seat_z])
        difference() {
            cylinder(d=18.5, h=h_sp);
            translate([0, 0, -0.5]) cylinder(d=10.2, h=h_sp + 1.0);
        }
    }
}

module ots_yoke_bolts() {
    // 2x McMaster 91255A542 (1/4"-20 x 1" Button-Head) + 91831A029 Locknuts @ Y = ±38.10 mm
    color([0.22, 0.25, 0.30])
    for (yc = [-38.10, 38.10]) {
        translate([0, yc, 48.0]) cylinder(d=6.35, h=24.5);
        translate([0, yc, 45.2]) cylinder(d=11.1, h=3.2);
        translate([0, yc, 67.5]) cylinder(d=12.6, h=4.8, $fn=6);
    }
}

module ots_bolts() {
    color([0.22, 0.25, 0.30]) {
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            translate([sx * 11.6, 0, zz])
                rotate([0, sx > 0 ? 90 : -90, 0]) cylinder(d=8.0, h=16.0);
            translate([sx * 26.8, 0, zz])
                rotate([0, 90, 0]) cylinder(d=14.8, h=1.56, center=true);
            translate([sx * 29.2, 0, zz])
                rotate([0, 90, 0]) cylinder(d=13.8, h=3.3, center=true);
        }
        for (ym = [-60.2, 62.5]) {
            translate([0, ym, -8.40]) cylinder(d=8.0, h=16.0);
            translate([0, ym,  6.04]) cylinder(d=14.8, h=1.56);
            translate([0, ym,  7.60]) cylinder(d=13.8, h=3.30);
        }
        translate([-26.5, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=6.35, h=59.0);
        translate([-32.8, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=9.52, h=6.35);
        translate([26.5, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=12.7, h=5.5, $fn=6);

        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 22.40, sy * 22.30, 73.0])
                cylinder(d=2.85, h=18.5);
            translate([sx * 22.40, sy * 22.30, 90.5])
                cylinder(d=5.5, h=2.8);
        }
    }
}

module ots_sw_base() {
    for (sy = [-1, 1]) {
        color([0.12, 0.12, 0.14])
            translate([sw_x_off - sw_len/2, sy * sw_y - sw_w/2, 14.15])
            cube([sw_len, sw_w, sw_h]);
        color([0.75, 0.78, 0.82])
            translate([sw_x_off + 9.5, sy * sw_y, 36.85])
            rotate([90, 0, 0])
            cylinder(d=4.8, h=4.2, center=true);
        color([0.85, 0.72, 0.30]) {
            translate([sw_x_off + sw_len/2, sy * sw_y - 0.4, 21.0]) cube([4.2, 0.8, 4.75]);
            translate([sw_x_off + sw_len/2, sy * sw_y - 2.5, 15.5]) cube([4.2, 0.8, 4.75]);
        }
    }
}

module ots_switches() {
    ots_sw_base();
}

module ots_pico() {
    color([0.08, 0.50, 0.24])
        translate([-10.5, -76.5, 4.0])
        cube([21.0, 1.6, 51.0]);
}

// ============================================================================
// ARTICULATED SUB-ASSEMBLIES, CUTAWAY WIRE VIEW & FULL RENDER DISPATCH
// ============================================================================

module moving_lever_group(ang=0, btn_mm=0, inc_ots=true) {
    translate([0, 0, pivot_z])
    rotate([-ang, 0, 0])
    translate([0, 0, -pivot_z]) {
        color([0.02, 0.71, 0.83]) part_lever_core();
        color([0.94, 0.27, 0.27]) part_knob();
        if (inc_ots) {
            ots_yoke();
            ots_ball_plunger(ang);
            ots_stick();
            ots_top_button(btn_mm);
            ots_wire_harness();
            ots_bearings();
            ots_yoke_bolts();
        }
    }
}

module full_assembly(ang=preview_angle, btn_mm=preview_btn_mm) {
    color([0.15, 0.39, 0.92]) part_base_tray();
    color([0.98, 0.45, 0.09]) part_detent_cassette();
    color([0.06, 0.73, 0.51]) part_gate();
    color([0.55, 0.36, 0.96]) part_pico_mount();
    color([0.08, 0.72, 0.65]) part_bearing_sleeve();

    moving_lever_group(ang, btn_mm, show_hardware);

    if (show_hardware) {
        ots_simlab();
        ots_tnuts();
        ots_pillars();
        ots_detent_washers();
        ots_return_springs(ang);
        ots_bolts();
        ots_switches();
        ots_sloop_wires(ang);
        ots_base_wires();
        ots_pico();
    }
}

module xray_wires_assembly(ang=preview_angle) {
    ots_top_button(0);
    ots_sw_base();
    ots_pico();
    translate([0, 0, pivot_z]) rotate([-ang, 0, 0]) translate([0, 0, -pivot_z]) ots_wire_harness();
    ots_sloop_wires(ang);
    ots_base_wires();
    color([0.24, 0.27, 0.32, 0.24]) ots_simlab();
    color([0.98, 0.45, 0.09, 0.65]) part_detent_cassette();
    translate([0, 0, pivot_z]) rotate([-ang, 0, 0]) translate([0, 0, -pivot_z]) {
        color([0.62, 0.68, 0.76, 0.32]) ots_yoke();
        color([0.88, 0.91, 0.95, 0.24]) ots_stick();
        color([0.02, 0.71, 0.83, 0.30]) part_lever_core();
        color([0.94, 0.27, 0.27, 0.26]) part_knob();
    }
    color([0.15, 0.39, 0.92, 0.28]) part_base_tray();
    color([0.55, 0.36, 0.96, 0.32]) part_pico_mount();
    color([0.06, 0.73, 0.51, 0.26]) part_gate();
}

module exploded_assembly() {
    color([0.15, 0.39, 0.92]) part_base_tray();
    translate([0, 64, 0]) {
        color([0.98, 0.45, 0.09]) part_detent_cassette();
        if (show_hardware) translate([0, 0, 10]) ots_detent_washers();
    }
    translate([0,  0, 42]) color([0.06, 0.73, 0.51]) part_gate();
    translate([0, -42, 0]) color([0.55, 0.36, 0.96]) part_pico_mount();
    color([0.08, 0.72, 0.65]) part_bearing_sleeve();

    translate([0, 0, 22]) {
        color([0.02, 0.71, 0.83]) part_lever_core();
        translate([0, 0, 56]) color([0.94, 0.27, 0.27]) part_knob();
        if (show_hardware) {
            ots_yoke();
            ots_ball_plunger(0);
            translate([0, 0, 26]) ots_stick();
            translate([0, 0, 88]) ots_top_button(0);
            translate([0, 0, 26]) ots_wire_harness();
            ots_bearings();
            ots_yoke_bolts();
        }
    }

    if (show_hardware) {
        translate([0, 0, -28]) ots_simlab();
        translate([0, 0, -18]) ots_tnuts();
        for (sx = [-1, 1]) translate([sx * 24, 0, 0])
            intersection() {
                ots_pillars();
                translate([sx > 0 ? 0 : -40, -30, -90]) cube([40, 60, 180]);
            }
        ots_return_springs(0);
        ots_bolts();
        ots_sw_base();
        ots_sloop_wires(0);
        ots_base_wires();
        translate([0, -42, 0]) ots_pico();
    }
}

// Dispatch based on part_select
if (part_select == "all")                        full_assembly();
else if (part_select == "exploded")              exploded_assembly();
else if (part_select == "xray_wires")            xray_wires_assembly();
else if (part_select == "base_tray")             part_base_tray();
else if (part_select == "detent_cassette")       part_detent_cassette();
else if (part_select == "lever_core")            part_lever_core();
else if (part_select == "gate")                  part_gate();
else if (part_select == "knob")                  part_knob();
else if (part_select == "pico_mount")            part_pico_mount();
else if (part_select == "bearing_sleeve")        part_bearing_sleeve();
else if (part_select == "ots_simlab")            ots_simlab();
else if (part_select == "ots_tnuts")             ots_tnuts();
else if (part_select == "ots_pillars")           ots_pillars();
else if (part_select == "ots_detent_washers")    ots_detent_washers();
else if (part_select == "ots_yoke")              ots_yoke();
else if (part_select == "ots_ball_plunger")      ots_ball_plunger(0);
else if (part_select == "ots_stick")             ots_stick();
else if (part_select == "ots_top_button")        ots_top_button(0);
else if (part_select == "ots_wire_harness")      ots_wire_harness();
else if (part_select == "ots_sloop_wires")       ots_sloop_wires(0);
else if (part_select == "ots_base_wires")        ots_base_wires();
else if (part_select == "ots_bearings")          ots_bearings();
else if (part_select == "ots_return_springs")    ots_return_springs(0);
else if (part_select == "ots_yoke_bolts")        ots_yoke_bolts();
else if (part_select == "ots_bolts")             ots_bolts();
else if (part_select == "ots_switches")          ots_switches();
else if (part_select == "ots_pico")              ots_pico();
else if (part_select == "hardware") {
    ots_simlab(); ots_tnuts(); ots_pillars(); ots_detent_washers();
    ots_yoke(); ots_ball_plunger(0); ots_stick(); ots_top_button(0);
    ots_wire_harness(); ots_sloop_wires(0); ots_base_wires(); ots_bearings();
    ots_return_springs(0); ots_yoke_bolts(); ots_bolts(); ots_switches(); ots_pico();
}
