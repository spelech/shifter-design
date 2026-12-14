// ============================================================================
// PART 1: Unified Flat-Bed Base Tray + Captive 20AWG Raceways + Rear Pico Cradle
// ============================================================================
module part_base_tray() {
    // Flat-bed (`Z = 0.00 mm`, zero supports) unified chassis with >= 2.0 mm structural walls everywhere:
    //   - Solid `9.05 mm` compression pads under both `Y = ±29.0 mm` die springs directly over extrusion;
    //   - Keyed top-drop center pocket for swappable `detent_insert.stl` with 2x enclosed bottom M3 hex nuts + 0.20 mm sacrificial bridge;
    //   - 2x solid vertical compression pedestals @ `(X = -3.15, Y = ±46.60 mm)` with captive `1/4"-20` nylocs for steel hard stops;
    //   - Shallow top `+X` wire groove (replaces deep T-slot canyons so all captive M3 nut bosses have 2.0-4.8 mm solid walls!).
    tray_x = 20.90;
    y_rear = -66.8 - d_base_shift;
    y_front = 84.2 + d_base_shift;

    difference() {
        union() {
            // 1. Continuous flat-bed base floor plate
            translate([-tray_x, y_rear, 0.00])
                rbox([tray_x * 2, y_front - y_rear, 11.80], r=1.8);

            // 1b. Solid Rear M8 Top-Slot Rig Mounting Ear (`Y = -91.3..-69.6 mm, Z = 0..6.0 mm`, hole @ `Y = -86.3 mm`)
            translate([-13.00, y_rear - 19.70, 0.00])
                rbox([26.00, 21.70, 6.00], r=2.0);

            // 2. Front & Rear Spring Cups (`Y = ±33.8 mm`) + Steel-Stop Pedestals (`Y = ±50.92 mm`) + Switch Blocks (`Y = ±63.4 mm`)
            for (sy = [-1, 1]) {
                yb = sy > 0 ? (18.4 + d_base_shift) : -(66.8 + d_base_shift);
                translate([-tray_x, yb, 11.60])
                    rbox([tray_x * 2, 48.4, 20.20], r=1.8);

                // Reinforced `-X` outer switch-pocket flank (`X = -22.25..-18.0`, +0.55 mm inside ±22.80 case!)
                ysw_flank = sy > 0 ? (43.5 + d_base_shift) : -(66.8 + d_base_shift);
                translate([-22.25, ysw_flank, 0.00])
                    rbox([6.50, 23.30, 31.80], r=1.4);

                // Asymmetric side locator & captive M3 case-lock blocks at `Y = ±33.8 mm` (`-24.40` driver & `+34.40` far outer faces!)
                yl = sy > 0 ? (22.0 + d_base_shift) : -(36.0 + d_base_shift);
                translate([-(tray_x + case_x_extra_neg), yl, 0.00])
                    rbox([(tray_x + case_x_extra_neg) + (tray_x + case_x_extra), 14.0, 31.8], r=1.4);
            }

            // 3. Flat-Bed `+X` Low-Profile Switch-Wire Raceway (`X = 20.1..34.4` -> zero thin inner lip beside `X = 19.95..26.2` pillar pocket!)
            translate([20.10, -(40.50 + d_base_shift), 0.00])
                rbox([14.30, 81.00 + 2 * d_base_shift, 15.60], r=1.4);
            translate([18.50, -(47.00 + d_base_shift), 0.00])
                rbox([15.90, 134.00 + 2 * d_base_shift, 6.00], r=1.4);

            // 4. Flat-Bed Front Electronics Deck (`Z = 0..11.80 mm`), Bolt-Down `7618K614` Euro Terminal Pad, & Monolithic On-Edge `-X` Pi Pico U-Cradle (`0` supports!)
            translate([0, d_base_shift, 0]) {
                difference() {
                    union() {
                        translate([-24.40, 80.00, 0.00])
                            rbox([58.80, 53.50, 11.80], r=1.8);
                        translate([-24.40, 66.80, 0.00])
                            rbox([14.00, 17.20, 11.80], r=1.6);
                    }
                    // Keep rear-right R=1.40 mm U-cradle corner (-14.02, 78.80) unbroken from Z=0..31.50
                    translate([-15.42, 78.80, -0.50]) cube([1.45, 1.45, 13.00]);
                }
                _monolithic_pico_cradle(inc_hinge=false);
            }
        }

        // A. Keyed Top-Drop Center Pocket for `detent_insert.stl` with 6-sided solid bottom M3 nut walls + 2-layer stepped bridge!
        difference() {
            translate([-7.15, -20.40, -eps])
                cube([14.30, 40.80, 15.5]);
            // Keep solid diagonal bottom M3 nut corner bosses (`Z = 0..5.20 mm`) so hex nuts have >= 2.35 mm walls on all 6 flats!
            for (s = [-1, 1]) {
                translate([s * det_bolt_x, s * det_bolt_y, -1.0])
                    cylinder(d=11.60, h=6.30, $fn=36);
            }
        }
        translate([-13.80, -20.40, 5.20])
            cube([27.60, 40.80, 10.5]);
        // Lower jam-nut swing trough (`Z = 7.40..16.00, X = ±14.80, Y = ±26.00` clears optional 2nd `94846A213.step` jam nut @ ±13.40° & any wrench angle!)
        translate([-14.80, -26.00, 7.40])
            cube([29.60, 52.00, 8.60]);
        for (s = [-1, 1]) {
            translate([s * det_bolt_x, s * det_bolt_y, 5.20])
                cylinder(d=8.10, h=4.0, $fn=36);
            // Bottom-entry captive M3 hex nut (`Z = 0..2.56 mm`) + 1-layer rectangular bridge slit (`Z = 2.55..2.79 mm`) + clean `Ø3.40 mm` bore!
            translate([s * det_bolt_x, s * det_bolt_y, -eps])
                rotate([0, 0, 30])
                cylinder(d=6.55, h=2.56, $fn=6);
            translate([s * det_bolt_x - 1.70, s * det_bolt_y - 2.85, 2.55])
                cube([3.40, 5.70, 0.24]);
            translate([s * det_bolt_x, s * det_bolt_y, 2.75])
                cylinder(d=3.40, h=3.10);
        }

        // C. Side clearance reliefs for 5537T951.step aluminum pillars + `Z = +20.0 mm` backside Slot-8 bosses!
        for (sx = [-1, 1]) {
            xc = sx > 0 ? 19.95 : -26.20;
            translate([xc, -18.08, -1.0])
                cube([6.25, 36.16, 40.0]);
            xb = sx > 0 ? 17.60 : -26.20;
            translate([xb, -4.60, 14.80])
                cube([8.60, 9.20, 10.40]);
        }

        // D. Ø19.80 mm Annular Spring Cups (`Y = ±33.80 mm`) + Offset `1/4"-20` Stop Pedestals (`Y = ±50.92 mm`)!
        //    Full ±13.40° swing bay (`X = ±16.60, Y = ±26.20, Z = 15.65..34.65` clears `lever_core` + both jam nuts!)
        translate([-16.60, -26.20, 15.65])
            cube([33.20, 52.40, 19.00]);
        translate([-9.90, -spr_y, 15.40])
            cube([19.80, 2 * spr_y, 19.50]);
        translate([-5.50, -(spr_y - 3.0), pin_z_bot])
            cube([11.00, 2 * (spr_y - 3.0), spr_seat_z - pin_z_bot + 0.20]);
        for (sy = [-1, 1]) {
            translate([0, sy * spr_y, spr_seat_z])
                cylinder(d=19.80, h=19.50);
            translate([0, sy * spr_y, pin_z_bot])
                cylinder(d=14.85, h=spr_seat_z - pin_z_bot + 0.20);

            // Top-open `1/4"-20` Nyloc (`95615A120.step`: 11.15 mm AF x 7.67 mm H) hex well (`d = 12.94` -> 11.21 mm AF press fit & >=1.66 mm switch wall!)
            translate([stop_x, sy * stop_y, 23.80])
                cylinder(d=12.94, h=9.00, $fn=6);
            translate([stop_x, sy * stop_y, 16.50])
                cylinder(d=6.80, h=8.00);
        }

        // E. STEP-Verified 7779K62 (`Omron V15G51C25`) Switch Pockets (`sw_z_bot = 12.20 mm`, `sw_y = ±58.60 mm`)
        //    + 4x Captive M3 Hex Nut Slots (`>= 2.00 mm` walls to switch pocket, stop well, and `-22.25 mm` outer flank!)
        for (sy = [-1, 1]) {
            scale([1, sy, 1]) {
                translate([sw_x_off - 14.15, sw_y - 5.22, sw_z_bot - 0.05])
                    cube([28.30, 10.45, 21.00]);
                // Bottom bent COM-tab flag pocket (Omron 7779K62 bottom terminal is COM @ Z=9.94, X=-2.35..+7.65;
                //   floor @ Z=5.50 leaves 5.50 mm solid CF-PLA base and clears 7820K11 flat body Z=8.19..11.69 + Ø6.0 funnel!)
                translate([-3.20, sw_y - 5.60, 5.50])
                    cube([12.80, 11.40, sw_z_bot - 5.40]);
                // `+X` clearance bay for bottom COM & side NO `7820K11` 90° flag boots (`Z = 5.50..33.0 mm`, 5.50 mm solid floor!)
                translate([8.80, sw_y - 5.60, 5.50])
                    cube([13.20, 11.40, 27.50]);
                // Wide `+X` inward wire-exit & funnel channel (`Y = 41.60..53.40`, `>= 2.0 mm` clear of X=+6.10 M3 nut!)
                translate([9.00, sw_y - 17.00, 5.50])
                    cube([13.00, 11.80, 9.00]);
                translate([11.00, sw_y - 17.00, 5.50])
                    cube([11.00, 11.80, 27.50]);
                for (mh = [[sw_x_off - 11.10, sw_z_bot + 2.80], [sw_x_off + 11.10, sw_z_bot + 13.10]]) {
                    translate([mh[0], sw_y, mh[1]])
                        teardrop_y(d=3.35, h=24.0);
                    // Outer `Ø6.20 mm` SHCS head counterbore so `M3 x 16 mm` SHCS reaches cleanly through `Y = 48.6..51.25` nut!
                    translate([mh[0], sw_y + 7.20, mh[1]])
                        teardrop_y(d=6.20, h=4.20);
                    // Captive M3 hex nut pocket (`Y = 48.60..51.25` -> `2.05 mm` solid wall to `53.30` switch pocket!)
                    translate([mh[0], sw_y - 8.68, mh[1]])
                        rotate([90, 0, 0])
                        rotate([0, 0, 30])
                        cylinder(d=6.60, h=2.65, center=true, $fn=6);
                    translate([mh[0] - 2.90, sw_y - 10.00, mh[1]])
                        cube([5.80, 2.65, 18.0]);
                }
            }
        }

        // G. Front (`Y = +74.5 mm`) & Rear (`Y = -81.5 mm`) M8x16 Sim-Lab Top-Slot Rig Mounting Wells (`2.60 mm` front switch wall!)
        translate([0, front_bolt_y, 6.00])
            cylinder(d=16.00, h=29.0);
        translate([-9.5, front_bolt_y - 4.5, 6.00])
            cube([19.0, 11.0, 29.0]);
        translate([0, rear_bolt_y, -eps])
            cylinder(d=8.5, h=6.2);
        translate([0, front_bolt_y, -eps])
            cylinder(d=8.5, h=6.2);

        // H. 4x Side M3 Case-Sleeve Retaining Screw Bores & Top-Drop Captive M3 Hex Nut Slots @ `Y = ±spr_y`
        //    Driver `-X` nut @ `-21.75..-19.05`, Far `+X` nut @ `+29.05..+31.75` (`2.65 mm` solid outer wall on both sides!)
        for (sx = [-1, 1], yc = [-spr_y, spr_y]) {
            x_ex = sx > 0 ? case_x_extra : case_x_extra_neg;
            translate([sx * (17.2 + x_ex), yc, 22.0])
                teardrop_x(d=3.4, h=9.4);
            xn = sx > 0 ? (15.55 + x_ex) : -(18.25 + x_ex);
            translate([sx * (16.90 + x_ex), yc, 22.0])
                rotate([0, 90, 0])
                cylinder(d=6.60, h=2.70, center=true, $fn=6);
            translate([xn, yc - 2.92, 22.0])
                cube([2.70, 5.84, 12.0]);
        }

        // I. `+X` Low-Profile Switch-Wire Raceway Trough & 45°-Gabled Guide Tunnels (`X = 28.15..32.35, Z = 6.00..15.75 mm`, >=1.95 mm walls!)
        for (yr = [[-(42.0 + d_base_shift), 6.2], [-(22.2 + d_base_shift), 44.4 + 2 * d_base_shift], [35.8 + d_base_shift, 6.2]]) {
            translate([28.15, yr[0], 6.00])
                cube([4.20, yr[1], 10.20]);
        }
        hull() {
            translate([28.15, -(42.00 + d_base_shift), 6.00]) cube([4.20, 84.00 + 2 * d_base_shift, 7.80]);
            translate([30.05, -(42.00 + d_base_shift), 6.00]) cube([0.40, 84.00 + 2 * d_base_shift, 9.75]);
        }

        // J. Bolt-Down `McMaster 7618K614` (`6`-Circuit) / `7618K618` (Cut-to-Length) Euro Terminal Strip Captive M3 Nut Mounts
        //    `32.00 mm` (`4 x 8.00 mm`) spacing @ `X = [-4.50, +27.50], Y = +96.65 mm` for `2x` `M3 x 20 mm` SHCS (`12.19 mm` real STEP saddle)!
        for (xt = [tb_xc - 16.00, tb_xc + 16.00]) {
            translate([xt, tb_yc, -eps])
                rotate([0, 0, 30])
                cylinder(d=6.55, h=5.56, $fn=6);
            translate([xt - 1.70, tb_yc - 2.85, 5.55])
                cube([3.40, 5.70, 0.24]);
            translate([xt, tb_yc, 5.75])
                cylinder(d=3.40, h=6.30, $fn=24);
        }

        // K. On-Edge Pi Pico `1.45 mm` Dual-End Card Slot (translated +d_base_shift along 40x80 T-slot!)
        translate([0, d_base_shift, 0]) {
            translate([-20.75, 80.48, 10.35])
                cube([1.45, 51.34, 22.00]);
            hull() {
                translate([-23.25, 80.48, 10.35]) cube([2.60, 51.34, 4.15]);
                translate([-20.85, 80.48, 10.35]) cube([0.20, 51.34, 6.55]);
            }
            translate([-23.25, 80.48, 27.00]) cube([2.60, 51.34, 4.55]);
            translate([-23.00, 105.00, 34.40]) teardrop_x(d=2.85, h=6.50);
            translate([-15.40,  83.80, 21.00]) teardrop_x(d=2.85, h=4.50);
        }
    }
}

// ============================================================================
// PART 1-MODULAR (4-Piece MK3.5S-Friendly Base Derived 1:1 from `part_base_tray`)
//   - `base_core.stl`              (`168.3 mm` L, monolithic M8/spring/stop/detent backbone)
//   - `base_electronics.stl`       (`58.5 mm` L, on-edge Pico + USB nose + 7618K614 Euro pad)
//   - `switch_cartridge_front.stl` & `switch_cartridge_rear.stl` (`14.0 mm` L swappable switch bays)
// ============================================================================
mod_dt_clr   = 0.18;    // Crisp CF-PLA sliding/drop-in dovetail clearance per face
mod_elec_y   = 84.20 + d_base_shift;   // Main deck split seam ahead of front M8 well & behind 7618K614
mod_pico_y   = 78.80 + d_base_shift;   // Stepped `-X` seam behind Pico rear stop
mod_sw_y0    = 53.38 + d_base_shift;   // Exact inner face of `7779K62` switch pocket
mod_sw_y1    = 66.80 + d_base_shift;   // Outer switch block face
mod_sw_z0    = 6.02;    // `0.02 mm` above `+X` `Z = 6.00` low floor (eliminates coplanar CGAL touch; `+0.92 mm` clear under COM connectors!)

module _mod_elec_partition(clr=0.0) {
    difference() {
        union() {
            // `-X` Pico cradle zone (`X <= -14.00, Y >= 78.80`)
            translate([-30.0, mod_pico_y - clr, -1.0])
                cube([16.00 + clr, 70.0, 45.0]);
            // Main electronics deck (`X >= -14.00, Y >= 84.20`)
            translate([-14.00 - clr, mod_elec_y - clr, -1.0])
                cube([54.00 + clr, 65.0, 45.0]);
            // Dovetail #0 (`-X` side, `X = -16.10`, `w_neck = 5.60`, `70°`, `depth = 5.40` -> `>= 1.85 mm` walls around `-X` M3 @ `Y = 74.60`!)
            translate([-16.10, mod_pico_y + 0.05, -1.0])
                rotate([0, 0, 180])
                dovetail_prism(w_neck=5.60, depth=5.40, h=14.0, ang=70, clr=clr);
        }
        // Dovetail #1 (`X = -1.00`, `depth = 5.50`) and Dovetail #2 (`X = +21.50`, `depth = 7.20` for `>= 1.80 mm` walls around `+X` M3 @ `Y = 87.80`!)
        // Extend root `-clr - 0.50` inside `base_core` so `clr = 0.18` never slices across the dovetail neck!
        dt_cut = (clr == 0.0) ? mod_dt_clr : 0.0;
        dt_y0  = mod_elec_y - clr - 0.50;
        translate([-1.00, dt_y0, -2.0])
            dovetail_prism(w_neck=8.40, depth=5.50 + clr + 0.50, h=16.0, ang=60, clr=dt_cut);
        translate([21.50, dt_y0, -2.0])
            dovetail_prism(w_neck=7.40, depth=7.20 + clr + 0.50, h=16.0, ang=65, clr=dt_cut);
    }
}

module _mod_sw_cartridge_vol(sy, clr=0.0) {
    // Open-back U-cartridge (`X = -23.00..+20.90`, `|Y| = 53.38..66.65`, `Z = 6.02..31.80`) over `base_core`'s outward male dovetail key!
    scale([1, sy, 1])
    difference() {
        translate([-23.00, mod_sw_y0, mod_sw_z0 + (clr == 0.0 ? 0.0 : -0.05)])
            cube([43.90 + clr, (mod_sw_y1 - mod_sw_y0) - (clr == 0.0 ? 0.15 : -clr), 30.0]);
        // `base_core`'s male drop-in dovetail key (`X = -10.50`, `|Y| = 53.38..56.98`, `Z = 6.02..10.30` -> `1.70 mm` solid floor under switch!)
        dt_sw = (clr == 0.0) ? mod_dt_clr : 0.0;
        translate([-10.50, mod_sw_y0 - 0.50, mod_sw_z0 - 0.20])
            dovetail_prism(w_neck=6.00, depth=3.60 + 0.50, h=(clr == 0.0 ? 4.50 : 4.30), ang=60, clr=dt_sw);
    }
}

module _monolithic_pico_cradle(inc_hinge=true) {
    // Monolithic Billet-Style Pico Dual-End U-Cradle (`X = -25.80..-14.02, Y = 78.80..135.25, Z = 0..37.20`):
    //   1. Rear full-height 2D U-extrusion (`Z = 0..31.50`) with 2.78 mm `+X` rear M3x8 screw leg & flush R=1.40 blend to `base_core` (-24.40).
    //   2. Front lower 2D U-bolster (`Y = 127.20..135.25, Z = 0..15.10`, strictly below Z=16.96 Micro-USB shell & Z=15.75 cable plug!):
    //      Wraps around the front-bottom of the Pico PCB on all 3 sides (`-X`, `+Y` front unplug stop @ Y=133.15..135.25, & 2.65 mm `+X` lateral wall!).
    //   3. Coplanar `-X = -25.80` side plate w/ R=2.00 mm concave root fillets into top M3x8 keeper ear & front hinge knuckle.
    linear_extrude(height=31.50, convexity=6)
    difference() {
        union() {
            hull() {
                translate([-25.80 + 1.40, 78.80 + 1.40]) circle(r=1.40, $fn=36);
                translate([-22.00, 78.80]) square([1.25, 1.68]);
                translate([-25.80, 122.00]) square([5.05, 2.00]);
            }
            hull() {
                translate([-24.40, 78.80]) square([2.00, 1.68]);
                translate([-14.02 - 1.40, 78.80 + 1.40]) circle(r=1.40, $fn=36);
                translate([-16.80, 78.80]) square([1.40, 1.68]);
            }
            hull() {
                translate([-16.80, 79.40]) square([2.78, 1.50]);
                translate([-16.80 + 0.90, 86.85 - 0.90]) circle(r=0.90, $fn=28);
                translate([-14.02 - 0.90, 86.85 - 0.90]) circle(r=0.90, $fn=28);
            }
        }
        // Keep the entire inner rear U-channel wall (`X = -20.75..-16.80`) dead-square at `Y = 80.48 mm`!
        translate([-20.75, 80.48]) square([3.95, 10.00]);
    }

    // Front Lower Monolithic U-Retainer (`Z = 9.50..15.10 mm`, 100% FLUSH with `Y = 133.50` front deck edge — zero hinge overhang & zero V-groove!):
    //   - Single clean U-block (`X = -21.50..-16.85, Y = 126.00..133.50`) providing 1.72 mm `+Y` front unplug stop & 2.45 mm `+X` lateral wall!
    translate([0, 0, 9.50])
    linear_extrude(height=5.60, convexity=6)
    union() {
        // Front `+Y` stop bridge (`Y = 131.78..133.50`, flush at `Y = 133.50`!)
        hull() {
            translate([-21.50, 131.78]) square([2.40, 1.72]);
            translate([-16.85 - 0.85, 133.50 - 0.85]) circle(r=0.85, $fn=28);
            translate([-19.30, 131.78]) square([1.60, 1.72]);
        }
        // Front `+X` lateral retaining wall (`X = -19.30..-16.85`, `Y = 126.00..133.50`)
        hull() {
            translate([-19.30 + 0.85, 126.00 + 0.85]) circle(r=0.85, $fn=28);
            translate([-16.85 - 0.85, 126.00 + 0.85]) circle(r=0.85, $fn=28);
            translate([-19.30, 131.78]) square([1.60, 1.72]);
            translate([-16.85 - 0.85, 133.50 - 0.85]) circle(r=0.85, $fn=28);
        }
    }

    translate([-25.80, 0, 0])
    rotate([0, 90, 0])
    linear_extrude(height=5.05, convexity=6)
    difference() {
        offset(r=-2.00, $fn=36) offset(r=2.00, $fn=36)
        offset(r=1.30, $fn=36) offset(delta=-1.30)
        union() {
            polygon([
                [  0.00,  82.00],
                [-31.50,  82.00],
                [-31.50, 128.60],
                [-26.20, 133.50],
                [  0.00, 133.50]
            ]);
            polygon([
                [-22.00,  97.50],
                [-37.20, 100.80],
                [-37.20, 109.20],
                [-22.00, 112.50]
            ]);
            if (inc_hinge)
                hull() {
                    translate([-hinge_front_z, hinge_front_y]) circle(r=5.50, $fn=48);
                    translate([-15.10, 128.00]) square([15.10, 7.25]);
                }
        }
        translate([0.00, 70.00]) square([20.00, 85.00]);
        translate([-42.00, 70.00]) square([45.00, 14.00]);
    }
}

module _base_hinge_lug(x0, x1, y_pin, z_pin, y_root, z_top=11.80, nut_x_off=3.5) {
    // Flat-sided machined-profile clevis hinge knuckle extruded along X:
    //   - 100% dead-flat vertical X thrust faces (zero rounded `rbox` sides!) & smooth tangent nose into deck!
    w    = x1 - x0;
    xc   = 0.5 * (x0 + x1);
    sy   = (y_pin > 0) ? 1 : -1;
    y_in = y_root - sy * 5.00;
    difference() {
        translate([x0, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=w, convexity=4)
        difference() {
            hull() {
                translate([-z_pin, y_pin]) circle(r=z_pin, $fn=48);
                polygon([
                    [0,      y_in],
                    [-z_top, y_in],
                    [-z_top, y_root],
                    [0,      y_pin]
                ]);
            }
            translate([0.0, y_pin - 25.0]) square([20.0, 50.0]);
        }
        // Fixed-axle M3 self-tapping pilot bore (`Ø2.85 mm` in 7.5 mm CF-PLA lug -> screw stays stationary, no nyloc needed!)
        translate([xc, y_pin, z_pin])
            teardrop_x(d=2.85, h=w + 2.0);
    }
}

module part_base_core() {
    // Unified Structural Mechanical Core (flat on `Z = 0`, 0 supports):
    // Monolithic `M8` rig bolts, `Y = ±33.80 mm` die-spring cups, `1/4"-20` steel hard-stop pedestals, detent pocket, `+X` wire raceway,
    // & 2x integral rear M3 clamshell hinge lugs (`Y = -76.80, Z = 6.00`).
    difference() {
        union() {
            part_base_tray();
            // Rear `-X` M3 hinge lug (`X = -25.80..-18.30`, straddles rear M8 ear & clears rear switch!)
            _base_hinge_lug(x0=-25.80, x1=-18.30, y_pin=hinge_rear_y, z_pin=hinge_rear_z, y_root=-65.50 - d_base_shift, z_top=11.0, nut_x_off=3.75);
            // Rear `+X` bridge deck + M3 hinge lug (`X = +28.30..+35.80`, anchored to `+X` wire-raceway deck!)
            translate([18.50, -66.80 - d_base_shift, 0.00]) rbox([17.30, 22.00, 6.00], r=1.4);
            _base_hinge_lug(x0=28.30, x1=35.80, y_pin=hinge_rear_y, z_pin=hinge_rear_z, y_root=-65.50 - d_base_shift, z_top=11.0, nut_x_off=3.75);
        }
        _mod_elec_partition(clr=mod_dt_clr);
        for (sy = [-1, 1]) _mod_sw_cartridge_vol(sy, clr=0.12);
        // Horizontal `-X` & `+X` M3x16 side-lock bores & captive M3 nuts for `base_electronics` (+d_base_shift rigid translation!)
        translate([-19.50, 74.60 + d_base_shift, 5.90]) teardrop_x(d=3.40, h=12.00);
        translate([-23.85, 74.60 + d_base_shift, 5.90]) teardrop_x(d=6.20, h=5.20);
        translate([-16.10, 74.60 + d_base_shift, 5.90]) rotate([0, 90, 0]) cylinder(d=6.60, h=2.75, center=true, $fn=6);
        translate([-17.48, 74.60 + d_base_shift - 2.95, 5.90]) cube([2.76, 5.90, 20.00]);
        translate([24.50, 87.80 + d_base_shift, 5.90]) teardrop_x(d=3.40, h=12.00);
        translate([21.50, 87.80 + d_base_shift, 5.90]) rotate([0, 90, 0]) cylinder(d=6.60, h=2.70, center=true, $fn=6);
        translate([20.15, 87.80 + d_base_shift - 2.92, 5.90]) cube([2.70, 5.84, 20.00]);
        // Re-drill both rear fixed-axle M3 hinge bores in outer difference so nothing ever occludes them!
        translate([-22.05, hinge_rear_y, hinge_rear_z]) teardrop_x(d=2.85, h=11.00);
        translate([ 32.05, hinge_rear_y, hinge_rear_z]) teardrop_x(d=2.85, h=11.00);
    }
}

// Symmetric 3-Piece Split of `base_core` (`Y = ±22.60 mm`, strictly outside `5537T951` side cheeks & `detent_insert` pocket!):
//   - `base_core_center` (`~12 g`): 100% monolithic `5537T951` side cheeks + `detent_insert` pocket (`2.02 mm` solid walls!)
//   - `base_core_rear`   (`~37 g`): rear spring/stop/switch/hinge/M8 rig bolt
//   - `base_core_front`  (`~39 g`): front spring/stop/switch/M8 rig bolt + `base_electronics` dovetail
module _core_end_partition(sy=1, clr=0.0) {
    scale([1, sy, 1])
    difference() {
        translate([-30.0, core_split_y - clr, -1.0])
            cube([70.0, 95.0, 40.0]);
        dt_cut = (clr == 0.0) ? mod_dt_clr : 0.0;
        dt_y0  = core_split_y - clr - 0.50;
        translate([-11.00, dt_y0, -2.0])
            dovetail_prism(w_neck=7.20, depth=4.80 + clr + 0.50, h=9.60, ang=62, clr=dt_cut);
        translate([ 11.00, dt_y0, -2.0])
            dovetail_prism(w_neck=7.20, depth=4.80 + clr + 0.50, h=9.60, ang=62, clr=dt_cut);
        translate([ 25.20, dt_y0, -2.0])
            dovetail_prism(w_neck=5.80, depth=4.80 + clr + 0.50, h=8.10, ang=65, clr=dt_cut);
    }
}

module part_base_core_center() {
    difference() {
        part_base_core();
        _core_end_partition(sy= 1, clr=mod_dt_clr);
        _core_end_partition(sy=-1, clr=mod_dt_clr);
    }
}

module part_base_core_front() {
    intersection() {
        part_base_core();
        _core_end_partition(sy=1, clr=0.0);
    }
}

module part_base_core_rear() {
    intersection() {
        part_base_core();
        _core_end_partition(sy=-1, clr=0.0);
    }
}

module part_base_electronics() {
    // Front Electronics Tray (`67.6 x 61.6 x 37.2 mm`, `~35 g`, flat on `Z = 0`, 0 supports):
    // Rigidly translated `+d_base_shift` along the `40x80` T-slot so already-printed `base_electronics.stl` mates 1:1 with zero reprint!
    translate([0, d_base_shift, 0])
    difference() {
        union() {
            // 1. Clean monolithic Z = 11.80 base deck (`X = -24.40..+34.40`, matches `base_core_front` `-24.40`!)
            intersection() {
                difference() {
                    union() {
                        translate([-24.40, 72.00, 0.00]) rbox([58.80, 61.50, 11.80], r=1.4);
                        // Gentle 2.1° continuous +X flank blend (`+34.40 @ Y=95 -> +35.80 @ Y=133.5`, zero abrupt step!)
                        hull() {
                            translate([28.30,  95.00, 0.00]) cube([6.10, 2.00, 11.80]);
                            translate([28.30, 128.50, 0.00]) cube([7.50, 5.00, 11.80]);
                        }
                    }
                    // Keep rear-right R=1.40 mm U-cradle fillet (-14.02, 78.80) unbroken from Z=0..31.50!
                    hull() {
                        translate([-15.42, 78.75, -0.50]) cube([1.45, 0.10, 13.00]);
                        translate([-14.05, 78.75, -0.50]) cube([0.10, 1.45, 13.00]);
                    }
                }
                translate([0, -d_base_shift, 0]) _mod_elec_partition(clr=0.0);
            }
            // 2. Monolithic 2D-extruded Pico U-cradle & sculpted `-X` side plate
            _monolithic_pico_cradle(inc_hinge=true);
            // 3. Crisp flat-sided tangent front hinge knuckles (`-X`: -25.80..-18.30, `+X`: +28.30..+35.80)
            _base_hinge_lug(x0=-25.80, x1=-18.30, y_pin=135.50, z_pin=hinge_front_z, y_root=133.50, z_top=11.80);
            _base_hinge_lug(x0= 28.30, x1= 35.80, y_pin=135.50, z_pin=hinge_front_z, y_root=133.50, z_top=11.80);
        }

        // A. Euro Terminal Strip (`7618K614`) 2x M3x20 bores + bottom captive M3 hex nuts
        for (xt = [tb_xc - 16.00, tb_xc + 16.00]) {
            translate([xt, 96.65, -eps]) rotate([0, 0, 30]) cylinder(d=6.55, h=5.56, $fn=6);
            translate([xt - 1.70, 96.65 - 2.85, 5.55]) cube([3.40, 5.70, 0.24]);
            translate([xt, 96.65, 5.75]) cylinder(d=3.40, h=6.30, $fn=24);
        }

        // B. On-Edge Pico `1.45 mm` full-height dual-end card slot (`Y = 80.48..131.82` -> 51.34 mm clear, 1.68 mm rear `-Y` & 1.68 mm front `+Y` stops!)
        translate([-20.75, 80.48, 10.35]) cube([1.45, 51.34, 22.00]);
        hull() {
            translate([-23.25, 80.48, 10.35]) cube([2.60, 51.34, 4.15]);
            translate([-20.85, 80.48, 10.35]) cube([0.20, 51.34, 6.55]);
        }
        translate([-23.25, 80.48, 27.00]) cube([2.60, 51.34, 4.55]);
        translate([-23.00, 105.00, 34.40]) teardrop_x(d=2.85, h=6.50);
        translate([-15.40,  83.80, 21.00]) teardrop_x(d=2.85, h=4.50);

        // C. Dovetail side-lock M3x16 bores & open DT0 top-drop M3 nut slot
        translate([ 28.50, 87.80, 5.90]) teardrop_x(d=3.40, h=13.00);
        translate([ 34.45, 87.80, 5.90]) teardrop_x(d=6.20, h=6.20);
        translate([-18.80, 74.60, 5.90]) teardrop_x(d=3.40, h=10.00);
        translate([-16.10, 74.60, 5.90]) rotate([0, 90, 0]) cylinder(d=6.60, h=2.70, center=true, $fn=6);
        translate([-17.45, 74.60 - 2.92, 5.90]) cube([2.70, 5.84, 20.00]);

        // D. Both front fixed-axle M3 hinge pilot bores (`Ø2.85 mm`)
        translate([-22.05, 135.50, hinge_front_z]) teardrop_x(d=2.85, h=10.50);
        translate([ 32.05, 135.50, hinge_front_z]) teardrop_x(d=2.85, h=10.50);
    }
}

module part_switch_cartridge(sy=1, for_print=true) {
    // Swappable Switch Cartridge (`43.2 x 14.0 x 26.3 mm`, `~12 g`, flat on `Z = 0`, 0 supports, 0 extra fasteners):
    // Drops straight down onto `base_core`'s `Z = 5.50 mm` datum shelf over the `60°` dovetail key & clamps via the 2x M3x16 switch bolts.
    translate([0, 0, for_print ? -mod_sw_z0 : 0])
    intersection() {
        part_base_tray();
        _mod_sw_cartridge_vol(sy, clr=0.0);
    }
}

module part_base_modular_assembled() {
    color([0.14, 0.39, 0.92]) part_base_core_rear();
    color([0.48, 0.36, 0.92]) part_base_core_center();
    color([0.08, 0.65, 0.72]) part_base_core_front();
    color([0.06, 0.72, 0.51]) part_base_electronics();
    color([0.96, 0.62, 0.04]) part_switch_cartridge(1, for_print=false);
    color([0.92, 0.35, 0.05]) part_switch_cartridge(-1, for_print=false);
}

// ============================================================================
// PART 2: Top-Drop Bolt-In Curved 3-Washer Detent Insert (-12.94°, 0°, +12.94°)
// ============================================================================
module part_detent_insert() {
    // Swappable ~7 g wear puck drops straight down into `base_tray`'s keyed center pocket and bolts down
    // with 2x flush M3x8 SHCS into enclosed captive M3 hex nuts at diagonal corners `(±10.20, ±16.80)`.
    difference() {
        union() {
            // Center keel (`X = -7.00..+7.00, Y = -20.20..+20.20, Z = 0.00..7.20 mm`) with corner reliefs around bottom M3 nut bosses!
            difference() {
                translate([-7.00, -20.20, 0.00])
                    rbox([14.00, 40.40, 7.20], r=1.4);
                for (s = [-1, 1]) {
                    translate([s * det_bolt_x, s * det_bolt_y, -0.50])
                        cylinder(d=12.00, h=5.85, $fn=36);
                }
            }

            // Side shoulders (`X = -13.25..+13.25, Y = -20.20..+20.20, Z = 5.25..7.55 mm`) key into `base_tray` pocket
            translate([-13.25, -20.20, 5.25])
                rbox([26.50, 40.40, 2.30], r=1.6);

            // 2x Diagonal Flush-Counterbored M3x8 SHCS Mounting Bosses @ `(±10.20, ±16.80)` (`Z = 5.25..11.20 mm`, +3.30 mm clear of jam nut!)
            for (s = [-1, 1]) {
                translate([s * det_bolt_x, s * det_bolt_y, 5.25])
                    cylinder(d=7.80, h=5.95, $fn=36);
            }
        }

        // Precision `R = 56.00 mm` pivot-concentric concave detent track (`16.40 mm` wide clears Ø15.88 mm plunger body!)
        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(r=r_det, h=16.40, center=true, $fn=128);

        // 3x `#10` Grade-8 washer seats (`1.68 mm` seat for 0.036"-0.065" `98023A114` range; Ø12.94 cuts merge to r=57.06 mm so even 0.914 mm thin lots sit +0.32 mm proud!) + CA-glue relief grooves
        for (wa = [-pocket_deg, 0.0, pocket_deg]) {
            translate([0, 0, pivot_z])
                rotate([-wa, 0, 0])
                translate([0, 0, -r_det - washer_t - 0.03]) {
                    cylinder(d=washer_od + fit_slide, h=washer_t + 4.00, $fn=48);
                    translate([-4.8, -0.75, -0.50]) cube([9.6, 1.50, 0.60]);
                    translate([-0.75, -4.8, -0.50]) cube([1.50, 9.6, 0.60]);
                }
        }

        // 2x Diagonal M3x8 SHCS Through-Bores (`Ø3.4 mm`) + Flush SHCS Counterbores (`Z = 8.15..11.45 mm` -> `2.90 mm` solid clamp floor!)
        for (s = [-1, 1]) {
            translate([s * det_bolt_x, s * det_bolt_y, 4.80])
                cylinder(d=3.40, h=6.80, $fn=28);
            translate([s * det_bolt_x, s * det_bolt_y, 8.15])
                cylinder(d=6.20, h=3.30, $fn=32);
        }
    }
}

