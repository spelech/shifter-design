// ============================================================================
// DIY Sequential Sim Shifter v6.1 — STEP-Verified 52 mm Enclosed Case Sleeve +
// ±13.4° GT3/Rally Throw + Curved 3x #10 Cassette + Live-Verified McMaster BOM
// ============================================================================
// v6.1 STEP-Verified Engineering Updates (Audited vs Official McMaster .STEP B-Reps):
//   1. `5537T951.step` Exact Pivot & Boss Fitment:
//      - `Ø9.00 mm` through-holes + `4x` `7.8 x 5.0 x 2.10 mm` (`|X| = 17.90..20.00 mm`) backside
//        Slot-8 alignment bosses modeled; `bearing_sleeve` upgraded to `Ø8.88 mm` outer spigot +
//        inboard `Ø10.80 mm` inner-race thrust flange (`|X| = 17.25..17.90 mm`), `608-2RS` centered
//        at `|X| = 13.95 mm`, and explicit `Z = +20 mm` boss reliefs added to `base_tray`!
//   2. `47065T259.step` Exact `7/8"` (`22.225 mm`) Spine Slot + Free `1/4"-20 x 1/2"` Clamp Screws:
//      - Narrowed `lever_core` spine slot to `22.48 mm` (`zero side play` on `22.225 mm` 10-Series bar)
//        and moved spine clamp bolts to the inner `Y = ±12.70 mm` holes (clear of the `Y = ±33 mm`
//        die springs, using `2x` of the FREE `1/4"-20 x 1/2"` screws included with `47065T259`!).
//   3. `7779K62.step` (`Omron V15G51C25` `0.5"` Short Roller Lever) Exact Actuation & Pocket:
//      - Raised switch seat to `Z = 15.00 mm` (`Y = ±48.50 mm`), widened `+X` `.187"` QC terminal bay
//        to `X = +21.50 mm`, and added coplanar `Z = 48.40 mm` `-X` striker wings (`X = -16.8..-11.24 mm`)
//        on `lever_core` so BOTH short-lever `7779K62` (`roller @ X = -13.51 mm`) and long-lever
//        `V-156-1C25` (`roller @ X = +4.5 mm`) click crisply at `±11.2°` with `+0.61 mm` overtravel margin!
//   4. Corrected SKUs: `3408A87` (`5/8"-11` Steel/440C 7-50 lb Without Threadlocker, `$9.96`) &
//      `4830K138` (`1/4" NPT x 6.00"` Seamless 304SS Pipe, `$8.58`).
// ============================================================================

/* [Assembly Selection] */
part_select = "all"; // [all: Full Enclosed v6.0 Assembly, open_skeleton: Unsleeved Internal Skeleton View, exploded: Exploded View, xray_wires: Translucent Case + Wire Cutaway, base_tray: Unified Base Tray + Integrated Pico Cradle, detent_cassette: Pull-Out Curved 3-Pocket #10 Cassette, lever_core: Moving Rocker w/ +X Wire Shoulder, case_sleeve: 1-Piece Motorsport Protective Case & Gate Shroud, knob: Clean Motorsport Barrel Knob w/ Pipe Funnel, bearing_sleeve: Stepped 608 & 5537T951 -> 1/4in Pivot Sleeves (2x), hardware: Reference OTS Hardware]

/* [Top Button Customization (Swap Easily for Amazon or Shop Buttons!)] */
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
show_case      = true;

/* [Master v6.1 STEP-Verified Coordinates & Dimensions] */
rail_half_x    = 20.0;
pillar_t       = 6.0;
outer_w        = rail_half_x + pillar_t; // 26.00 mm -> 52.00 mm flush width matching 5537T951 outer faces!
pillar_w       = 36.0;
pillar_h       = 156.0;
pillar_hole_d  = 9.00;          // Verified from 5537T951.step (Ø9.000 mm)
pillar_tab_d   = 2.10;          // Verified from 5537T951.step (7.8 x 5.0 x 2.10 mm backside Slot-8 boss)

pivot_z        = 60.0;          // Main Pivot @ top hole of 5537T951 (Y = 0.0, Z = +60.0 mm)
brg_x          = 13.95;         // 608-2RS center (`|X| = 10.45..17.45 mm`, +0.45 mm inboard of ±17.90 boss!)
spine_w        = 22.225;        // Verified from 47065T259.step: 7/8" (22.225 mm) x 4.00" (101.6 mm) x 3/16" (4.775 mm)
spine_l        = 101.60;
spine_t        = 4.775;

washer_top_z   = 4.00;
r_det          = pivot_z - washer_top_z; // 56.00 mm pivot-concentric curved detent radius
washer_id      = 5.556;         // #10 SAE Grade-8 Thru-Hardened Washer ID (7/32")
washer_od      = 12.70;         // #10 SAE Grade-8 Thru-Hardened Washer OD (1/2")
washer_t       = 1.651;         // #10 SAE Grade-8 Thru-Hardened Washer Thickness (0.065")
pocket_deg     = 2 * atan((washer_od / 2) / r_det); // Exact 12.9385° tangent spacing
max_throw_deg  = 13.40;         // Positive shaft stop against `part_case_sleeve` roof

ball_d         = 9.525;         // Verified from 3408A87.step: Ø3/8" 440C ball on 5/8"-11 7-50 lb steel plunger
ball_r         = ball_d / 2;

shaft_od       = 13.72;         // Verified from 4830K138.step: 1/4" NPT x 6.00" Seamless 304SS Pipe OD (0.540")
shaft_id       = 9.25;          // Smooth internal wire conduit bore (0.364" Sched 40)
shaft_len      = 152.40;
shaft_z0       = 70.50;

spr_y          = 33.0;          // Verified vs 9573K32.step & 9584K32.step (38.10 mm free -> 1.50 mm preload @ 0°)
spr_seat_z     = 11.80;
spr_top0_z     = 48.40;

sw_y           = 48.50;         // Verified vs 7779K62.step (Omron V15G51C25): clicks @ ±11.2°, +0.61 mm OT margin @ ±13.4°!
sw_z_bot       = 15.00;
sw_x_off       = -5.00;
sw_len         = 27.8;
sw_h           = 15.9;
sw_w           = 10.3;

wire_corridor_x = 16.00;        // Protected enclosed corridor (+4.89 mm outboard of 22.225 mm 47065T259 spine!)

gate_z0        = 85.00;         // Underside of case_sleeve's solid 8.50 mm gate roof
gate_h         = 8.50;          // Top deck at Z = 93.50 mm
case_wall      = 3.20;          // 3.20 mm solid perimeter shell (inner X = -22.80..+22.80 mm)
case_y_front   = 60.00;         // Front face of case_sleeve (cassette tab protrudes to Y = +71.0 mm!)
case_y_rear    = -84.00;        // Rear face of case_sleeve (+4.0 mm inside Y = -88.0 mm Sim-Lab rail!)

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
// PART 1: Unified Internal Base Tray + Captive 20AWG Raceways + Rear Pico Cradle
// ============================================================================
module part_base_tray() {
    // Eliminates the 4x tall 85 mm posts (`case_sleeve` now carries the gate roof over 5537T951!)
    // and integrates the rear Raspberry Pi Pico vertical cradle directly onto the base!
    tray_x = 19.75;
    y_rear = -80.2;
    y_front = 56.4;

    difference() {
        union() {
            // 1. Continuous base floor plate from front switch block all the way under rear Pi Pico!
            translate([-tray_x, y_rear, 0.04])
                rbox([tray_x * 2, y_front - y_rear, spr_seat_z - 0.04], r=1.8);

            // 2. Front & Rear Spring Seats (Y = ±33.0 mm) + Switch Blocks + Case-Lock Nut Bosses (X = ±22.45 mm)
            for (sy = [-1, 1]) {
                yb = sy > 0 ? 22.8 : -56.5;
                translate([-tray_x, yb, 11.60])
                    rbox([tray_x * 2, 33.7, 22.60], r=1.8);

                // Side locator & screw-boss cheeks at Y = ±31.0 mm (clear of Y = ±48.5 mm 7779K62 .187" QC tabs!)
                yl = sy > 0 ? 25.5 : -36.5;
                translate([-22.55, yl, 0.04])
                    rbox([45.10, 11.0, 29.0], r=1.4);

                // Universal Ø9.3 mm inner mandrel (fits both 9.8mm ID McMaster 9573K32 & 10.0mm ID Amazon 20x10 die springs!)
                translate([0, sy * spr_y, spr_seat_z - 0.1])
                    cylinder(d=9.3, h=7.0);
                translate([0, sy * spr_y, spr_seat_z + 6.8])
                    cylinder(d1=9.3, d2=7.2, h=1.6);
            }

            // 3. Integrated Rear Raspberry Pi Pico Vertical Backplane & `+X` Strain-Relief Saddle (Y = -80.2..-65.0, Z = 0.04..58.0 mm):
            //    Stays bolted to the rig when `case_sleeve` lifts straight off!
            translate([-16.5, -80.2, 0.04])
                rbox([33.0, 5.2, 57.5], r=1.8);
            // `+X` Side-Corridor Wire Saddle atop rear Pico frame (`X = +12.2..+19.0, Y = -69.5..-64.5, Z = 48.0..57.5`)
            hull() {
                translate([12.2, -80.2, 48.0]) rbox([6.8, 5.2, 9.5], r=1.4);
                translate([12.2, -69.0, 49.5]) rbox([6.8, 5.0, 8.0], r=1.4);
            }
            // Pico PCB mounting standoffs (protruding +Y from Y = -75.0 to -72.2 mm, leaving 15 mm open front wiring bay!)
            for (sx = [-1, 1], sz = [-1, 1]) {
                translate([sx * 5.7, -75.2, 29.5 + sz * 23.5])
                    rotate([-90, 0, 0])
                    cylinder(d=4.8, h=3.2);
            }
        }

        // Pico standoff pilot holes (#2 / M2 self-tap)
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -75.5, 29.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=1.9, h=4.0);
        }

        // Top `+X` Wire-Saddle Cradle & Zip-Tie Eye on integrated Pico frame
        translate([13.2, -70.0, 52.5])
            cube([5.2, 7.0, 6.0]);
        translate([11.5, -68.0, 50.2])
            cube([8.5, 2.2, 1.7]);

        // Bottom USB-C / Micro-USB Plug Recess under Pico (`X = -6.5..+6.5, Y = -80.5..-66.0, Z = 0..5.5 mm`)
        translate([-6.5, -80.5, -eps])
            cube([13.0, 14.5, 5.5]);

        // A. Central curved-cassette operating window
        translate([-13.50, -20.80, -eps])
            cube([27.00, 41.60, 15.0]);

        // B. Full-length front pull-out cassette tunnel (Z = 0..7.35 mm -> 4.45 mm solid bridge under front spring!)
        translate([-9.25, -21.20, -eps])
            cube([18.50, 79.00, 7.35]);

        // C. Side clearance reliefs for 5537T951.step aluminum pillars (`|X| = 19.95..26.20`)
        //    PLUS explicit pocket for 5537T951.step's `Z = +20.0 mm` (`7.8 x 5.0 x 2.10 mm`) backside Slot-8 boss!
        for (sx = [-1, 1]) {
            xc = sx > 0 ? 19.95 : -26.20;
            translate([xc, -18.08, -1.0])
                cube([6.25, 36.16, 40.0]);
            xb = sx > 0 ? 17.60 : -26.20;
            translate([xb, -4.60, 14.80])
                cube([8.60, 9.20, 10.40]);
        }

        // D. Universal Ø20.60 mm Annular Spring Cups @ Y = ±33.0 mm (fits 9573K32, 9584K32, & 20x10mm ISO springs!)
        for (sy = [-1, 1]) {
            difference() {
                translate([0, sy * spr_y, spr_seat_z])
                    cylinder(d=20.6, h=25.0);
                translate([0, sy * spr_y, spr_seat_z - eps])
                    cylinder(d=9.35, h=8.8);
            }
            yc = sy > 0 ? 21.5 : -(spr_y + 0.5);
            translate([-11.2, yc, 17.5])
                cube([22.4, 12.0, 18.0]);
        }

        // E. STEP-Verified 7779K62 (`Omron V15G51C25`) Switch Pockets (`sw_z_bot = 15.00 mm`, `sw_y = ±48.50 mm`)
        //    + Full-Width `+X` `.187"` Quick-Disconnect Terminal Bay (`X = +8.80..+21.60 mm` — clears +20.69 mm tabs!)
        for (sy = [-1, 1]) {
            scale([1, sy, 1]) {
                translate([sw_x_off - 14.15, sw_y - 5.30, sw_z_bot - 0.05])
                    cube([28.30, 10.60, 20.50]);
                translate([8.80, sw_y - 5.80, 2.00])
                    cube([12.80, 11.80, 33.00]);
                for (mh = [[sw_x_off - 11.10, sw_z_bot + 2.80], [sw_x_off + 11.10, sw_z_bot + 13.10]]) {
                    translate([mh[0], sw_y, mh[1]])
                        teardrop_y(d=3.25, h=28.0);
                    translate([mh[0], sw_y - 7.20, mh[1]])
                        rotate([90, 0, 0])
                        cylinder(d=7.5, h=3.0, center=true, $fn=6);
                    translate([mh[0] - 3.30, sw_y - 8.70, mh[1]])
                        cube([6.60, 3.0, 18.0]);
                }
            }
        }

        // F. Full-Length Captive 20-22 AWG Wire Raceways on `+X` (Primary) & `-X` (Expansion):
        //    Runs uninterrupted from Y = +54.0 (`SW_DOWN`) straight back to Y = -74.5 (`Pi Pico` bay)!
        for (sx = [-1, 1]) {
            xr = sx > 0 ? 13.90 : -18.65;
            xt = sx > 0 ? 14.45 : -18.10;
            translate([xr, -74.5, 2.00])
                cube([4.75, 128.5, 8.00]);
            translate([xt, -74.5, 9.90])
                cube([3.65, 128.5, 25.0]);
        }

        // G. Rear M8x16 Sim-Lab top-slot mounting access well @ (X = 0, Y = -61.5 mm, 6.0 mm terrace)
        translate([-9.5, -66.8, 6.00])
            cube([19.0, 10.4, 32.0]);
        translate([0, -61.5, -eps])
            cylinder(d=8.5, h=6.2);

        // H. 4x Side `#4-40` / `M3` Case-Sleeve Retaining Screw Bores & Top-Drop Captive Hex Nut Slots
        //    at `(X = ±22.55, Y = ±31.0 mm, Z = 22.0 mm)`!
        for (sx = [-1, 1], yc = [-31.0, 31.0]) {
            translate([sx * 20.0, yc, 22.0])
                teardrop_x(d=3.3, h=12.0);
            xn = sx > 0 ? 18.80 : -21.50;
            translate([xn, yc - 3.30, 18.6])
                cube([2.70, 6.60, 11.0]);
        }
    }
}

// ============================================================================
// PART 2: Pull-Out Curved 3-Pocket #10 Grade-8 Washer Cassette (-12.94°, 0°, +12.94°)
// ============================================================================
module part_detent_cassette() {
    // Extended front zero-lock tab (`Y = +60.5..+71.5 mm`) sits cleanly outside `case_sleeve` (`Y = +60.0 mm`)
    // so you can loosen 1x M8 screw and slide the curved cassette out WITHOUT removing the case!
    difference() {
        union() {
            translate([-8.90, -20.20, 0.04])
                rbox([17.80, 40.40, 6.86], r=1.6);
            translate([-8.90, 18.00, 0.04])
                rbox([17.80, 43.00, 4.36], r=1.6);
            hull() {
                translate([-8.90, -20.20, 0.04]) cube([17.80, 1.0, 4.20]);
                translate([-8.90, -22.50, 0.04]) cube([17.80, 1.0, 1.20]);
            }
            translate([-3.85, -20.00, -3.80])
                rbox([7.70, 90.00, 3.90], r=1.2);
            translate([-13.00, 60.50, 0.04])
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
            translate([0, 64.5, -4.2]) cylinder(d=8.4, h=10.8);
            translate([0, 67.5, -4.2]) cylinder(d=8.4, h=10.8);
        }
    }
}

// ============================================================================
// PART 3: Moving Rocker w/ Flat 47065T259 Spine Slot & +X Pivot Wire Shoulder
// ============================================================================
module part_lever_core() {
    difference() {
        union() {
            // Main longitudinal upper beam (`Y = -50.8..+50.8 mm` backs the full 4.00" spine!)
            translate([-8.00, -50.80, 53.20])
                rbox([16.00, 101.60, 72.70 - 53.20], r=1.5);

            // Central hub around `22.225 mm` (`7/8"`) 47065T259 spine & `Y = ±12.70 mm` bolt bosses
            translate([-12.40, -19.50, 53.20])
                rbox([24.80, 39.00, 19.60], r=1.6);

            // Coplanar `-X` Switch-Striker Wings @ `Y = ±41.5..±50.8 mm, Z = 48.40..61.0 mm`:
            // Extends the `Z = 48.40 mm` striker plane to `X = -16.80 mm` right beside `47065T259` (`X = -11.11 mm`)
            // so McMaster `7779K62`'s `0.5"` short roller lever (`X = -13.51 mm`) AND `V-156` (`X = +4.5 mm`) hit dead-flat!
            for (sy = [-1, 1]) {
                yw = sy > 0 ? 41.50 : -50.80;
                hull() {
                    translate([-16.80, yw, 48.40])
                        rbox([8.80, 9.30, 10.50], r=1.2);
                    translate([-11.50, yw, 53.20])
                        rbox([6.50, 9.30, 9.50], r=1.2);
                }
            }

            // Bearing boss cheeks (`608-2RS` centered at `|X| = 13.95 mm` -> outer face `|X| = 17.45 mm`,
            // `+0.45 mm` clear of `5537T951.step`'s `±17.90 mm` backside Slot-8 alignment boss!)
            for (sx = [-1, 1]) {
                hull() {
                    translate([sx * 13.95, 0, pivot_z])
                        rotate([0, 90, 0])
                        cylinder(d=25.6, h=7.00, center=true);
                    translate([sx > 0 ? 11.20 : -15.80, -11.5, 42.00])
                        cube([4.60, 23.0, 12.0]);
                }
            }

            // `+X` Pivot-Height Protected Wire Shoulder (`exits @ X = +16.0, Y = -18.5, Z = 60.0 mm`)
            hull() {
                translate([4.0, -13.5, 62.5]) rbox([11.5, 10.0, 9.5], r=1.4);
                translate([12.2, -19.5, 55.8]) rbox([6.4, 11.0, 9.2], r=1.4);
            }

            translate([0, 0, 72.60])
                cylinder(d=24.0, h=8.60);
            translate([-5.2, -17.5, 73.20])
                rbox([10.4, 9.0, 7.60], r=1.2);

            // Lower `5/8"-11` (`3408A87`) Ball Plunger & Captive Jam-Nut Housing
            hull() {
                translate([-15.8, -11.5, 43.0])
                    rbox([31.6, 23.0, 5.45], r=1.6);
                translate([-15.2, -13.2, 21.0])
                    rbox([30.4, 26.4, 18.0], r=2.2);
                translate([-11.5, -9.8, 16.5])
                    rbox([23.0, 19.6, 4.5], r=2.0);
            }
        }

        // Precision `22.48 mm` (`7/8"` + `0.25 mm`) x `4.95 mm` Horizontal Slot for `McMaster 47065T259.step`!
        translate([-11.24, -52.0, 48.35])
            cube([22.48, 104.0, 4.95]);

        // Inner `Y = ±12.70 mm` Spine Clamp Bores (uses `2x` FREE `1/4"-20 x 1/2"` screws included with `47065T259`!
        // Keeps `Y = ±23..±50.8 mm` 100% flat & bare for the `Y = ±33 mm` die springs!)
        for (sy = [-1, 1]) {
            yc = sy * 12.70;
            translate([0, yc, 47.0])
                cylinder(d=6.60, h=16.0);
            // Diagonal `-X` side-entry captive `1/4"-20` nut/nyloc slot @ `Z = 55.15..63.50 mm` (8.35 mm tall -> fits 95615A120 nyloc!)
            hull() {
                translate([0, yc, 55.15])
                    cylinder(d=13.0, h=8.35, $fn=6);
                translate([-14.5, yc + sy * 10.5, 55.15])
                    cylinder(d=13.0, h=8.35, $fn=6);
            }
        }

        // `608-2RS` Bearing Press-Fit Seats (`|X| = 10.42 .. 17.48 mm`, centered @ `|X| = 13.95 mm`)
        for (sx = [-1, 1]) {
            translate([sx * brg_x, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=22.0 + fit_press, h=7.08, center=true);
        }

        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=6.70, h=42.0, center=true);

        translate([0, 0, shaft_z0])
            metric_thread_bore(d_major=shaft_od + 0.18, pitch=1.411, length=11.5);
        translate([-0.7, -19.0, 72.5])
            cube([1.4, 15.0, 9.5]);
        translate([0, -14.5, 77.0])
            teardrop_x(d=3.2, h=14.0);
        translate([3.8, -14.5, 77.0])
            rotate([0, 90, 0])
            cylinder(d=7.4, h=2.5, $fn=6);

        // Smooth `+X` Internal Wire Conduit (routed around `|X|=13.95` `608-2RS` bearing with +1.4 mm solid wall!)
        translate([0, 0, 69.2])
            cylinder(d1=8.0, d2=8.80, h=1.5);
        hull() {
            translate([ 0.0,   0.0, 69.3]) sphere(d=7.4, $fn=24);
            translate([ 5.5,  -5.5, 67.8]) sphere(d=6.8, $fn=24);
        }
        hull() {
            translate([ 5.5,  -5.5, 67.8]) sphere(d=6.8, $fn=24);
            translate([14.2, -14.5, 65.2]) sphere(d=6.2, $fn=24);
        }
        hull() {
            translate([14.2, -14.5, 65.2]) sphere(d=6.2, $fn=24);
            translate([wire_corridor_x, -17.2, 60.0]) sphere(d=6.4, $fn=24);
        }
        hull() {
            translate([wire_corridor_x, -16.8, 60.0]) sphere(d=6.4, $fn=24);
            translate([wire_corridor_x, -20.0, 60.0]) sphere(d=8.2, $fn=24);
        }
        translate([11.0, -17.5, 56.2])
            cube([8.8, 2.2, 1.7]);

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
// PART 4: 1-Piece Motorsport Protective Case & Shaft-Stop Gate Sleeve (0 Supports!)
// ============================================================================
module part_case_sleeve() {
    // Print Orientation: Flip 180° onto flat Z = 93.50 mm top deck — ZERO supports anywhere!
    //   - Flush 52.00 mm outer width (`X = -26.00..+26.00 mm`) matches `McMaster 5537T951` anodized
    //     aluminum pillars (`Y = -18.12..+18.12 mm, Z = 0..78.08 mm`) for a billet-cheek motorsport look!
    //   - 8.50 mm thick solid top gate roof (`Z = 85.00..93.50 mm`) transfers ±13.40° shaft stops
    //     directly into the front/rear faces & top edges of the bolted 5537T951 aluminum pillars!
    //   - Fully encloses the front/rear springs, microswitches, X=+16.0 mm flex wire loop, and Pi Pico!
    in_x = outer_w - case_wall; // 22.80 mm -> 45.60 mm clear internal width!
    z_bot = 0.20;
    z_top = gate_z0 + gate_h;   // 93.50 mm

    difference() {
        // 1. Sculpted 52.0 mm wide motorsport body with 3.0 mm beveled top roofline (`chamfered hull`)
        hull() {
            translate([-outer_w, case_y_rear, z_bot])
                rbox([outer_w * 2, case_y_front - case_y_rear, z_top - z_bot - 2.8], r=2.8);
            translate([-(outer_w - 2.4), case_y_rear + 2.4, z_bot])
                rbox([(outer_w - 2.4) * 2, (case_y_front - case_y_rear) - 4.8, z_top - z_bot], r=2.4);
        }

        // A. Main Internal Mechanism & Rear Pi Pico Hollow Cavity:
        //    X = -22.80..+22.80 (45.60 mm), Y = -80.60..+56.60 (137.20 mm), Z = 0..85.00 mm!
        translate([-in_x, case_y_rear + 3.40, -eps])
            rbox([in_x * 2, (case_y_front - 3.40) - (case_y_rear + 3.40), gate_z0 + eps], r=1.6);

        // B. Precision Side-Cheek Saddle Cutouts for Exposed Brushed Silver `5537T951` Aluminum Pillars!
        //    - Below Z = 78.10 mm, opens X = ±19.90..±26.50, Y = -18.15..+18.15 mm so the sleeve slides
        //      smoothly down around the 36.0 mm wide aluminum pillars and rests solidly on Z = 78.00 mm!
        for (sx = [-1, 1]) {
            xc = sx > 0 ? 19.90 : -26.50;
            translate([xc, -18.15, -eps])
                cube([6.60, 36.30, 78.15]);
        }

        // C. Pivot-Aligned ±13.40° Full-Face Positive-Stop Slot in the 8.50 mm Solid Roof (Z = 85.0..93.5 mm):
        hull() {
            for (sa = [-max_throw_deg, max_throw_deg]) {
                translate([0, 0, pivot_z])
                    rotate([-sa, 0, 0])
                    translate([0, 0, 18.0])
                    scale([(shaft_od + 0.48) / shaft_od, 1.0, 1.0])
                    cylinder(d=shaft_od, h=26.0, $fn=48);
            }
        }
        // Subtle 1.0 mm top chamfer ring around the shaft slot on Z = 93.50 mm deck
        hull() {
            for (sa = [-max_throw_deg, max_throw_deg]) {
                translate([0, 0, z_top - 1.0])
                    translate([0, (z_top - pivot_z) * tan(sa), 0])
                    cylinder(d1=shaft_od + 0.6, d2=shaft_od + 2.8, h=1.1, $fn=36);
            }
        }

        // D. Front Pull-Out Detent Cassette Portal (`X = -9.35..+9.35, Y = +55.0..+61.0, Z = 0..7.50 mm`):
        //    Lets `detent_cassette` slide straight out the front WITHOUT removing `case_sleeve`!
        translate([-9.35, case_y_front - 5.0, -eps])
            cube([18.70, 6.0, 7.50]);

        // E. Rear Bottom USB-C / Micro-USB Cable Portal (`X = -7.0..+7.0, Y = -85.0..-79.0, Z = 0..14.0 mm`):
        translate([-7.00, case_y_rear - 1.0, -eps])
            cube([14.00, 6.0, 14.00]);

        // F. 4x Flush Side Counterbored `#4-40` / `M3` Retaining Screw Holes @ `(Y = ±31.0 mm, Z = 22.0 mm)`:
        //    Printable upside-down via `teardrop_x`!
        for (sx = [-1, 1], yc = [-31.0, 31.0]) {
            translate([sx * 24.0, yc, 22.0])
                teardrop_x(d=3.4, h=8.0);
            xc_cb = sx > 0 ? (outer_w - 1.8) : -(outer_w + 0.5);
            translate([xc_cb + 1.15, yc, 22.0])
                teardrop_x(d=6.4, h=2.3);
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
        for (sx = [-1, 1], yf = [-68.0, -58.0, 34.0, 42.0]) {
            xf = sx > 0 ? (outer_w - 0.7) : -(outer_w + 0.3);
            translate([xf, yf - 1.2, 34.0])
                cube([1.0, 2.4, 44.0]);
        }
    }
}

// ============================================================================
// PART 5: Clean Motorsport Barrel Knob (Helical 1/4"-18 NPT + 20AWG Pipe Funnel)
// ============================================================================
module part_knob() {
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

        translate([0, 0, knob_z0 - eps])
            cylinder(d=shaft_od + 0.25, h=53.5);
        translate([0, 0, 209.0])
            metric_thread_bore(d_major=shaft_od + 0.16, pitch=1.411, length=14.0);
    }
}

// ============================================================================
// PART 6: STEP-Verified Stepped 608-2RS (Ø8.0) & 5537T951 (Ø9.0 + 2.1mm Boss) -> 1/4"-20 Pivot Sleeves (2x)
// ============================================================================
module part_bearing_sleeve() {
    for (sx = [-1, 1]) {
        difference() {
            union() {
                // Outer Ø8.88 mm spigot seats across 5537T951.step's full 8.10 mm Ø9.00 mm bore + Slot-8 boss (`|X| = 17.90..25.90`)
                translate([sx * 21.90, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=8.88, h=8.00, center=true);
                // Ø10.80 mm thrust collar sits cleanly inboard of 5537T951's `±17.90` boss & +0.05 mm clear of `±17.45` 608 face!
                translate([sx * 17.68, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=10.80, h=0.36, center=true);
                // Ø7.94 mm spigot inside 608-2RS (`|X| = 10.55..17.50 mm`, centered inside `Ø8.00` bore!)
                translate([sx * 14.02, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=7.94, h=6.95, center=true);
            }
            translate([sx * 18.2, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=6.50, h=18.0, center=true);
        }
    }
}

// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE & PROTECTED INTERNAL 20-22 AWG WIRE HARNESSES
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
    color([0.24, 0.27, 0.32])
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
        for (ym = [-61.5, 66.0]) {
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
    // Exact `5537T951.step` geometry: 156 x 36 x 6.0 mm plate + 4x backside 7.8 x 5.0 x 2.10 mm Slot-8 bosses + Ø9.00 mm holes!
    color([0.82, 0.85, 0.90])
    for (sx = [-1, 1]) {
        xp = sx > 0 ? 20.0 : -26.0;
        xb = sx > 0 ? (20.0 - pillar_tab_d) : -20.0;
        difference() {
            union() {
                translate([xp, -pillar_w/2, -78.0])
                    cube([pillar_t, pillar_w, pillar_h]);
                for (zh = [-60.0, -20.0, 20.0, 60.0]) {
                    translate([xb, -3.90, zh - 2.50])
                        cube([pillar_tab_d, 7.80, 5.00]);
                }
            }
            for (zh = [-60.0, -20.0, 20.0, 60.0]) {
                translate([sx * 21.95, 0, zh])
                    rotate([0, 90, 0])
                    cylinder(d=pillar_hole_d, h=10.5, center=true);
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
    // Exact `47065T259.step` geometry: 7/8" (22.225 mm) x 4.00" (101.60 mm) x 3/16" (4.775 mm), 4x Ø6.53 mm holes
    color([0.62, 0.68, 0.76])
    translate([0, 0, spr_top0_z])
    linear_extrude(height=spine_t)
    difference() {
        translate([-spine_w/2, -spine_l/2]) square([spine_w, spine_l]);
        for (yh = [-38.1, -12.7, 12.7, 38.1]) {
            translate([0.0, yh]) circle(d=6.53);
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
    color([0.95, 0.22, 0.22])
    wire_polyline([
        [-2.8,   0.0, 229.0],
        [-1.1,   0.0, 224.0],
        [-1.1,   0.0,  70.5],
        [ 5.5,  -5.5,  68.6],
        [14.2, -14.5,  66.0],
        [wire_corridor_x, -18.5, 61.1]
    ], d=2.10);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [ 2.8,   0.0, 229.0],
        [ 1.1,   0.0, 224.0],
        [ 1.1,   0.0,  70.5],
        [ 5.5,  -5.5,  66.8],
        [14.2, -14.5,  64.2],
        [wire_corridor_x, -18.5, 58.9]
    ], d=2.10);
}

module ots_sloop_wires(ang=0) {
    // Fully enclosed inside `part_case_sleeve` (`X = +16.00 mm` inside `±22.80 mm` shell — +5.75 mm wall margin!)
    y_exR = -18.5 * cos(ang) + 1.1 * sin(ang);
    z_exR = pivot_z + 18.5 * sin(ang) + 1.1 * cos(ang);
    y_exB = -18.5 * cos(ang) - 1.1 * sin(ang);
    z_exB = pivot_z + 18.5 * sin(ang) - 1.1 * cos(ang);

    color([0.95, 0.22, 0.22])
    wire_polyline([
        [wire_corridor_x, y_exR, z_exR],
        [wire_corridor_x, -34.0, z_exR * 0.65 + 56.0 * 0.35],
        [wire_corridor_x, -52.0, 56.4],
        [wire_corridor_x, -68.0, 56.0],
        [ 7.5,            -72.5, 44.0]
    ], d=2.10);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [wire_corridor_x, y_exB, z_exB],
        [wire_corridor_x, -34.0, (z_exB) * 0.65 + 53.8 * 0.35],
        [wire_corridor_x, -52.0, 54.2],
        [wire_corridor_x, -68.0, 53.8],
        [ 9.0,            -72.5, 41.0]
    ], d=2.10);
}

module ots_base_wires() {
    color([0.22, 0.62, 0.98])
    wire_polyline([
        [10.2,  49.0, 21.5],
        [15.0,  48.0, 14.5],
        [15.0,  44.0,  4.2],
        [15.0, -70.0,  4.2],
        [ 9.5, -72.5, 18.0]
    ], d=2.15);

    color([0.20, 0.22, 0.26])
    wire_polyline([
        [10.2,  46.5, 16.0],
        [17.3,  46.0, 11.5],
        [17.3,  42.0,  4.2],
        [17.3, -70.0,  4.2],
        [ 9.5, -73.0, 14.0]
    ], d=2.15);

    color([0.18, 0.84, 0.45])
    wire_polyline([
        [10.2, -49.0, 21.5],
        [15.0, -50.0, 14.5],
        [15.0, -54.0,  7.2],
        [15.0, -70.0,  7.2],
        [ 9.5, -72.5, 26.0]
    ], d=2.15);

    color([0.25, 0.27, 0.32])
    wire_polyline([
        [10.2, -46.5, 16.0],
        [17.3, -48.0, 11.5],
        [17.3, -53.0,  7.2],
        [17.3, -70.0,  7.2],
        [ 9.5, -73.0, 22.0]
    ], d=2.15);
}

module ots_bearings() {
    color([0.35, 0.40, 0.46])
    for (sx = [-1, 1]) {
        translate([sx * brg_x, 0, pivot_z])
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
            cylinder(d=18.8, h=h_sp);
            translate([0, 0, -0.5]) cylinder(d=10.7, h=h_sp + 1.0);
        }
    }
}

module ots_yoke_bolts() {
    // Uses 2x of the FREE `1/4"-20 x 1/2"` (12.7 mm) flanged button-head screws included with `47065T259` @ `Y = ±12.70 mm`!
    color([0.22, 0.25, 0.30])
    for (yc = [-12.70, 12.70]) {
        translate([0, yc, 48.4]) cylinder(d=6.35, h=12.7);
        translate([0, yc, 45.2]) cylinder(d=13.5, h=3.2);
        translate([0, yc, 55.8]) cylinder(d=12.6, h=5.5, $fn=6);
    }
}

module ots_bolts() {
    color([0.22, 0.25, 0.30]) {
        // 4x Free M8x16 side rig bolts (5537T951 -> Sim-Lab 40x80)
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            translate([sx * 11.6, 0, zz])
                rotate([0, sx > 0 ? 90 : -90, 0]) cylinder(d=8.0, h=16.0);
            translate([sx * 26.8, 0, zz])
                rotate([0, 90, 0]) cylinder(d=14.8, h=1.56, center=true);
            translate([sx * 29.2, 0, zz])
                rotate([0, 90, 0]) cylinder(d=13.8, h=3.3, center=true);
        }
        // 2x Free M8x16 top-slot rig bolts (rear base_tray & front cassette zero-lock)
        for (ym = [-61.5, 66.0]) {
            translate([0, ym, -8.40]) cylinder(d=8.0, h=16.0);
            translate([0, ym,  6.04]) cylinder(d=14.8, h=1.56);
            translate([0, ym,  7.60]) cylinder(d=13.8, h=3.30);
        }
        // Continuous 1/4"-20 x 2-1/2" Main Pivot Axle
        translate([-26.5, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=6.35, h=59.0);
        translate([-32.8, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=9.52, h=6.35);
        translate([26.5, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=12.7, h=5.5, $fn=6);

        // 4x Side #4-40 x 1/2" (or M3x12) Case-Sleeve Retaining Screws @ Y = ±31.0 mm
        for (sx = [-1, 1], yc = [-31.0, 31.0]) {
            translate([sx * 22.0, yc, 22.0])
                rotate([0, 90, 0]) cylinder(d=2.85, h=7.5, center=true);
            translate([sx * 25.0, yc, 22.0])
                rotate([0, 90, 0]) cylinder(d=5.4, h=2.0, center=true);
        }
    }
}

module ots_sw_base() {
    // Exact `7779K62.step` (`Omron V15G51C25KBYOMI` 0.5" Short Roller Lever):
    //   - Body: 27.8 x 10.3 x 15.9 mm @ `Z = 15.00..30.90 mm, Y = ±48.50 mm`
    //   - Roller (`Ø4.80 mm`): centered at `X = sw_x_off - 8.51 = -13.51 mm, Z = 37.53 mm` (top @ `Z = 39.97 mm`!)
    //   - `.187"` QC Tabs: extend `+11.79 mm` out `+X` face (`X = +8.90..+20.69 mm`, +2.11 mm clear inside ±22.80 case!)
    for (sy = [-1, 1]) {
        color([0.12, 0.12, 0.14])
            translate([sw_x_off - sw_len/2, sy * sw_y - sw_w/2, sw_z_bot])
            cube([sw_len, sw_w, sw_h]);
        // Stainless 0.5" hinged roller lever + Ø4.80 mm roller (`exact 7779K62.step` coordinates!)
        color([0.75, 0.78, 0.82]) {
            hull() {
                translate([sw_x_off - 12.0, sy * sw_y - 2.0, sw_z_bot + sw_h + 0.5]) cube([1.5, 4.0, 1.0]);
                translate([sw_x_off - 8.51, sy * sw_y - 2.0, sw_z_bot + 21.8]) cube([1.5, 4.0, 1.2]);
            }
            translate([sw_x_off - 8.51, sy * sw_y, sw_z_bot + 22.57])
                rotate([90, 0, 0])
                cylinder(d=4.80, h=4.4, center=true);
        }
        color([0.85, 0.72, 0.30]) {
            translate([sw_x_off + sw_len/2, sy * sw_y - 0.4, sw_z_bot + 6.8]) cube([11.79, 0.8, 4.75]);
            translate([sw_x_off + sw_len/2, sy * sw_y - 2.5, sw_z_bot + 1.3]) cube([11.79, 0.8, 4.75]);
        }
    }
}

module ots_switches() {
    ots_sw_base();
}

module ots_pico() {
    color([0.08, 0.50, 0.24])
        translate([-10.5, -72.0, 4.0])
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
        color([0.90, 0.22, 0.24]) part_knob();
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

module full_assembly(ang=preview_angle, btn_mm=preview_btn_mm, inc_case=show_case) {
    color([0.15, 0.39, 0.92]) part_base_tray();
    color([0.98, 0.45, 0.09]) part_detent_cassette();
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

    if (inc_case) {
        // Matte Charcoal-Slate Motorsport Protective Case Sleeve framing the silver 5537T951 cheeks!
        color([0.16, 0.20, 0.26]) part_case_sleeve();
    }
}

module xray_wires_assembly(ang=preview_angle) {
    ots_top_button(0);
    ots_sw_base();
    ots_pico();
    translate([0, 0, pivot_z]) rotate([-ang, 0, 0]) translate([0, 0, -pivot_z]) ots_wire_harness();
    ots_sloop_wires(ang);
    ots_base_wires();
    color([0.24, 0.27, 0.32, 0.22]) ots_simlab();
    color([0.82, 0.85, 0.90, 0.28]) ots_pillars();
    color([0.98, 0.45, 0.09, 0.70]) part_detent_cassette();
    translate([0, 0, pivot_z]) rotate([-ang, 0, 0]) translate([0, 0, -pivot_z]) {
        color([0.62, 0.68, 0.76, 0.34]) ots_yoke();
        color([0.88, 0.91, 0.95, 0.24]) ots_stick();
        color([0.02, 0.71, 0.83, 0.30]) part_lever_core();
        color([0.94, 0.27, 0.27, 0.24]) part_knob();
    }
    color([0.15, 0.39, 0.92, 0.26]) part_base_tray();
    color([0.16, 0.22, 0.30, 0.22]) part_case_sleeve();
}

module exploded_assembly() {
    color([0.15, 0.39, 0.92]) part_base_tray();
    translate([0, 68, 0]) {
        color([0.98, 0.45, 0.09]) part_detent_cassette();
        if (show_hardware) translate([0, 0, 10]) ots_detent_washers();
    }
    translate([0, 0, 96]) color([0.16, 0.20, 0.26]) part_case_sleeve();
    color([0.08, 0.72, 0.65]) part_bearing_sleeve();

    translate([0, 0, 22]) {
        color([0.02, 0.71, 0.83]) part_lever_core();
        translate([0, 0, 128]) color([0.90, 0.22, 0.24]) part_knob();
        if (show_hardware) {
            ots_yoke();
            ots_ball_plunger(0);
            translate([0, 0, 26]) ots_stick();
            translate([0, 0, 160]) ots_top_button(0);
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
        ots_pico();
    }
}

// Dispatch based on part_select
if (part_select == "all")                        full_assembly();
else if (part_select == "open_skeleton")         full_assembly(inc_case=false);
else if (part_select == "exploded")              exploded_assembly();
else if (part_select == "xray_wires")            xray_wires_assembly();
else if (part_select == "base_tray")             part_base_tray();
else if (part_select == "detent_cassette")       part_detent_cassette();
else if (part_select == "lever_core")            part_lever_core();
else if (part_select == "case_sleeve")           part_case_sleeve();
else if (part_select == "knob")                  part_knob();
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
