// ============================================================================
// LIGHTED-BUTTON HARNESS (4x 22 AWG: NO, LED+, COM, LED-) -> 3x inline 8904T11 Wagos -> Pico pigtails
// ============================================================================
// SMOOTH ARC-FILLETED 22 AWG HARNESSES ON `base_tray` + `6x` `8904T11` WAGOS
// Zero chassis/switch wires or Wago mounts in `case_sleeve` (only short Pico pigtails drop down to `base_tray`!).
// Every fixed 22 AWG lead obeys `R_min >= 5.5 mm` (`> 3.3x` OD); dynamic flex loop obeys `R_min >= 8.4 mm` (`> 5.1x` OD)!
// ============================================================================
awg22_d      = 1.65;                                   // 22 AWG stranded PVC hookup wire OD
btn_term_r   = 3.80;                                   // lighted 19 mm button: 4x .110" solder lugs on Ø7.6 mm circle
btn_term_ang = [45, 225, 315, 135];                    // NO, LED+, COM, LED-
btn_wire_off = [[0.6, 0.6, 0.6], [-0.6, -0.6, 0.6], [0.6, -0.6, -0.6], [-0.6, 0.6, -0.6]];
btn_exit_off = [[0.85, 0.85], [-0.85, 0.85], [0.85, -0.85], [-0.85, -0.85]];   // (X, Z) at hub exit
btn_exit     = [14.80, 26.60, 60.80];                  // lever_core enclosed 45° conduit exit, clearing angled +X hub cheek
btn_wire_col = [[0.95, 0.22, 0.22], [0.98, 0.80, 0.15], [0.20, 0.22, 0.26], [0.45, 0.45, 0.50]];
// McMaster 7618K614 = Molex M800-01-06-5-M1 Touch-Safe 6-Circuit Screw-Clamp Euro Terminal Block (STEP-verified 45.46 x 18.29 x 19.05 mm)
//   - 8.00 mm pole pitch (`xp = [-8.5, -0.5, +7.5, +15.5, +23.5, +31.5] mm`), `Ø2.794 mm` internal brass wire bores @ `Z = tb_z0 + 8.72 = 17.57 mm`
//   - 2 dedicated GND poles (`Pole 1 = Button GND`, `Pole 4 = Switch GND`): max 2 matched `20-22 AWG` wires per clamp (`0` heat-shrink splices!)
tb_len      = 45.461; tb_w = 18.288; tb_h = 19.050;
tb_wire_z   = tb_z0 + 8.715;                           // 20.565 mm exact `7618K614.step` brass barrel centerline
tb_y_in_neg = tb_yc - 6.45;                            // 90.20 mm PVC insulation seat inside -Y polyamide funnel (`4.19 x 5.59 mm`)
tb_y_in_pos = tb_yc + 6.45;                            // 103.10 mm PVC insulation seat inside +Y polyamide funnel (`4.19 x 5.59 mm`)
function tb_pole_x(k) = tb_xc - 20.00 + 8.00 * k;      // k = 0..5 -> [-8.50, -0.50, 7.50, 15.50, 23.50, 31.50]
pico_top_pad_x = pico_x_mid + 1.40;                    // -18.60 mm (+X side of top-edge `Pins 1-20` @ `Z = 29.89 mm`, zero PCB touch!)
pico_top_pad_z = pico_z_mid + 8.89;                    // 29.89 mm
function pico_pin_y(n) = (pico_y_rear + 51.00) - 1.37 - (n - 1) * 2.54;
function lever_pt(p, ang) = [p[0], p[1] * cos(ang) + (p[2] - pivot_z) * sin(ang),
                             pivot_z - p[1] * sin(ang) + (p[2] - pivot_z) * cos(ang)];
function btn_body_bot() = knob_z0 + knob_h - 2.8 - 21.0;

function wire_harness_paths() = [
    for (i = [0 : 3])
        let(o = btn_wire_off[i], e = btn_exit_off[i], a = btn_term_ang[i])
        fillet_path_3d([
            [btn_term_r * cos(a), btn_term_r * sin(a), btn_body_bot() - 7.1],
            [btn_term_r * cos(a), btn_term_r * sin(a), 247.5],
            [o[0], o[1], 241.0],
            [o[0], o[1], 67.6 + o[2]],
            [9.20 + o[0], 11.8 + o[1], 64.6 + o[2]],
            [10.40 + e[0], 20.5, btn_exit[2] + e[1]],
            [btn_exit[0] + e[0], btn_exit[1], btn_exit[2] + e[1]]
        ], r=6.0)
];

function sloop_wire_paths(ang=0) =
    let(txs = [tb_pole_x(2) - 0.20, tb_pole_x(0) - 0.20, tb_pole_x(1) + 0.60, tb_pole_x(1) - 0.80])
    [
        // 0: NO -> Pole 2 (`GP4`), 1: LED+ -> Pole 0 (`GP5`), 2: COM & 3: LED- -> Pole 1 (`Button GND`, 2 wires in Ø2.79 mm clamp, 0 splices!)
        for (i = [0 : 3])
            let(e  = btn_exit_off[i],
                tx = txs[i],
                p0 = lever_pt([btn_exit[0] + e[0], btn_exit[1], btn_exit[2] + e[1]], ang),
                p1 = lever_pt([18.50 + e[0], 39.5, 59.50 + e[1]], ang))
            bezier5_pts(p0, p1, [24.5 + e[0], 64.5 + d_base_shift, 42.5 + e[1]], [tx - 0.70, 76.0 + d_base_shift, 21.6 + (e[1] > 0 ? 0.5 : 0.0)], [tx, tb_y_in_neg, tb_wire_z], n=22)
    ];

function pico_pigtail_specs() = [
    // [pin, pole_idx, z_mid] — Top-edge Pico `Pins 3..8` (`Z = 29.89 mm`) -> `+Y` Euro terminal mouths (`R_min = 5.90 mm`)
    [7, 0, tb_wire_z],         // Button LED+ (`GP5`) -> Pole 0 (`X = -8.50`)
    [8, 1, tb_wire_z],         // Button GND  (`GND`) -> Pole 1 (`X = -0.50`)
    [6, 2, tb_wire_z],         // Button NO   (`GP4`) -> Pole 2 (`X = +7.50`)
    [5, 3, tb_wire_z],         // Front Sw NO (`GP3`) -> Pole 3 (`X = +15.50`)
    [3, 4, tb_wire_z + 6.20],  // Switch GND  (`GND`) -> Pole 4 (`X = +23.50`, arches 6.2 mm cleanly over Pin 4!)
    [4, 5, tb_wire_z]          // Rear Sw NO  (`GP2`) -> Pole 5 (`X = +31.50`)
];

function pico_pigtail_paths() = [
    for (sp = pico_pigtail_specs())
        let(py = pico_pin_y(sp[0]),
            px = tb_pole_x(sp[1]),
            zm = sp[2])
        fillet_path_3d([
            [pico_top_pad_x, py, pico_top_pad_z],
            [px, py, zm],
            [px, tb_y_in_pos, tb_wire_z]
        ], r=5.9)
];

function base_wire_paths() =
    let(fx_no  = sw_flag_mouth + 7.62 + 5.19,
        fx_com = sw_com_flag_mouth + 7.62 + 5.19)
    [
        // 0: Rear switch NO -> Pole 5 (`GP2`, `X = +31.50`) via `base_tray` low `+X` raceway (`Z = 12.0 mm`)
        fillet_path_3d([
            [fx_no, -(sw_y - 9.97), sw_tab_z[0]],
            [31.20, -(44.00 + d_base_shift), 12.00],
            [31.20,  62.00 + d_base_shift,   12.00],
            [tb_pole_x(5), 76.00 + d_base_shift, tb_wire_z],
            [tb_pole_x(5), tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 1: Rear switch COM -> Pole 4 right (`Switch GND`, `X = +24.40`) via `base_tray` low `+X` raceway (`Z = 9.0 mm`)
        fillet_path_3d([
            [fx_com, -(sw_y - 9.97), sw_com_z],
            [29.25, -(45.20 + d_base_shift),  9.00],
            [29.25,  58.00 + d_base_shift,    9.00],
            [29.25,  70.00 + d_base_shift,   tb_wire_z],
            [tb_pole_x(4) + 0.90, 79.50 + d_base_shift, tb_wire_z],
            [tb_pole_x(4) + 0.90, tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 2: Front switch NO -> Pole 3 (`GP3`, `X = +15.50`, passes outboard of `X = 20.90` switch block @ `X = 24.55`)
        fillet_path_3d([
            [fx_no, sw_y - 9.97, sw_tab_z[0]],
            [24.80, 71.50 + d_base_shift, tb_wire_z],
            [tb_pole_x(3), 78.50 + d_base_shift, tb_wire_z],
            [tb_pole_x(3), tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 3: Front switch COM -> Pole 4 left (`Switch GND`, `X = +22.60`, exits `+X` channel @ `X = 26.80`)
        fillet_path_3d([
            [fx_com, sw_y - 9.97, sw_com_z],
            [26.80, 54.00 + d_base_shift, 14.50],
            [26.80, 73.50 + d_base_shift, tb_wire_z],
            [tb_pole_x(4) - 0.90, 80.50 + d_base_shift, tb_wire_z],
            [tb_pole_x(4) - 0.90, tb_y_in_neg, tb_wire_z]
        ], r=5.9)
    ];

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
    // 4x solder lugs (switch NO/COM + LED +/-) under the lighted button body
    color([0.85, 0.72, 0.30])
    for (a = btn_term_ang)
        rotate([0, 0, a])
            translate([btn_term_r - 0.25, -1.40, bz - 21.0 - 6.2])
            cube([0.50, 2.80, 6.2]);
}

module ots_wire_harness() {
    paths = wire_harness_paths();
    for (i = [0 : 3])
        color(btn_wire_col[i]) wire_polyline(paths[i], d=awg22_d);
}

module ots_sloop_wires(ang=0) {
    paths = sloop_wire_paths(ang);
    for (i = [0 : 3])
        color(btn_wire_col[i]) wire_polyline(paths[i], d=awg22_d);
}

module ots_terminal_strip() {
    // Direct manifold mesh import of the genuine McMaster-Carr `7618K614.step` B-Rep (`Molex M800-01-06-5-M1`, 19 solids):
    //   - `mcmaster_7618K614_housing.stl`: exact sculpted 6-pole twin-chimney polyamide housing, 5.33 mm standoff arches, & 12.19 mm bolt saddles
    //   - `mcmaster_7618K614_hardware.stl`: 12x STEP slotted M3 wire-protector screw heads + 6x internal Ø2.80 mm brass feed-through barrels
    translate([tb_xc, tb_yc, tb_z0]) {
        color([0.93, 0.94, 0.96])
            vendor_7618K614_housing();
        color([0.85, 0.70, 0.26])
            vendor_7618K614_hardware();
    }
}

module ots_wagos() {
    // Backwards-compatible mesh-group alias for the 32-group WebGL motion simulator packer
    ots_terminal_strip();
}

module ots_pico_pigtails() {
    paths = pico_pigtail_paths();
    cols  = [
        [0.98, 0.80, 0.15], [0.20, 0.22, 0.26], [0.95, 0.22, 0.22],
        [0.22, 0.62, 0.98], [0.25, 0.27, 0.32], [0.18, 0.84, 0.45]
    ];
    for (k = [0 : 5])
        color(cols[k]) wire_polyline(paths[k], d=awg22_d);
}

module ots_base_wires() {
    paths = base_wire_paths();
    cols  = [[0.18, 0.84, 0.45], [0.25, 0.27, 0.32], [0.22, 0.62, 0.98], [0.20, 0.22, 0.26]];
    for (k = [0 : 3])
        color(cols[k]) wire_polyline(paths[k], d=awg22_d);
}

module ots_pico_screws() {
    // 2x Standard M3 x 8 mm SHCS Pi Pico Keepers (0 M2 hardware!):
    //   1. Top vertical-lock M3x8 @ Y=105.0, Z=34.40 (Ø5.5 mm head overhangs PCB top @ Z=31.50)
    //   2. Side anti-tilt M3x8 through `+X` guard pillar @ Y=83.80, Z=21.00 (snugs bare PCB flat to `-X` wall)
    color([0.25, 0.27, 0.30]) {
        translate([-25.00, 105.00 + d_base_shift, 34.40]) rotate([0, 90, 0]) cylinder(d=2.75, h=5.50, $fn=24);
        translate([-19.50, 105.00 + d_base_shift, 34.40]) rotate([0, 90, 0]) cylinder(d=5.50, h=3.00, $fn=24);
        translate([-19.45,  83.80 + d_base_shift, 21.00]) rotate([0, 90, 0]) cylinder(d=2.75, h=5.40, $fn=24);
        translate([-14.00,  83.80 + d_base_shift, 21.00]) rotate([0, 90, 0]) cylinder(d=5.50, h=3.00, $fn=24);
    }
}

module ots_usb_cable() {
    // Straight Micro-USB B plug mated to on-edge forward-pointing Pico (`X = -18.24, Z = 21.00 mm`)
    ux = pico_x_mid + 1.76;   // -18.24 mm receptacle centerline
    uz = pico_z_mid;          // 21.00 mm receptacle centerline
    color([0.78, 0.80, 0.84])
        translate([ux - 0.90, pico_y_rear + 48.10, uz - 3.43])
            cube([1.80, 3.70, 6.86]);
    color([0.12, 0.12, 0.14]) {
        // Straight Micro-USB molded overmold (`7.0 x 16.0 x 10.5 mm`) + strain-relief boot + cable
        translate([ux - 3.50, pico_y_rear + 53.40, uz - 5.25]) cube([7.00, 16.00, 10.50]);
        translate([ux, pico_y_rear + 69.40, uz]) rotate([-90, 0, 0]) cylinder(d1=6.20, d2=4.20, h=9.00, $fn=24);
        wire_polyline([[ux, pico_y_rear + 78.0, uz], [ux, 180.0, uz - 4.0], [ux, 200.0, uz - 18.0]], d=3.50);
    }
}

module ots_zip_ties() {
    // Obsolete: front USB zip-tie deleted in v7.1+ (7618K614 bolts down directly via 2x M3x20 SHCS).
}

module ots_bearings() {
    // 2x Genuine `mcmaster_6338K453.step`: SAE 841 Oil-Embedded Sintered Bronze Flanged Sleeve Bearings
    //   - Flange seats flush against `lever_core` cheek (`|X| = 16.17..17.76 mm`, +0.02 mm clear of cheek face)
    color([0.78, 0.56, 0.24])
    for (sx = [-1, 1]) {
        x_center = sx * (lever_cheek_x + 0.02 + bushing_flg_t - bushing_l / 2);
        translate([x_center, 0, pivot_z])
            rotate([0, sx > 0 ? 90 : -90, 0])
            vendor_mcmaster_6338K453();
    }
}

module ots_return_springs(ang=0) {
    // 2x Genuine `mcmaster_9573K32.step` die springs, compressed dynamically to live height `h_sp`
    color([0.16, 0.48, 0.92])
    for (sy = [-1, 1]) {
        dz = sy * spr_y * sin(-ang);
        h_sp = max(24.0, (spr_top0_z + dz) - spr_seat_z);
        translate([0, sy * spr_y, spr_seat_z + h_sp / 2])
            scale([1, 1, h_sp / 38.10])
            rotate([90, 0, 0])
            vendor_mcmaster_9573K32();
    }
}

module ots_yoke_bolts() {
    // 1. 2x FREE `1/4"-20 x 1/2"` (12.7 mm) flanged button-head screws + 2x `95615A120` nylocs @ `Y = ±12.70 mm`!
    color([0.22, 0.25, 0.30]) {
        for (yc = [-12.70, 12.70]) {
            translate([0, yc, 48.4]) cylinder(d=6.35, h=12.7);
            translate([0, yc, 45.2]) cylinder(d=13.5, h=3.2);
            translate([0, yc, 54.05 + 3.975]) rotate([0, 0, 90]) rotate([90, 0, 0]) vendor_mcmaster_95615A120();
        }
        // 2. 1x `M3 x 12 mm` SHCS + 1x Captive M3 Hex Nut (`lever_core` rear `-Y` set screw @ `X = 0, Y = -15.20, Z = 75.60`)
        translate([0, -16.20, 75.60])
            rotate([-90, 0, 0]) cylinder(d=3.0, h=9.50);
        translate([0, -19.20, 75.60])
            rotate([-90, 0, 0]) cylinder(d=5.5, h=3.00);
        translate([0, -11.95, 75.60])
            rotate([90, 0, 0]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
        // 3. 1x `M3 x 10 mm` SHCS + 1x Captive M3 Hex Nut (`knob` rear axial lock @ `X = 0, Z = 241.40 mm`)
        translate([0, -14.60, 241.40])
            rotate([-90, 0, 0]) cylinder(d=3.0, h=6.20);
        translate([0, -17.60, 241.40])
            rotate([-90, 0, 0]) cylinder(d=5.5, h=3.0);
        translate([0, -11.90, 241.40])
            rotate([90, 0, 0]) rotate([0, 0, 30]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
    }
}

module ots_stop_bolts() {
    // v6.2 All-Metal Adjustable Positive Hard-Stop Pedestal Hardware (`Y = ±46.20 mm`):
    //   - Uses 2x SPARE `1/4"-20 x 1/2"` steel flanged button-head screws (free with `47065T259`)
    //     + 2x `95615A120` `1/4"-20` nylon-insert locknuts!
    //   - Domed `Ø13.5 mm` steel head sits at `Z = 37.07 mm` so `47065T259` lands steel-on-aluminum at `±13.40°`!
    for (sy = [-1, 1]) {
        color([0.92, 0.68, 0.16])
            translate([stop_x, sy * stop_y, 23.85 + 3.975])
            rotate([0, 0, 90]) rotate([90, 0, 0]) vendor_mcmaster_95615A120();
        color([0.78, 0.82, 0.88]) {
            translate([stop_x, sy * stop_y, stop_head_z - 3.20 - 12.70])
                cylinder(d=6.35, h=12.70);
            translate([stop_x, sy * stop_y, stop_head_z - 3.20])
                cylinder(d1=13.50, d2=10.50, h=3.20);
        }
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
        // 2x Free M8x16 top-slot rig bolts (rear & front base_tray ears, +0.05 mm above Z=6.00 terrace to avoid coplanar CSG touch)
        for (ym = [rear_bolt_y, front_bolt_y]) {
            translate([0, ym, -8.40]) cylinder(d=8.0, h=16.0);
            translate([0, ym,  6.05]) cylinder(d=14.8, h=1.56);
            translate([0, ym,  7.61]) cylinder(d=13.8, h=3.30);
        }
        // Precision Ground Alloy-Steel Socket Head Shoulder Screw (`mcmaster_91259A591.step`, 5/16" x 2" shoulder, 1/4"-20 thread)
        //   + 1/4" flat washer + Genuine `mcmaster_95615A120.step` locknut clamping solidly on right plate (`X = +26.00 mm`)!
        translate([-26.00, 0, pivot_z])
            rotate([0, -90, 0]) vendor_mcmaster_91259A591();
        translate([26.00, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=15.88, h=1.60);
        translate([27.60 + 3.975, 0, pivot_z])
            rotate([0, 0, 90]) vendor_mcmaster_95615A120();

        // 4x Fixed-Axle M3x16 SHCS Clamshell Hinge Bolts (flush `-28.70` / `+38.70` clevis ears!)
        for (hp = [[hinge_rear_y, hinge_rear_z], [hinge_front_y, hinge_front_z]]) {
            translate([-28.70, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=2.75, h=10.40, $fn=24);
            translate([-31.85, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.00, $fn=24);
            translate([28.30, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=2.75, h=10.40, $fn=24);
            translate([38.85, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.00, $fn=24);
        }
        // 2x Flush M3x16 SHCS + Captive M3 Hex Nuts (Modular Base Dovetail Side-Lock Bolts @ Y=74.60+d_base_shift & Y=87.80+d_base_shift, Z=5.90)
        translate([-24.45, 74.60 + d_base_shift, 5.90]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.0, $fn=24);
        translate([-22.00, 74.60 + d_base_shift, 5.90]) rotate([0, 90, 0]) cylinder(d=3.0, h=8.0, $fn=24);
        translate([-16.10, 74.60 + d_base_shift, 5.90]) rotate([0, 90, 0]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
        translate([31.45, 87.80 + d_base_shift, 5.90])  rotate([0, 90, 0]) cylinder(d=5.5, h=3.0, $fn=24);
        translate([20.00, 87.80 + d_base_shift, 5.90])  rotate([0, 90, 0]) cylinder(d=3.0, h=12.0, $fn=24);
        translate([21.50, 87.80 + d_base_shift, 5.90])  rotate([0, 90, 0]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
        // 8x (4 pairs) Ø6 x 3 mm Neodymium Clamshell Seam Magnets @ Y = 0
        color([0.82, 0.85, 0.90])
        for (mp = [[-19.50, 82.10], [18.00, 82.10], [31.00, 82.10], [31.00, 38.00]], sy = [-1, 1]) {
            translate([mp[0], sy > 0 ? 0.15 : -(0.15 + 3.0), mp[1]])
                rotate([-90, 0, 0]) cylinder(d=6.0, h=3.0, $fn=28);
        }
        // 2x Diagonal Flush M3x8 SHCS + 2x Captive M3 Hex Nuts (Detent-Insert Screws @ `(±det_bolt_x, ±det_bolt_y)`)
        for (s = [-1, 1]) {
            translate([s * det_bolt_x, s * det_bolt_y, 0.15])
                cylinder(d=3.0, h=8.00);
            translate([s * det_bolt_x, s * det_bolt_y, 8.15])
                cylinder(d=5.5, h=3.00);
            translate([s * det_bolt_x, s * det_bolt_y, 0.05])
                rotate([0, 0, 30]) cylinder(d=6.35, h=2.40, $fn=6);
        }
        // 4x Microswitch M3x16 SHCS + 4x Captive M3 Hex Nuts (`7779K62` @ `Y = ±58.60 mm`)
        for (sy = [-1, 1]) {
            for (mh = [[sw_x_off - 11.10, sw_z_bot + 2.80], [sw_x_off + 11.10, sw_z_bot + 13.10]]) {
                translate([mh[0], sy * (sw_y - 1.80), mh[1]])
                    rotate([90, 0, 0]) cylinder(d=3.0, h=16.0, center=true);
                translate([mh[0], sy * (sw_y + 7.70), mh[1]])
                    rotate([90, 0, 0]) cylinder(d=5.5, h=3.0, center=true);
                translate([mh[0], sy * (sw_y - 8.68), mh[1]])
                    rotate([90, 0, 0]) rotate([0, 0, 30]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
            }
        }
        // 2x Euro Terminal Strip (`7618K614`) Top-Down M3x20 SHCS + 2x Bottom Captive M3 Hex Nuts (`12.19 mm` real STEP saddle!)
        for (xt = [tb_xc - 16.00, tb_xc + 16.00]) {
            translate([xt, tb_yc, 4.10])
                cylinder(d=2.80, h=20.00, $fn=18);
            translate([xt, tb_yc, tb_z0 + 12.25])
                cylinder(d=5.12, h=3.00, $fn=20);
            translate([xt, tb_yc, 3.05])
                rotate([0, 0, 30]) cylinder(d=6.35, h=2.40, $fn=6);
        }
    }
}

module ots_nut_insertion_corridors() {
    // Swept drop-in corridors verifying NO captive nut pocket is ever roofed over or trapped inside a blind cave!
    // 1. Modular base dovetail M3 nuts (`DT0` @ X=-16.10; `DT2` @ X=+21.50 -> drop straight down from Z=+22)
    for (np = [[-16.10, 74.60 + d_base_shift], [21.50, 87.80 + d_base_shift]])
        translate([np[0] - 1.20, np[1] - 2.75, 5.90]) cube([2.40, 5.50, 16.00]);
    // 2. 4x Microswitch M3 nuts (`Y = ±(sw_y - 8.68)` -> drop straight down from Z=+34)
    for (sy = [-1, 1], mh = [[sw_x_off - 11.10, sw_z_bot + 2.80], [sw_x_off + 11.10, sw_z_bot + 13.10]])
        translate([mh[0] - 2.75, sy * (sw_y - 8.68) - 1.20, mh[1]]) cube([5.50, 2.40, 14.00]);
    // 3. Lever core `+X` drop-in chutes (`5/8"-11` nut @ Z=21.05, `2x` `1/4"-20` spine nylocs, rear collar M3 nut @ Z=75.60)
    translate([0, -11.90, 21.25]) cube([17.00, 23.80, 9.60]);
    for (sy = [-1, 1])
        hull() {
            translate([0, sy * 12.70, 53.60]) cylinder(d=12.83, h=8.00, $fn=6);
            translate([18.0, sy * (12.70 + 1.23), 53.60]) cylinder(d=12.83, h=8.00, $fn=6);
        }
    translate([0, -13.15, 75.60 - 2.75]) cube([14.00, 2.40, 5.50]);
}

sw_tab_z          = [16.48, 22.22];                       // Verified from 7779K62.step: +X end tabs (lower=NO, upper=NC), 0.762 mm thick
sw_com_z          = sw_z_bot - 2.64 + 0.38;               // Bottom bent COM terminal centerline (Z = 9.94 mm)
sw_tab_x0         = sw_x_off + sw_len / 2;                // body end face (X = 8.90)
sw_flag_mouth     = sw_tab_x0 + 2.00;                     // 7820K11 mouth on +X NO tab seats 2.0 mm off body (X = 10.90)
sw_com_flag_mouth = -1.59 + 2.00;                         // 7820K11 mouth on bottom COM tab seats 2.0 mm off down leg (X = 0.41)

module flag_7820K11(sy, x_mouth=sw_flag_mouth) {
    // Genuine `mcmaster_7820K11.step` 90-deg insulated flag quick-disconnect (wire funnel pointing toward -sy * Y)
    translate([x_mouth + 7.62, 0, 0])
        rotate([sy > 0 ? 90 : -90, 0, 0])
        rotate([0, 0, -90])
        vendor_mcmaster_7820K11();
}

module ots_sw_base() {
    // Genuine `mcmaster_7779K62.step` (Omron V-15G5-1C25-K, 11 B-Rep solids) + 2x `7820K11` 90-deg flag boots
    for (sy = [-1, 1]) {
        yc = sy * sw_y;
        color([0.16, 0.16, 0.18])
            translate([sw_x_off, yc, sw_z_bot + sw_h / 2])
            rotate([90, 0, 0])
            vendor_mcmaster_7779K62();
        color([0.86, 0.66, 0.58, 0.9]) {
            translate([0, yc, sw_com_z])    flag_7820K11(sy, sw_com_flag_mouth);  // bottom COM flag
            translate([0, yc, sw_tab_z[0]]) flag_7820K11(sy, sw_flag_mouth);      // lower +X NO flag (upper NC unused)
        }
    }
}

module ots_switches() {
    ots_sw_base();
}

module ots_pico() {
    // Genuine `raspberry_pi_pico_r3.step` ON-EDGE forward-pointing mount (`51.0 x 21.0 x 1.0 mm`, components `+X`, USB facing `+Y`)
    color([0.08, 0.50, 0.24])
    translate([pico_x_mid, pico_y_rear, pico_z_mid + 10.50])
        rotate([90, 0, 0])
        rotate([0, 0, -90])
        vendor_raspberry_pi_pico_r3();
}

