// ============================================================================
// DIY Sequential Sim Shifter — Oil-Embedded Bronze Bushing Pivot, Fixed Top-Drop
// Detent Insert, Slotted Hex Pinch Collar & All-Metal Adjustable Hard Stops
// ============================================================================
// Mechanical Highlights:
//   1. Precision Flanged Bronze Bushing Pivot (`91259A591` + `2x 6338K453`):
//      - `5/16"` (`7.94 mm`) ground alloy-steel shoulder screw (`2"` / `50.80 mm` shoulder) rides in
//        `2x` SAE 841 oil-embedded sintered bronze flanged bushings (`5/16"` ID x `7/16"` OD x `3/8"` L,
//        `9/16"` flange OD x `1/16"` thick) — light bolt-drawn fit (zero mechanical press required).
//   2. Flat-Bed Base Tray + Top-Drop Bolt-In Detent Insert (`detent_insert.stl`):
//      - Eliminates the horizontal slide-out tunnel so `base_tray` prints flat on `Z = 0` with solid
//        compression pads under both `Y = ±29.0 mm` die springs.
//      - Swappable curved `R = 56 mm` 3-washer detent puck bolts straight down with `2x` flush M3 SHCS
//        into captive M3 hex nuts and includes bottom CA-glue relief grooves in each washer seat.
//   3. Press-Free Slotted M3 SHCS Brass-Hex Pinch Collar (`lever_core.stl`):
//      - Accommodates any `5/8"` (`15.88 mm`) to `16.51 mm` AF brass coupling lot by hand and locks solid
//        with `1x` M3 SHCS + captive M3 hex nut.
//   4. 100% Captive M3 Hex Nut Fastening (`12x` M3 SHCS + `12x` M3 Hex Nuts) & Bench-Measured `7.0 mm` NPT Taper Make-Up.
// ============================================================================

/* [Assembly Selection] */
part_select = "all"; // [all: Full Enclosed Assembly, open_skeleton: Unsleeved Internal Skeleton View, exploded: Exploded View, xray_wires: Translucent Case + Wire Cutaway, base_tray: Unified Base Tray + Integrated Pico Cradle, detent_insert: Top-Drop Bolt-In Curved 3-Washer Detent Insert, lever_core: Moving Rocker w/ Bronze Bushings & Hex Pinch Collar, case_sleeve: 1-Piece Motorsport Protective Case & Gate Shroud, knob: Clean Motorsport Barrel Knob w/ Pipe Funnel, hardware: Reference OTS Hardware]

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

/* [Master STEP-Verified Coordinates & Dimensions] */
rail_half_x    = 20.0;
pillar_t       = 6.0;
outer_w        = rail_half_x + pillar_t; // 26.00 mm -> 52.00 mm flush width matching 5537T951 outer faces!
pillar_w       = 36.0;
pillar_h       = 156.0;
pillar_hole_d  = 9.00;          // Verified from 5537T951.step (Ø9.000 mm)
pillar_tab_d   = 2.10;          // Verified from 5537T951.step (7.8 x 5.0 x 2.10 mm backside Slot-8 boss)

pivot_z        = 60.0;          // Main Pivot @ top hole of 5537T951 (Y = 0.0, Z = +60.0 mm)
pivot_sh_d     = 7.9375;        // 91259A591 ground 5/16" shoulder diameter
pivot_sh_l     = 50.80;         // 91259A591 2.000" shoulder length (stops 1.20 mm inside 52.00 mm plate span)
bushing_id     = 7.976;         // Verified from 6338K453.step: 0.314" (7.976 mm) ID (+0.038 mm running clearance on 5/16" shoulder)
bushing_od     = 11.176;        // Verified from 6338K453.step: 0.440" (11.176 mm) press OD (lever_core bore = Ø11.35 mm bolt-drawn fit!)
bushing_l      = 9.525;         // Verified from 6338K453.step: 0.375" (9.525 mm) overall length (barrel = 7.938 + flange = 1.588)
bushing_flg_d  = 14.300;        // Verified from 6338K453.step: 0.563" (14.300 mm) flange OD
bushing_flg_t  = 1.5875;        // Verified from 6338K453.step: 0.0625" (1.5875 mm) flange thickness
lever_cheek_x  = 16.15;         // Outer cheek of lever_core (+1.5875 mm bronze flange = ±17.74 mm, +0.16 mm clear of ±17.90 mm bosses!)
spine_w        = 22.225;        // Verified from 47065T259.step: 7/8" (22.225 mm) x 4.00" (101.6 mm) x 3/16" (4.775 mm)
spine_l        = 101.60;
spine_t        = 4.775;

washer_top_z   = 4.00;
r_det          = pivot_z - washer_top_z; // 56.00 mm pivot-concentric curved detent radius (at 0.065" max washer thickness)
washer_id      = 5.588;         // Verified from 98023A114.step & McMaster spec: #10 SAE Grade-8 Washer ID (0.220" = 5.588 mm)
washer_od      = 12.70;         // Verified from 98023A114.step & McMaster spec: #10 SAE Grade-8 Washer OD (0.500" = 12.700 mm)
washer_t       = 1.651;         // McMaster spec 0.036"-0.065" (0.914 mm STEP min .. 1.651 mm max): 1.651 mm seat prevents chord clash on thick lots while Ø12.94 bores merge to r=57.06 mm so 0.914 mm thin lots stay +0.32 mm proud of plastic!
pocket_deg     = 2 * atan((washer_od / 2) / r_det); // Exact 12.9385° tangent spacing
max_throw_deg  = 13.40;         // Positive all-metal stop (`47065T259` spine -> `1/4"-20` steel stop bolts!)
gate_slot_deg  = 14.15;         // +0.75° non-impact clearance slot in `case_sleeve` roof

ball_d         = 9.525;         // Verified from 3408A87.step: Ø3/8" 440C ball on 5/8"-11 7-50 lb steel plunger
ball_r         = ball_d / 2;

shaft_od       = 13.72;         // Verified from 4830K138.step: 1/4" NPT x 6.00" Seamless 304SS Pipe OD (0.540")
shaft_id       = 9.25;          // Smooth internal wire conduit bore (0.364" Sched 40)
shaft_len      = 152.40;
cpl_af         = 16.51;         // Verified from 50785K92.step: 0.6500" (16.51 mm) across flats -> 19.064 mm corners!
cpl_hex_d      = cpl_af / cos(30);
cpl_len        = 22.35;         // Verified from 50785K92.step: 0.880" (22.35 mm) machined brass hex coupling length
cpl_bore       = 13.02;         // Verified from 50785K92.step: Ø13.02 mm internal smooth clearance bore
cpl_bot_z0     = 69.50;         // Lower 50785K92 spans Z = 69.50 .. 91.85 mm (clamped in slotted M3 pinch collar)
shaft_z0       = 84.85;         // Bench-measured 7.00 mm tapered 1/4" NPT engagement -> pipe top @ Z = 237.25 mm
cpl_top_z0     = 230.25;        // Bench-measured 7.00 mm tapered 1/4" NPT engagement -> upper coupling spans Z = 230.25 .. 252.60 mm!

spr_y          = 29.00;         // Solid compression pads over extrusion; opens steel-stop pedestals @ `Y = ±46.20 mm`!
pin_z_bot      = 9.05;          // 91259A617 (3/8" x 3/8" shoulder screw) head bottom on solid 9.05 mm CF-PLA foundation!
spr_seat_z     = 15.40;         // Flush top of 91259A617's Ø14.29 x 6.35 mm hardened alloy-steel head!
spr_top0_z     = 48.40;

stop_x         = -4.10;         // Offset -4.10 mm under 22.225 mm 47065T259 spine (preserves >=2.5 mm wall to +6.10 mm switch M3 nut pocket @ Y=±48.6 mm!)
stop_y         = 46.12;         // Adjustable `1/4"-20` Steel Hard-Stop Bolts directly under `47065T259` (`±50.8 mm`)!
stop_head_z    = 36.88;         // Exact Z where tilted `47065T259` bottom face lands on the `Ø10.5` rim at `±13.40°`

det_bolt_x     = 10.20;         // Diagonal M3x8 detent_insert bolt X (gives >=2.35 mm wall around bottom M3 hex nuts)
det_bolt_y     = 16.80;         // Diagonal M3x8 detent_insert bolt Y
rear_bolt_y    = -81.50;        // Rear M8 top-slot rig mounting bolt on solid base_tray ear (+0.9 mm clear of rear case wall!)
front_bolt_y   = 74.50;         // Front M8x16 top-slot rig bolt inside front Pico bay (`2.60 mm` solid wall to front switch pocket!)

sw_y           = 58.60;         // Outward of steel stop pedestals; actuated by flat horizontal striker pads on `lever_core`!
sw_z_bot       = 12.20;         // Roller top free = 37.17 mm, OP = 35.57 mm, full-throw pad = 35.17 mm (2.00 mm vertical depression!)
sw_x_off       = -5.00;
sw_len         = 27.8;
sw_h           = 15.9;
sw_w           = 10.3;

pico_x_mid     = -20.00;        // On-edge forward-pointing Pi Pico PCB midplane (`X = -20.50..-19.50`, components `+X`, Pins 1-20 on top!)
pico_y_rear    = 82.00;         // Pico PCB `Y = +82.00..+133.00 mm` (`2.80 mm` shorter chassis than flat-Pico layout!)
pico_z_mid     = 21.00;         // Pico PCB `Z = 10.50..31.50 mm` (`Pins 3..8` accessible along top edge @ `Z = 29.89 mm`)
tb_xc          = 11.50;         // Bolt-down `McMaster 7618K614` 6-circuit Touch-Safe Euro Terminal Strip center X (`X = -11.23..+34.23 mm`)
tb_yc          = 96.65;         // Transverse Euro strip center Y (`Y = +87.50..+105.80 mm`, +5.0 mm clear ahead of `(0, +74.5)` M8 rig bolt!)
tb_z0          = 11.85;         // Seats flat on `Z = 11.80 mm` coplanar front deck (`Z = 11.85..30.90 mm`, wire bores @ `Z = 20.57 mm`)
gate_z0        = 85.00;         // Underside of passive `case_sleeve` roof (`8.50 mm` solid top gate deck)
gate_h         = 8.50;          // Top deck at Z = 93.50 mm
case_wall      = 3.20;          // 3.20 mm solid perimeter shell
case_x_extra_neg = 3.50;        // Driver (-X) flush over -26.00 mm cheek (`-29.50 mm` outer / `-26.30 mm` inner, +10.0 mm narrower on driver side!)
case_x_extra   = 13.50;         // Far (+X) electronics/flag bay (`+39.50 mm` outer / `+36.30 mm` inner -> 69.0 mm body, centerline shifted +5.0 mm right!)
case_x_neg     = outer_w + case_x_extra_neg; // 29.50 mm driver-side magnitude (-29.50 mm)
case_x_pos     = outer_w + case_x_extra;     // 39.50 mm far-side (+39.50 mm)
case_y_front   = 137.75;        // Compact front USB face (on-edge Pico + transverse `7618K614` Euro strip live 100% on `base_tray`!)
case_y_rear    = -73.20;        // Compact driver-side rear wall (`-69.80 mm` inner, +3.40 mm clearance for rear M3 switch heads!)

// 2-Piece Hinged Fore/Aft Clamshell Parameters (`Y = 0` magnetic split, 0-support upside-down print, 45° fastback!)
clamshell_wall     = 2.40;      // Slim passive cover walls (`2.40 mm` = 5-6 lines, 0.4 mm nozzle)
clamshell_roof     = 4.00;      // Slim passive top deck (`Z = 85.00..89.00 mm`, saves ~55 g vs 8.5 mm!)
clamshell_z_top    = gate_z0 + clamshell_roof; // 89.00 mm
clamshell_fastback_y0 = 88.00;  // 45° fastback drops from `(Y=88, Z=89)` to `(Y=137.75, Z=39.25)` — 0 supports upside-down!
hinge_rear_y       = -72.00;    // Rear M3 hinge pin axis on `base_core` (straddles rear M8 ear & >=2.1 mm behind rear switch!)
hinge_rear_z       = 6.00;
hinge_front_y      = 135.50;    // Front M3 hinge pin axis on `base_electronics` (below Z=10.5 USB port!)
hinge_front_z      = 5.50;
case_mag_d         = 6.20;      // Ø6 x 3 mm neodymium magnet press-fit pocket (+0.20 mm clearance)
case_mag_h         = 3.20;

knob_z0        = 177.00;        // Zero-wire-twist axial hex socket slides over upper 50785K92 (`Z = 230.25..252.60 mm`)
knob_h         = 107.00;        // Top deck at Z = 284.00 mm (clears 21 mm button barrel above 45° hourglass stop-cone!)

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

use <vendor/mcmaster_7618K614_mesh.scad>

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

module teardrop_x(d, h, center=true, up=1) {
    // rotate([0, 90, 0]) maps (x, y, z) -> (z, y, -x), so x = -up*r*1.35 puts the 45° peak at Z = +up*r*1.35!
    r = d / 2;
    rotate([0, 90, 0])
    linear_extrude(height=h, center=center)
    hull() {
        circle(r=r);
        polygon([[0, 0], [-up * r * 0.707, -r * 0.707], [-up * r * 1.35, 0], [-up * r * 0.707, r * 0.707]]);
    }
}

module teardrop_y(d, h, center=true, up=1) {
    // rotate([90, 0, 0]) maps (x, y, z) -> (x, -z, +y), so y = +up*r*1.35 puts the 45° peak at Z = +up*r*1.35!
    r = d / 2;
    rotate([90, 0, 0])
    linear_extrude(height=h, center=center)
    hull() {
        circle(r=r);
        polygon([[0, 0], [-r * 0.707, up * r * 0.707], [0, up * r * 1.35], [r * 0.707, up * r * 0.707]]);
    }
}

module metric_thread_bore(d_major=19.25, pitch=1.0, length=7.3) {
    r_mid = (d_major - 0.55) / 2;
    linear_extrude(height=length, twist=-360 * (length / pitch), slices=round(length / pitch * 32), convexity=6)
        translate([0.275, 0, 0])
        circle(r=r_mid, $fn=48);
}

module dovetail_prism(w_neck, depth, h, ang=60, clr=0.0) {
    // Flat-bed 60-deg sliding/drop-in dovetail along +Y (0 supports!); clr > 0 offsets female socket uniformly.
    flare = depth / tan(ang);
    linear_extrude(height=h)
        offset(delta=clr)
            polygon([
                [-w_neck / 2, -0.05],
                [ w_neck / 2, -0.05],
                [ w_neck / 2 + flare, depth],
                [-w_neck / 2 - flare, depth]
            ]);
}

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
    y_rear = -66.8;
    y_front = 84.2;

    difference() {
        union() {
            // 1. Continuous flat-bed base floor plate
            translate([-tray_x, y_rear, 0.00])
                rbox([tray_x * 2, y_front - y_rear, 11.80], r=1.8);

            // 1b. Solid Rear M8 Top-Slot Rig Mounting Ear (`Y = -86.5..-64.8 mm, Z = 0..6.0 mm`, hole @ `Y = -81.5 mm`)
            translate([-13.00, y_rear - 19.70, 0.00])
                rbox([26.00, 21.70, 6.00], r=2.0);

            // 2. Front & Rear Spring Cups (`Y = ±29.0 mm`) + Steel-Stop Pedestals (`Y = ±46.12 mm`) + Switch Blocks (`Y = ±58.6 mm`)
            for (sy = [-1, 1]) {
                yb = sy > 0 ? 18.4 : -66.8;
                translate([-tray_x, yb, 11.60])
                    rbox([tray_x * 2, 48.4, 20.20], r=1.8);

                // Reinforced `-X` outer switch-pocket flank (`X = -22.25..-18.0, Y = ±43.5..±66.8`, +0.55 mm inside ±22.80 case!)
                ysw_flank = sy > 0 ? 43.5 : -66.8;
                translate([-22.25, ysw_flank, 0.00])
                    rbox([6.50, 23.30, 31.80], r=1.4);

                // Asymmetric side locator & captive M3 case-lock blocks at `Y = ±29.0 mm` (`-24.40` driver & `+34.40` far outer faces!)
                yl = sy > 0 ? 22.0 : -36.0;
                translate([-(tray_x + case_x_extra_neg), yl, 0.00])
                    rbox([(tray_x + case_x_extra_neg) + (tray_x + case_x_extra), 14.0, 31.8], r=1.4);
            }

            // 3. Flat-Bed `+X` Low-Profile Switch-Wire Raceway (`X = 20.1..34.4` -> zero thin inner lip beside `X = 19.95..26.2` pillar pocket!)
            translate([20.10, -40.50, 0.00])
                rbox([14.30, 81.00, 15.60], r=1.4);
            translate([18.50, -47.00, 0.00])
                rbox([15.90, 134.00, 6.00], r=1.4);

            // 4. Flat-Bed Front Electronics Deck (`Z = 0..11.80 mm`), Bolt-Down `7618K614` Euro Terminal Pad, & On-Edge `-X` Pi Pico Cradle (`0` supports!)
            translate([-24.40, 80.00, 0.00])
                rbox([58.80, 53.50, 11.80], r=1.8);
            translate([-24.40, 66.80, 0.00])
                rbox([14.00, 17.20, 11.80], r=1.6);
            // Molded `-X` alignment stop ear for transverse `McMaster 7618K614` (`45.46 x 18.29 mm`, `X = -11.23..+34.23, Y = 87.50..105.80`)
            translate([-13.65, 89.40, 0.00])
                rbox([2.30, 14.50, 14.40], r=0.8);

            // On-Edge Forward-Pointing Pi Pico Vertical Card-Slot Cradle (`PCB X = -20.50..-19.50, Y = 82.00..133.00, Z = 10.50..31.50`)
            //   - `4.65 mm` thick `-X` backing wall (`X = -25.40..-20.75`) w/ dual `2.50 mm` solder-peak relief channels behind both header rows!
            //   - `1.45 mm` easy-drop slot width (`-20.75..-19.30`) + `2.60 mm` rear stop + `+X` lower guide rail + `2x` top `45°` snap-hooks (0 M2 screws!)
            translate([-25.40, 79.30, 0.00])
                rbox([4.65, 54.40, 31.50], r=1.0);
            translate([-25.40, 79.30, 0.00])
                rbox([8.40, 2.30, 31.50], r=0.9);
            translate([-19.30, 79.30, 10.00])
                rbox([2.45, 47.70, 3.40], r=0.8);
            for (yc = [89.00, 102.00]) {
                translate([0, yc, 0])
                    rotate([90, 0, 0])
                        linear_extrude(height=7.00, center=true)
                            polygon([
                                [-25.40, 30.00],
                                [-23.25, 30.00],
                                [-23.25, 31.55],
                                [-19.85, 33.40],
                                [-19.85, 33.85],
                                [-20.65, 34.65],
                                [-25.40, 34.65]
                            ]);
            }
            // Front `-X` Solid Micro-USB Cradle Shelf & Lower Zip-Tie Strain-Relief Block (`X = -25.80..-10.70, Y = 131.00..137.75, Z = 0..14.95`, ZERO flimsy towers!)
            translate([-25.80, 131.00, 0.00])
                rbox([15.10, 6.75, 10.40], r=1.1);
            translate([-25.80, 133.15, 0.00])
                rbox([15.10, 4.60, 14.95], r=1.1);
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
        // Lower jam-nut swing trough (`Z = 8.40..16.00, X = ±14.60, Y = ±23.20` clears STEP-verified 9.83 mm tall `94846A213.step` @ ±13.40°!)
        translate([-14.60, -23.20, 8.40])
            cube([29.20, 46.40, 7.60]);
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

        // D. Ø20.10 mm Annular Spring Cups (`+0.95 mm` over 3/4" springs) @ `Y = ±29.0 mm` + Offset `1/4"-20` Stop Pedestals!
        //    Merged center swing bay (`X = ±16.5` for `|Y| <= 18.0`, `X = ±10.05` into spring cups -> zero knife-edge cusps!)
        // D. Ø19.80 mm Annular Spring Cups (`+1.0 mm` over 18.77 mm `9573K32.step` OD) + Offset `1/4"-20` Stop Pedestals!
        //    Full ±13.40° swing bay (`X = ±16.50, Y = ±24.00, Z = 15.65..34.0` clears `lever_core` + jam nut & leaves 2.08 mm to case nuts!)
        translate([-16.50, -24.00, 15.65])
            cube([33.00, 48.00, 19.00]);
        translate([-9.90, -29.00, 15.40])
            cube([19.80, 58.00, 19.50]);
        translate([-5.50, -26.00, pin_z_bot])
            cube([11.00, 52.00, spr_seat_z - pin_z_bot + 0.20]);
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

        // H. 4x Side M3 Case-Sleeve Retaining Screw Bores & Top-Drop Captive M3 Hex Nut Slots @ `Y = ±29.0 mm`
        //    Driver `-X` nut @ `-21.75..-19.05`, Far `+X` nut @ `+29.05..+31.75` (`2.65 mm` solid outer wall on both sides!)
        for (sx = [-1, 1], yc = [-29.0, 29.0]) {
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
        for (yr = [[-42.0, 6.2], [-22.2, 44.4], [35.8, 6.2]]) {
            translate([28.15, yr[0], 6.00])
                cube([4.20, yr[1], 10.20]);
        }
        hull() {
            translate([28.15, -42.00, 6.00]) cube([4.20, 84.00, 7.80]);
            translate([30.05, -42.00, 6.00]) cube([0.40, 84.00, 9.75]);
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

        // K. On-Edge Pi Pico `1.45 mm` Easy-Drop Card Slot, Dual `2.50 mm` Underside Solder-Peak Relief Channels & Zip-Tie Bridge (0 M2 holes!)
        translate([-20.75, pico_y_rear - 0.40, 10.35])
            cube([1.45, 51.80, 1.80]);
        // Dual `2.50 mm` deep solder-peak relief channels behind both Pico header pin rows (`-X` underside, `2.15 mm` solid outer wall, 0 supports!)
        // Bottom row (`Z = 10.35..14.50` w/ 45° self-supporting top bevel)
        hull() {
            translate([-23.25, pico_y_rear + 0.40, 10.35]) cube([2.60, 50.80, 4.15]);
            translate([-20.85, pico_y_rear + 0.40, 10.35]) cube([0.20, 50.80, 6.55]);
        }
        // Top row (`Z = 27.00..31.55`, open at top behind PCB pins, cleanly below Z=31.55..34.65 snap-hooks!)
        translate([-23.25, pico_y_rear + 0.40, 27.00]) cube([2.60, 50.80, 4.55]);
        // Lower 45°-gabled zip-tie strain-relief cross-tunnel (`Z = 3.80..8.15`, `2.10 mm` front bridge bar, wraps outside 7.0 mm USB plug!)
        hull() {
            translate([-23.60, 133.85, 3.80]) cube([10.70, 1.80, 3.20]);
            translate([-23.60, 134.55, 3.80]) cube([10.70, 0.40, 4.10]);
        }
        for (x0 = [-23.60, -15.50]) {
            hull() {
                translate([x0, 133.85, 3.80]) cube([2.60, 4.40, 3.00]);
                translate([x0 + 1.10, 133.85, 3.80]) cube([0.40, 4.40, 4.30]);
            }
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
mod_elec_y   = 84.20;   // Main deck split seam ahead of front M8 well (`Y = 82.50`) & behind 7618K614 (`Y = 87.50`)
mod_pico_y   = 78.80;   // Stepped `-X` seam behind Pico rear stop (`Y = 79.30`)
mod_sw_y0    = 53.38;   // Exact inner face of `7779K62` switch pocket (zero thin back wall on cartridge & full 1.66+ mm stop wall on core!)
mod_sw_y1    = 66.80;   // Outer switch block face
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

module _base_hinge_lug(x0, x1, y_pin, z_pin, y_root, z_top=11.0, nut_x_off=3.5) {
    // Integral flat-bed non-binding M3 hinge lug (prints flat on Z=0, 0 supports):
    // Solid 7.5 mm block with clean Ø3.30 mm through-bore for M3x16 SHCS + inner M3 nyloc locknut (zero clamping bind!).
    w = x1 - x0;
    xc = 0.5 * (x0 + x1);
    y_lo = min(y_pin - 4.8, y_root);
    y_hi = max(y_pin + 4.8, y_root);
    difference() {
        union() {
            translate([x0, y_lo, 0.00])
                rbox([w, y_hi - y_lo, z_top], r=1.4);
            // Rounded knuckle boss around hinge axis
            translate([x0, y_pin, z_pin])
                rotate([0, 90, 0])
                    cylinder(d=10.4, h=w, $fn=32);
        }
        // Keep bottom strictly flat at Z = 0
        translate([x0 - 1, y_lo - 6, -10]) cube([w + 2, (y_hi - y_lo) + 12, 10]);
        // Fixed-axle M3 self-tapping pilot bore (`Ø2.85 mm` in 7.5 mm CF-PLA lug -> screw stays stationary, no nyloc needed!)
        translate([xc, y_pin, z_pin])
            teardrop_x(d=2.85, h=w + 2.0);
    }
}

module part_base_core() {
    // Structural Mechanical Core (`176.8 x 58.8 x 31.8 mm`, `~105 g`, flat on `Z = 0`, 0 supports):
    // Monolithic `M8` rig bolts, die-spring cups, `1/4"-20` steel hard-stop pedestals, detent pocket, `+X` wire raceway,
    // & 2x integral rear M3 clamshell hinge lugs (`Y = -70.50, Z = 6.00`, straddling rear M8 ear cleanly!).
    difference() {
        union() {
            part_base_tray();
            // Rear `-X` M3 hinge lug (`X = -25.80..-18.30, Y = -76.8..-65.5`, straddles rear M8 ear @ X=-13.0 & clears rear switch!)
            _base_hinge_lug(x0=-25.80, x1=-18.30, y_pin=hinge_rear_y, z_pin=hinge_rear_z, y_root=-65.50, z_top=11.0, nut_x_off=3.75);
            // Rear `+X` bridge deck + M3 hinge lug (`X = +28.30..+35.80, Y = -76.8..-46.0`, anchored to `+X` wire-raceway deck!)
            translate([18.50, -66.80, 0.00]) rbox([17.30, 22.00, 6.00], r=1.4);
            _base_hinge_lug(x0=28.30, x1=35.80, y_pin=hinge_rear_y, z_pin=hinge_rear_z, y_root=-65.50, z_top=11.0, nut_x_off=3.75);
        }
        _mod_elec_partition(clr=mod_dt_clr);
        for (sy = [-1, 1]) _mod_sw_cartridge_vol(sy, clr=0.12);
        // Horizontal `-X` M3x16 side-lock bore + counterbore (`Y = 74.60, Z = 5.90` clamping `base_electronics` Dovetail #0!)
        translate([-22.00, 74.60, 5.90]) teardrop_x(d=3.40, h=8.00);
        translate([-24.45, 74.60, 5.90]) teardrop_x(d=6.20, h=3.40);
        // Horizontal `+X` M3x16 side-lock bore + top-drop captive M3 hex nut inside `base_core`'s Dovetail #2 (`X = +21.50, Y = 87.80, Z = 5.90`)!
        translate([24.50, 87.80, 5.90]) teardrop_x(d=3.40, h=12.00);
        translate([21.50, 87.80, 5.90]) rotate([0, 90, 0]) cylinder(d=6.60, h=2.70, center=true, $fn=6);
        translate([20.15, 87.80 - 2.92, 5.90]) cube([2.70, 5.84, 7.00]);
    }
}

module part_base_electronics() {
    // Front Electronics Tray (`63.9 x 60.2 x 33.5 mm`, `~35 g`, flat on `Z = 0`, 0 supports):
    // On-edge Pi Pico card-slot cradle, front Micro-USB U-nose, zip-tie bridge, bolt-down `7618K614` Euro strip pad,
    // & 2x integral front M3 clamshell hinge lugs (`Y = +135.50, Z = 5.50`, below USB port & straddling front nose!).
    union() {
        difference() {
            intersection() {
                part_base_tray();
                _mod_elec_partition(clr=0.0);
            }
            // Horizontal `+X` M3x16 side-lock bore + flush counterbore (`Y = 87.80, Z = 5.90`, `3.10 mm` deep inside `+34.40` wall!)
            translate([30.50, 87.80, 5.90]) teardrop_x(d=3.40, h=9.00);
            translate([34.45, 87.80, 5.90]) teardrop_x(d=6.20, h=6.20);
            // Horizontal `-X` M3x16 side-lock bore + top-drop captive M3 hex nut inside `base_electronics`'s Dovetail #0 (`X = -16.10, Y = 74.60, Z = 5.90`)!
            translate([-18.80, 74.60, 5.90]) teardrop_x(d=3.40, h=10.00);
            translate([-16.10, 74.60, 5.90]) rotate([0, 90, 0]) cylinder(d=6.60, h=2.70, center=true, $fn=6);
            translate([-17.45, 74.60 - 2.92, 5.90]) cube([2.70, 5.84, 7.00]);
        }
        // Front `-X` M3 hinge lug (`X = -25.80..-18.30, Y = +130.5..+140.3, Z = 0..10.0`, strictly below Z=10.50 USB port!)
        _base_hinge_lug(x0=-25.80, x1=-18.30, y_pin=hinge_front_y, z_pin=hinge_front_z, y_root=130.50, z_top=10.0, nut_x_off=3.75);
        // Front `+X` M3 hinge lug (`X = +28.30..+35.80, Y = +128.0..+140.3, Z = 0..11.0`, anchored into `+34.4` front deck!)
        translate([28.30, 126.00, 0.00]) rbox([7.50, 8.00, 11.00], r=1.4);
        _base_hinge_lug(x0=28.30, x1=35.80, y_pin=hinge_front_y, z_pin=hinge_front_z, y_root=130.50, z_top=11.0, nut_x_off=3.75);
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
    color([0.14, 0.39, 0.92]) part_base_core();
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
    //   - Continuous XY carbon-fiber loops wrap unbroken around the `5/8"-11` jam-nut housing, `47065T259` spine,
    //     pivot bushing bosses, and `50785K92` hex collar (`0` Z-layer tension under plunger or shift-slam loads!).
    //   - All captive nut chutes (`5/8"-11` jam nut, `2x` `1/4"-20` spine nylocs, `M3` collar nut) open toward `+X`
    //     (`+Z` UP on print bed -> zero ceiling overhangs!) with `>= 2.2-3.5 mm` walls everywhere!
    difference() {
        union() {
            // Main longitudinal upper beam (`tapered to Z = 62.4 mm at Y = ±58 mm` for +9.5 mm clearance under `case_sleeve` roof!)
            hull() {
                translate([-8.80, -34.00, 53.20])
                    rbox([17.60, 68.00, 72.70 - 53.20], r=1.5);
                translate([-8.80, -58.00, 53.20])
                    rbox([17.60, 116.00, 62.40 - 53.20], r=1.5);
            }

            // Central hub wrapping solidly from `Z = 46.0..72.8 mm` (`>= 2.26 mm` side cheeks & `>= 3.15 mm` Y-walls!)
            translate([-13.50, -23.20, 46.00])
                rbox([27.00, 46.40, 26.80], r=1.8);

            // Flat Switch Striker Pads: at the +-13.40 deg hard stop each pad bottom is horizontal at Z = roller top - 2.0 mm
            // and spans the full roller (-16.15..-7.00 mm around -13.51 mm roller crown), sitting coplanar with the -16.15 mm bed cheek!
            for (sy = [-1, 1]) {
                hull() {
                    translate([-lever_cheek_x, sy > 0 ? 45.0 : -56.0, 53.20])
                        rbox([9.15, 11.00, 8.30], r=1.0);
                    translate([0, 0, pivot_z]) rotate([sy * max_throw_deg, 0, 0]) translate([0, 0, -pivot_z])
                        sw_striker_pad_world(sy);
                }
            }

            // Flanged Bronze Bushing Boss Cheeks (`6338K453`, outer cheek face `|X| = 16.15 mm`)
            for (sx = [-1, 1]) {
                hull() {
                    translate([sx * (lever_cheek_x - 3.50), 0, pivot_z])
                        rotate([0, 90, 0])
                        cylinder(d=21.0, h=7.00, center=true);
                    translate([sx > 0 ? 10.80 : -16.15, -11.5, 42.50])
                        cube([5.35, 23.0, 11.5]);
                }
            }

            // Reinforced `+X` Protected Front Wire Shoulder (`+Y` side -> smooth R>=5.8mm internal bend to front `base_tray` Wagos!)
            hull() {
                translate([3.5, 3.0, 62.5]) rbox([12.6, 12.5, 10.5], r=1.6);
                translate([9.8, 10.2, 54.0]) rbox([9.0, 12.6, 12.0], r=1.6);
            }

            // Heavy Slotted M3 SHCS Brass-Hex Pinch Collar (`Z = 69.50..82.60 mm`) with axial crush ribs + reinforced rear ears!
            hull() {
                translate([-12.80, -13.80, 68.50])
                    rbox([25.60, 27.60, 10.00], r=2.0);
                translate([-11.20, -11.80, 78.50])
                    rbox([22.40, 23.60, 4.10], r=2.0);
            }
            // Reinforced Rear `-Y` slotted pinch ears (`X = -8.60..+8.60, Y = -20.60..-9.80` -> `2.65 mm` rear nut wall!)
            translate([-8.60, -20.60, 68.50])
                rbox([17.20, 10.80, 11.20], r=1.6);

            // Reinforced Lower `5/8"-11` (`3408A87`) Plunger & `+X` Captive Jam-Nut Housing (`-X` coplanar at -16.15 mm for flat-bed printing!)
            hull() {
                translate([-16.15, -13.0, 42.5])
                    rbox([32.30, 26.0, 5.95], r=1.8);
                translate([-16.15, -14.15, 24.8])
                    rbox([31.95, 28.30, 15.0], r=2.0);
                translate([-12.5, -12.2, 21.4])
                    rbox([25.0, 24.4, 3.6], r=1.8);
            }
            // Extra outboard `+X` jam-nut chute reinforcement (`X = +9.6..+15.8, Y = -14.25..+14.25, Z = 21.4..36.2` -> `2.2-3.0 mm` walls!)
            translate([9.60, -14.25, 21.40])
                rbox([6.20, 28.50, 14.80], r=1.6);

            // 6x Narrow Axial Crush/Grip Ribs inside `50785K92` Hex Bore (`16.58 mm` AF base -> `15.86 mm` AF across ribs for snug 5/8" fit!)
            for (ra = [0 : 60 : 300]) {
                rotate([0, 0, ra + 30])
                    translate([7.93, -0.75, cpl_bot_z0 + 0.60])
                    cube([0.65, 1.50, 11.80]);
            }
        }

        // Precision `22.48 mm` (`7/8"` + `0.25 mm`) x `4.95 mm` Full Slide-Through Slot for `McMaster 47065T259.step`!
        translate([-11.24, -70.0, 48.35])
            cube([22.48, 140.0, 4.95]);

        // Inner `Y = ±12.70 mm` Spine Clamp Bores + Metal-on-Metal `+X` Open-Top `1/4"-20` Nyloc Chutes!
        //   - Nyloc (`95615A120`) seats directly on top of `47065T259` aluminum spine (`Z = 53.25..61.75 mm` -> ZERO fragile plastic web,
        //     100% thread engagement on `1/4"-20 x 1/2"` screw, and opens straight UP toward `+X` when printed `-X` down!)
        for (sy = [-1, 1]) {
            yc = sy * 12.70;
            translate([0, yc, 46.0])
                cylinder(d=6.60, h=17.0);
            // Bottom screw-head & Allen-key access counterbore up to `Z = 48.40 mm`
            //   - Floor at `Z = 32.00 mm` gives `16.40 mm` straight-up clearance for the `15.9 mm` `1/4"-20 x 1/2"` bolt
            //     and `15.8°` ball-end `5/32"` hex access while keeping `±Y` jam-nut walls solid & continuous (`Z = 21.4..32.0`)!
            hull() {
                translate([0, yc, 32.0])
                    cylinder(d=14.40, h=16.42);
                translate([0, yc + sy * 8.0, 32.0])
                    cylinder(d=14.40, h=16.42);
            }
            // `+X` open-top captive `1/4"-20` nyloc chute (`Z = 53.25..62.25 mm`, >=2.87mm wall to bushing & >=3.15mm to hub end!)
            hull() {
                translate([0, yc, 53.25])
                    cylinder(d=13.05, h=9.00, $fn=6);
                translate([22.0, yc + sy * 1.5, 53.25])
                    cylinder(d=13.05, h=9.00, $fn=6);
            }
        }

        // `6338K453.step` Flanged Bronze Bushing Bolt-Drawn Seats (`Ø11.35 mm`, vertical in `-X` down -> dead-round!)
        for (sx = [-1, 1]) {
            translate([sx * 11.35, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=bushing_od + 0.174, h=10.50, center=true);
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

        // Multi-Lot Hex Socket (`16.58 mm` AF base = `d = 19.15 mm, $fn=6` + `+X` 45° self-supporting crown for `-X` down print!)
        difference() {
            union() {
                translate([0, 0, cpl_bot_z0])
                    cylinder(d=19.15, h=15.00, $fn=6);
                translate([0, 0, 81.45])
                    cylinder(d1=19.15, d2=20.20, h=1.30, $fn=6);
                // 45° `+X` gable crown relief so hex bore prints `-X` down with ZERO internal supports!
                hull() {
                    translate([6.80, -3.50, cpl_bot_z0]) cube([1.00, 7.00, 15.00]);
                    translate([10.30, -0.40, cpl_bot_z0]) cube([0.40, 0.80, 15.00]);
                }
            }
            // Preserve the 6 axial crush ribs subtracted-around? Wait: ribs are inside union() above, so carve ribs out of subtraction!
            for (ra = [0 : 60 : 300]) {
                rotate([0, 0, ra + 30])
                    translate([7.93, -0.75, cpl_bot_z0 + 0.60])
                    cube([0.80, 1.50, 11.80]);
            }
        }
        // Deepened Rear `-Y` vertical pinch relief slit (`Z = 67.50..83.50` so M3 bolt closes collar smoothly!)
        translate([-0.90, -21.50, 67.50])
            cube([1.80, 14.50, 16.00]);
        // Horizontal M3x12 SHCS clamp bore (`Y = -15.00, Z = 74.50`), `-X` SHCS counterbore (`X = -3.80`), `+X` captive M3 hex nut (`X = 4.50..7.70`)!
        translate([0, -15.00, 74.50])
            rotate([0, 90, 0])
            cylinder(d=3.40, h=20.00, center=true, $fn=28);
        translate([-5.50, -15.00, 74.50])
            rotate([0, 90, 0])
            cylinder(d=6.20, h=3.40, center=true, $fn=32);
        // `+X` open-top captive M3 hex nut pocket (`5.85 mm` generous flat width + outer chamfer, `100%` M3x12 thread engagement!)
        hull() {
            translate([4.50, -15.00, 74.50])
                rotate([0, 90, 0])
                rotate([0, 0, 30])
                cylinder(d=6.75, h=3.20, $fn=6);
            translate([9.20, -15.00, 74.50])
                rotate([0, 90, 0])
                rotate([0, 0, 30])
                cylinder(d=7.20, h=0.50, $fn=6);
        }

        // Smooth `+X` Internal Front Wire Conduit (`R >= 5.8 mm` coaxial arc around `+12.7` nyloc, `+Y` exit -> front `base_tray` Wagos!)
        translate([0, 0, 68.0])
            cylinder(d1=8.4, d2=11.40, h=1.80);
        wire_polyline(
            fillet_path_3d([
                [0.0,  0.0, 71.0],
                [0.0,  0.0, 67.6],
                [11.6, 12.5, 65.2],
                [13.5, 20.5, 60.0],
                [13.5, 25.0, 60.0]
            ], r=6.0, n_arc=6),
            d=6.6
        );
        // Cleanly merge outboard (`X > 7.8 mm`) conduit underside into open `+X` nyloc chute mouth (eliminates 0.8 mm floating web while keeping nyloc hex flats intact!)
        translate([7.80, 7.20, 61.00])
            cube([6.50, 11.80, 4.50]);

        // `3408A87` (`5/8"-11`, 27.5 mm measured OAL, 22.8 mm thread) Clearance Bore + `+X` Open-Top Captive `94846A213` Jam-Nut Chute (`Z = 23.15..33.25 mm`)!
        translate([0, 0, 20.8])
            cylinder(d=16.35, h=18.0);
        hull() {
            translate([5.50, -3.20, 20.8]) cube([1.00, 6.40, 18.0]);
            translate([9.10, -0.40, 20.8]) cube([0.40, 0.80, 18.0]);
        }
        translate([0, 0, 28.20])
            cylinder(d=27.90, h=10.1, center=true, $fn=6);
        translate([0, -12.08, 23.15])
            cube([18.0, 24.16, 10.1]);
    }
}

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
                _slice(-2.0, 134.5,               34.0,   6.0, 0.0, 6.8); // dY=3.25, dZ=6.0 (28°)
                _slice(-2.0, 127.0,               40.0,  11.0, 0.0, 6.6); // dY=7.5,  dZ=11.0 (34°)
                _slice(-2.0, 116.5,               51.0,  13.0, 0.0, 6.4); // dY=10.5, dZ=13.0 (39°)
                _slice(-2.0, 104.5,               64.0,  15.0, 0.0, 6.2); // dY=12.0, dZ=15.0 (38.7°)
                _slice(-2.0,  93.5,               79.0,   4.0, 0.7, 6.0); // dY=11.0, dZ=11.5 (43.7°, clears Z=78.08 pillars!)
                _slice(-2.0,  89.5,               83.0,   3.0, 2.1, 5.4); // dY=4.0,  dZ=4.0  (45.0°)
                _slice(-2.0,  86.5,               86.0,   3.0, 4.6, 4.4); // dY=3.0,  dZ=3.0  (45.0°)
            }
        }
        // Low-profile 45°-beveled `-X` sealed pivot-head slide cap (`X = -34.00..-28.70, Y = ±11.5, Z = 0.4..72.1`)
        hull() {
            translate([-34.00, -6.80, z_bot]) cube([5.50, 13.60, 67.20]);
            translate([-28.70, -11.50, z_bot]) cube([1.00, 23.00, 71.90]);
        }
        // Outer hinge ears straddling base lugs (`-X`: X=-29.1..-26.1, `+X`: X=+36.1..+39.1)
        hy = is_front ? hinge_front_y : hinge_rear_y;
        hz = is_front ? hinge_front_z : hinge_rear_z;
        for (ex = [-29.10, 36.10]) {
            hull() {
                translate([ex, hy, hz]) rotate([0, 90, 0]) cylinder(d=10.6, h=3.00, $fn=32);
                translate([ex, is_front ? hy - 6.0 : hy + 2.0, hz + 5.0]) cube([3.00, 4.0, 6.0]);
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
            _in_slice(case_y_rear + 2.6, case_y_front - 2.6, -eps, 33.0, 0.0, 4.6);
            _in_slice(case_y_rear + 2.6, 131.0,              33.0,  6.0, 0.0, 4.4);
            _in_slice(case_y_rear + 2.6, 123.5,              39.0, 11.0, 0.0, 4.2);
            _in_slice(case_y_rear + 2.6, 113.0,              50.0, 13.0, 0.0, 4.0);
            _in_slice(case_y_rear + 2.6, 101.0,              63.0, 16.0, 0.0, 3.8);
            _in_slice(case_y_rear + 3.0,  90.0,              79.0,  3.5, 0.5, 3.6);
            _in_slice(case_y_rear + 4.4,  86.0,              82.5,  2.5, 1.8, 3.2);
        }
        // Internal vertical slide track for `-X` Ø11.11 mm pivot shoulder-screw head
        hull() {
            translate([-31.80, -6.00, -eps]) cube([5.80, 12.00, 66.20]);
            translate([-26.30, -6.00, -eps]) cube([0.30, 12.00, 71.90]);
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
            for (lx = [-26.20, 27.90])
                translate([lx, case_y_rear - 6.0, -eps]) cube([8.30, 14.0, 12.20]);
        } else {
            // Neat front Micro-USB port arch (`X = -25.90..-10.35, Z = 0..28.15 mm`, fastback roof stays 100% solid!)
            translate([-25.90, case_y_front - 5.5, -eps]) cube([15.55, 7.0, 28.15]);
            // Trim bottom of front wall cleanly at hinge axis (`Z = 6.0 mm`) so nothing below hinge swings inward into `base_electronics`!
            translate([-26.20, case_y_front - 4.0, -eps]) cube([62.40, 6.0, 6.20]);
            for (lx = [-26.20, 27.90])
                translate([lx, case_y_front - 7.5, -eps]) cube([8.30, 13.5, 15.50]);
        }

        // 5. Outer M3 Fixed-Axle Free-Running Pivot Bores (`Ø3.60 mm` oversized so lid rotates freely on fixed M3 screw!)
        for (ex = [-27.60, 37.60]) {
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

// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE & PROTECTED INTERNAL 20-22 AWG WIRE HARNESSES
// ============================================================================

module wire_polyline(pts, d=2.15) {
    for (i = [0 : len(pts) - 2]) {
        if (norm(pts[i+1] - pts[i]) > 0.001)
            hull() {
                translate(pts[i])   sphere(d=d, $fn=14);
                translate(pts[i+1]) sphere(d=d, $fn=14);
            }
    }
}

function v_unit(v) = v / norm(v);

function bezier_pts(p0, p1, p2, p3, n=16) =
    [for (k = [0 : n]) let(t = k / n, u = 1 - t)
        u*u*u*p0 + 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t*p3];

function bezier5_pts(p0, p1, p2, p3, p4, n=22) =
    [for (k = [0 : n]) let(t = k / n, u = 1 - t)
        u*u*u*u*p0 + 4*u*u*u*t*p1 + 6*u*u*t*t*p2 + 4*u*t*t*t*p3 + t*t*t*t*p4];

function _corner_arc(a, b, c, r, n_arc, frac=0.46) =
    let(v1 = a - b, v2 = c - b,
        l1 = norm(v1), l2 = norm(v2),
        u1 = v1 / l1, u2 = v2 / l2,
        cphi = max(-0.999999, min(0.999999, u1 * u2)),
        phi = acos(cphi))
    phi > 177.5
        ? [b]
        : let(d_eff = min(r / tan(phi / 2), frac * min(l1, l2)),
              r_eff = d_eff * tan(phi / 2),
              t1 = b + d_eff * u1,
              t2 = b + d_eff * u2,
              bis = v_unit(u1 + u2),
              ctr = b + (r_eff / sin(phi / 2)) * bis,
              rv1 = t1 - ctr,
              rv2 = t2 - ctr,
              th = 180 - phi,
              sth = sin(th))
          [for (k = [0 : n_arc]) let(t = k / n_arc)
              ctr + (sin((1 - t) * th) * rv1 + sin(t * th) * rv2) / sth];

function fillet_path_3d(pts, r=5.9, n_arc=8) =
    len(pts) <= 2
        ? pts
        : let(fr = len(pts) == 3 ? 0.92 : 0.46)
          concat(
            [pts[0]],
            [for (i = [1 : len(pts) - 2], p = _corner_arc(pts[i-1], pts[i], pts[i+1], r, n_arc, fr)) p],
            [pts[len(pts) - 1]]
          );

module ots_simlab() {
    color([0.24, 0.27, 0.32])
    difference() {
        translate([-20.0, -88.0, -80.0])
            cube([40.0, 224.2, 80.0]);
        translate([-4.0, -89.0, -4.5])
            cube([8.0, 226.2, 4.6]);
        translate([-8.4, -89.0, -12.0])
            cube([16.8, 226.2, 7.55]);
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            x_th = sx > 0 ? 15.5 : -20.1;
            x_cv = sx > 0 ? 8.0 : -15.55;
            translate([x_th, -89.0, zz - 4.0]) cube([4.6, 226.2, 8.0]);
            translate([x_cv, -89.0, zz - 8.4]) cube([7.55, 226.2, 16.8]);
        }
    }
}

module ots_tnuts() {
    color([0.82, 0.68, 0.28]) {
        for (ym = [rear_bolt_y, front_bolt_y]) {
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
    // STEP-verified `3408A87` (`3408A125.step`: 24.99 mm body + 2.44 mm nose = 27.43 mm OAL) + 2x `94846A213.step` (`27.51 mm` corners x `9.83 mm` H) thin jam nuts!
    zb = ball_local_z(ang);
    color([0.28, 0.30, 0.35])
        difference() {
            translate([0, 0, 6.50])
                cylinder(d=15.875, h=25.00);
            translate([-9.0, -0.80, 29.80])
                cube([18.0, 1.60, 2.00]);
        }
    color([0.85, 0.68, 0.22]) {
        translate([0, 0, 23.28]) cylinder(d=27.51, h=9.83, $fn=6);
        translate([0, 0, 11.60]) cylinder(d=27.51, h=9.83, $fn=6);
    }
    color([0.96, 0.98, 1.00])
        translate([0, 0, zb])
        sphere(d=ball_d);
}

module ots_couplings() {
    // 2x `McMaster 50785K92.step`: Machined Brass 1/4" NPTF Hex Couplings (`16.51 mm` AF / `19.064 mm` corners x `22.35 mm` L, `Ø13.02 mm` bore)
    color([0.85, 0.68, 0.22])
    for (zc = [cpl_bot_z0, cpl_top_z0]) {
        translate([0, 0, zc])
        difference() {
            cylinder(d=cpl_hex_d, h=cpl_len, $fn=6);
            translate([0, 0, -0.2])
                cylinder(d=cpl_bore, h=cpl_len + 0.4);
        }
    }
}

module ots_spring_pins() {
    // 2x `McMaster 91259A617.step`: Black-Oxide Alloy Steel Shoulder Screws (`3/8"` [9.53 mm] Shoulder x `3/8"` [9.53 mm] L, `28.58 mm` OAL)
    color([0.20, 0.22, 0.26])
    for (sy = [-1, 1]) {
        translate([0, sy * spr_y, pin_z_bot]) {
            cylinder(d=14.29, h=6.35);
            translate([0, 0, 6.35])
                cylinder(d=9.53, h=9.525);
            translate([0, 0, 15.875])
                cylinder(d=7.95, h=12.70);
        }
    }
}

module ots_stick() {
    color([0.88, 0.91, 0.95])
    translate([0, 0, shaft_z0])
    difference() {
        cylinder(d=shaft_od, h=shaft_len);
        translate([0, 0, -0.2]) cylinder(d=shaft_id, h=shaft_len + 0.4);
    }
}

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
btn_exit     = [13.5, 27.6, 60.0];                     // lever_core conduit exit, just outside the +Y hub face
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
            [11.6 + o[0], 12.5 + o[1], 65.2 + o[2]],
            [btn_exit[0] + e[0], 20.5, btn_exit[2] + e[1]],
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
                p0 = lever_pt([btn_exit[0] + e[0], 23.5, btn_exit[2] + e[1]], ang),
                p1 = lever_pt([btn_exit[0] + e[0], 40.5, btn_exit[2] + e[1]], ang))
            bezier5_pts(p0, p1, [25.5 + e[0], 64.5, 42.5 + e[1]], [tx - 0.70, 76.0, 21.6 + (e[1] > 0 ? 0.5 : 0.0)], [tx, tb_y_in_neg, tb_wire_z], n=22)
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
            [31.20, -44.00, 12.00],
            [31.20,  62.00, 12.00],
            [tb_pole_x(5), 76.00, tb_wire_z],
            [tb_pole_x(5), tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 1: Rear switch COM -> Pole 4 right (`Switch GND`, `X = +24.40`) via `base_tray` low `+X` raceway (`Z = 9.0 mm`)
        fillet_path_3d([
            [fx_com, -(sw_y - 9.97), sw_com_z],
            [29.25, -45.20,  9.00],
            [29.25,  58.00,  9.00],
            [29.25,  70.00, tb_wire_z],
            [tb_pole_x(4) + 0.90, 79.50, tb_wire_z],
            [tb_pole_x(4) + 0.90, tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 2: Front switch NO -> Pole 3 (`GP3`, `X = +15.50`, passes outboard of `X = 20.90` switch block @ `X = 24.55`)
        fillet_path_3d([
            [fx_no, sw_y - 9.97, sw_tab_z[0]],
            [24.80, 71.50, tb_wire_z],
            [tb_pole_x(3), 78.50, tb_wire_z],
            [tb_pole_x(3), tb_y_in_neg, tb_wire_z]
        ], r=5.9),
        // 3: Front switch COM -> Pole 4 left (`Switch GND`, `X = +22.60`, exits `Y = 41.6..64.4` `+X` channel @ `X = 26.80`)
        fillet_path_3d([
            [fx_com, sw_y - 9.97, sw_com_z],
            [26.80, 54.00, 14.50],
            [26.80, 73.50, tb_wire_z],
            [tb_pole_x(4) - 0.90, 80.50, tb_wire_z],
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
    // 4x optional ISO 1207 M2 x 5 mm cheese-head (`Ø3.2 mm`) horizontal backup screws into `base_tray`'s `-X` Pico wall
    color([0.25, 0.27, 0.30])
    for (yp = [pico_y_rear + 2.00, pico_y_rear + 49.00], zp = [pico_z_mid - 5.70, pico_z_mid + 5.70]) {
        translate([pico_x_mid + 0.55, yp, zp]) rotate([0, 90, 0]) cylinder(d=3.20, h=1.20, $fn=20);
        translate([pico_x_mid - 3.45, yp, zp]) rotate([0, 90, 0]) cylinder(d=1.60, h=4.00, $fn=16);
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
        translate([ux - 3.50, 134.45, uz - 5.25]) cube([7.00, 16.00, 10.50]);
        translate([ux, 150.45, uz]) rotate([-90, 0, 0]) cylinder(d1=6.20, d2=4.20, h=9.00, $fn=24);
        wire_polyline([[ux, 159.0, uz], [ux, 175.0, uz - 4.0], [ux, 195.0, uz - 18.0]], d=3.50);
    }
}

module ots_zip_ties() {
    // Single front USB strain-relief zip-tie on `base_tray` (`7618K614` Euro strip bolts down directly with 2x M3x20 SHCS — 0 zip-ties!)
    color([0.12, 0.12, 0.13]) {
        wire_polyline([
            [-22.30, 134.75, 5.40], [-14.20, 134.75, 5.40], [-14.20, 145.10, 5.40],
            [-22.30, 145.10, 5.40], [-22.30, 134.75, 5.40]
        ], d=1.20);
        translate([-20.25, 145.10, 3.60]) cube([4.00, 2.60, 3.60]);
    }
}

module ots_bearings() {
    // 2x `McMaster 6338K453`: SAE 841 Oil-Embedded Sintered Bronze Flanged Sleeve Bearings
    //   - 5/16" (7.94 mm) ID x 7/16" (11.11 mm) OD x 3/8" (9.53 mm) L, 9/16" (14.29 mm) Flange OD x 1/16" (1.59 mm) thick
    //   - Flange seats flush against `lever_core` cheek (`|X| = 16.15 mm`), outer bronze face @ `|X| = 17.74 mm`!
    color([0.78, 0.56, 0.24])
    for (sx = [-1, 1]) {
        barrel_l = bushing_l - bushing_flg_t;
        difference() {
            union() {
                // Bronze barrel inside lever_core (`|X| = 8.21..16.15 mm`)
                translate([sx * (lever_cheek_x - barrel_l / 2), 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=bushing_od, h=barrel_l, center=true);
                // Bronze thrust flange outside lever_core (`|X| = 16.17..17.76 mm`, +0.02 mm clear of cheek face)
                translate([sx * (lever_cheek_x + 0.02 + bushing_flg_t / 2), 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=bushing_flg_d, h=bushing_flg_t, center=true);
            }
            translate([sx * (lever_cheek_x - barrel_l / 2 + bushing_flg_t / 2), 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=bushing_id, h=bushing_l + 1.0, center=true);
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
    // 1. 2x FREE `1/4"-20 x 1/2"` (12.7 mm) flanged button-head screws + 2x `95615A120` nylocs @ `Y = ±12.70 mm`!
    color([0.22, 0.25, 0.30]) {
        for (yc = [-12.70, 12.70]) {
            translate([0, yc, 48.4]) cylinder(d=6.35, h=12.7);
            translate([0, yc, 45.2]) cylinder(d=13.5, h=3.2);
            translate([0, yc, 54.05]) cylinder(d=12.88, h=7.67, $fn=6);
        }
        // 2. 1x `M3 x 12 mm` SHCS + 1x Captive M3 Hex Nut (`lever_core` slotted brass-hex pinch collar @ `Y = -15.0, Z = 74.5`)
        translate([-3.80, -15.00, 74.50])
            rotate([0, 90, 0]) cylinder(d=3.0, h=12.0);
        translate([-6.80, -15.00, 74.50])
            rotate([0, 90, 0]) cylinder(d=5.5, h=3.0);
        translate([4.60, -15.00, 74.50])
            rotate([0, 90, 0]) rotate([0, 0, 30]) cylinder(d=6.35, h=2.40, $fn=6);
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
            translate([stop_x, sy * stop_y, 23.85])
            cylinder(d=12.88, h=7.67, $fn=6);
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
        // Precision Ground Alloy-Steel Socket Head Shoulder Screw (`McMaster 91259A591`, 5/16" x 2" shoulder, 1/4"-20 thread)
        //   - Head (`Ø11.11 x 5.56 mm`) flush against left plate (`X = -26.00 mm`);
        //   - Ground 5/16" (`7.94 mm`) shoulder spans `X = -26.00 .. +24.80 mm` (stops 1.20 mm inside right plate);
        //   - 1/4"-20 thread + 1/4" flat washer + `95615A120` locknut clamp solidly on right plate (`X = +26.00 mm`)!
        translate([-26.00, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=pivot_sh_d, h=pivot_sh_l);
        translate([-26.00 - 5.56, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=11.11, h=5.56);
        translate([-26.00 + pivot_sh_l, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=6.35, h=11.11);
        translate([26.00, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=15.88, h=1.60);
        translate([27.60, 0, pivot_z])
            rotate([0, 90, 0]) cylinder(d=12.88, h=7.67, $fn=6);

        // 4x Fixed-Axle M3x16 SHCS Clamshell Hinge Bolts (`2x` rear @ Y=-72.0, Z=6.0; `2x` front @ Y=+135.5, Z=5.5)
        //   Heads (`Ø5.5 x 3.0 mm`) sit flush outside lid ears (`-29.1` / `+39.1`), shanks thread into `7.5 mm` base lugs!
        for (hp = [[hinge_rear_y, hinge_rear_z], [hinge_front_y, hinge_front_z]]) {
            // Driver (-X) hinge bolt (shank drawn at M3 minor Ø2.75 mm to clear Ø2.85 mm self-tapping pilot bore in CSG!)
            translate([-29.10, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=2.75, h=11.00, $fn=24);
            translate([-32.25, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.00, $fn=24);
            // Far (+X) hinge bolt
            translate([28.10, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=2.75, h=11.00, $fn=24);
            translate([39.25, hp[0], hp[1]]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.00, $fn=24);
        }
        // 2x Flush M3x16 SHCS + Captive M3 Hex Nuts (Modular Base Dovetail Side-Lock Bolts @ Y=74.60 & Y=87.80, Z=5.90)
        translate([-24.45, 74.60, 5.90]) rotate([0, 90, 0]) cylinder(d=5.5, h=3.0, $fn=24);
        translate([-22.00, 74.60, 5.90]) rotate([0, 90, 0]) cylinder(d=3.0, h=8.0, $fn=24);
        translate([-16.10, 74.60, 5.90]) rotate([0, 90, 0]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
        translate([31.45, 87.80, 5.90])  rotate([0, 90, 0]) cylinder(d=5.5, h=3.0, $fn=24);
        translate([20.00, 87.80, 5.90])  rotate([0, 90, 0]) cylinder(d=3.0, h=12.0, $fn=24);
        translate([21.50, 87.80, 5.90])  rotate([0, 90, 0]) cylinder(d=6.35, h=2.40, center=true, $fn=6);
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

sw_tab_z          = [16.48, 22.22];                       // Verified from 7779K62.step: +X end tabs (lower=NO, upper=NC), 0.762 mm thick
sw_com_z          = sw_z_bot - 2.64 + 0.38;               // Bottom bent COM terminal centerline (Z = 9.94 mm)
sw_tab_x0         = sw_x_off + sw_len / 2;                // body end face (X = 8.90)
sw_flag_mouth     = sw_tab_x0 + 2.00;                     // 7820K11 mouth on +X NO tab seats 2.0 mm off body (X = 10.90)
sw_com_flag_mouth = -1.59 + 2.00;                         // 7820K11 mouth on bottom COM tab seats 2.0 mm off down leg (X = 0.41)

module flag_7820K11(sy, x_mouth=sw_flag_mouth) {
    // STEP-verified 7820K11 envelope: 15.24 mm housing along the tab, 9.8 wide, 3.5 thick; Ø6.0 wire funnel
    // perpendicular to the tab, pointing toward the shifter center (-sy * Y)
    translate([x_mouth, -4.90, -1.75]) cube([15.24, 9.80, 3.50]);
    translate([x_mouth + 7.62 + 5.19, 0, 0]) rotate([sy > 0 ? 90 : -90, 0, 0]) cylinder(d=6.0, h=9.97, $fn=24);
}

module ots_sw_base() {
    // STEP-verified Omron V-15G5-1C25-K (mcmaster_7779K62.step, 10 B-Rep solids):
    //   body 27.80 x 10.30 x 15.90; stamped hinge lever (6.08 wide) hinged at (X = -5.00, Z = 26.20);
    //   roller Ø4.80 x 4.80 at (X = -13.478, Z = 34.90) free; COM/NO .187" tabs (10.0 mm long x 0.76 mm thick, 7.72 mm base shoulder)
    //   at Z = 16.48 / 22.22; bottom bent NC terminal (7779K62_11: X = -2.35..+7.65, width = 7.72/4.75, Z = sw_z_bot - 2.64).
    for (sy = [-1, 1]) {
        yc = sy * sw_y;
        color([0.12, 0.12, 0.14])
            translate([sw_x_off - sw_len/2, yc - sw_w/2, sw_z_bot]) cube([sw_len, sw_w, sw_h]);
        color([0.75, 0.78, 0.82]) {
            hull() {                                           // stamped hinge lever (7779K62_1): hinge X=-5.0 -> roller axle
                translate([sw_x_off - 0.60, yc - 3.04, sw_z_bot + sw_h]) cube([3.40, 6.08, 0.80]);
                translate([sw_roller_x - 0.60, yc - 3.04, sw_roller_z - 0.40]) cube([1.20, 6.08, 0.80]);
            }
            translate([sw_roller_x, yc, sw_roller_z]) rotate([90, 0, 0]) cylinder(d=sw_roller_d, h=4.80, center=true);
        }
        color([0.85, 0.72, 0.30]) {
            for (tz = sw_tab_z)
                translate([sw_tab_x0, yc - 2.375, tz - 0.38]) cube([10.00, 4.75, 0.76]);
            translate([-2.35, yc - 3.86, sw_z_bot - 2.64]) cube([0.76, 7.72, 2.64]);     // 7779K62_11 NC tab: 7.72 mm wide down leg
            translate([-2.35, yc - 2.375, sw_z_bot - 2.64]) cube([10.00, 4.75, 0.76]);   // 7779K62_11 NC tab: 10.0 mm bent foot (to X=+7.65)
        }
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
    // Official `Pico-R3.step` ON-EDGE forward-pointing mount on `base_tray` (`51.0 x 21.0 x 1.0 mm`, components `+X`, USB facing `+Y`!):
    //   - PCB: `X = -20.50..-19.50 mm`, `Y = +79.50..+130.50 mm`, `Z = 10.50..31.50 mm` (`Pins 1-20` accessible on top @ `Z = 29.89 mm`)
    //   - Micro-USB shell: `X = -19.75..-16.73 mm`, `Y = +126.20..+131.80 mm`, `Z = 16.96..25.04 mm`
    //   - `BOOTSEL` tactile button (`SW1`): `X = -19.50..-17.00 mm`, `Y = +116.40..+120.65 mm`, `Z = 22.90..26.10 mm`
    color([0.08, 0.50, 0.24])
        difference() {
            translate([pico_x_mid - 0.50, pico_y_rear, pico_z_mid - 10.50])
                cube([1.00, 51.00, 21.00]);
            for (yp = [pico_y_rear + 2.00, pico_y_rear + 49.00], zp = [pico_z_mid - 5.70, pico_z_mid + 5.70])
                translate([pico_x_mid, yp, zp]) rotate([0, 90, 0]) cylinder(d=2.10, h=2.00, center=true, $fn=16);
        }
    color([0.78, 0.80, 0.84])
        difference() {
            translate([pico_x_mid + 0.25, pico_y_rear + 46.70, pico_z_mid - 4.04])
                cube([3.02, 5.60, 8.08]);
            translate([pico_x_mid + 0.80, pico_y_rear + 47.45, pico_z_mid - 3.55])
                cube([1.95, 4.40, 7.10]);
        }
    color([0.95, 0.95, 0.95])
        translate([pico_x_mid + 0.50, pico_y_rear + 36.90, pico_z_mid + 1.90])
            cube([2.50, 4.25, 3.20]);
    color([0.14, 0.15, 0.17])
        translate([pico_x_mid + 0.50, pico_y_rear + 22.00, pico_z_mid - 3.50])
            cube([0.90, 7.00, 7.00]);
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
            ots_couplings();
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
    color([0.98, 0.45, 0.09]) part_detent_insert();

    moving_lever_group(ang, btn_mm, show_hardware);

    if (show_hardware) {
        ots_simlab();
        ots_tnuts();
        ots_pillars();
        ots_detent_washers();
        ots_spring_pins();
        ots_return_springs(ang);
        ots_stop_bolts();
        ots_bolts();
        ots_switches();
        ots_sloop_wires(ang);
        ots_base_wires();
        ots_wagos();
        ots_pico_pigtails();
        ots_pico();
        ots_pico_screws();
        ots_usb_cable();
        ots_zip_ties();
    }

    if (inc_case) {
        // Matte Charcoal-Slate Motorsport Protective Case Sleeve framing the silver 5537T951 cheeks!
        color([0.16, 0.20, 0.26]) part_case_sleeve();
    }
}

module xray_wires_assembly(ang=preview_angle) {
    ots_top_button(0);
    ots_spring_pins();
    ots_stop_bolts();
    ots_sw_base();
    ots_pico();
    translate([0, 0, pivot_z]) rotate([-ang, 0, 0]) translate([0, 0, -pivot_z]) {
        ots_couplings();
        ots_wire_harness();
    }
    ots_sloop_wires(ang);
    ots_base_wires();
    ots_wagos();
    ots_pico_pigtails();
    ots_pico_screws();
    ots_usb_cable();
    ots_zip_ties();
    color([0.24, 0.27, 0.32, 0.22]) ots_simlab();
    color([0.82, 0.85, 0.90, 0.28]) ots_pillars();
    color([0.98, 0.45, 0.09, 0.70]) part_detent_insert();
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
    translate([0, 0, 18]) {
        color([0.98, 0.45, 0.09]) part_detent_insert();
        if (show_hardware) translate([0, 0, 10]) ots_detent_washers();
    }
    translate([0, 0, 96]) color([0.16, 0.20, 0.26]) part_case_sleeve();

    translate([0, 0, 32]) {
        color([0.02, 0.71, 0.83]) part_lever_core();
        translate([0, 0, 128]) color([0.90, 0.22, 0.24]) part_knob();
        if (show_hardware) {
            ots_yoke();
            ots_ball_plunger(0);
            translate([0, 0, 12]) ots_couplings();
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
        ots_spring_pins();
        ots_return_springs(0);
        ots_stop_bolts();
        ots_bolts();
        ots_sw_base();
        ots_sloop_wires(0);
        ots_base_wires();
        ots_wagos();
        ots_pico_pigtails();
        ots_pico();
        ots_pico_screws();
        ots_zip_ties();
        translate([0, 18, 0]) ots_usb_cable();
    }
}

// Dispatch based on part_select
if (part_select == "all")                        full_assembly();
else if (part_select == "open_skeleton")         full_assembly(inc_case=false);
else if (part_select == "exploded")              exploded_assembly();
else if (part_select == "xray_wires")            xray_wires_assembly();
else if (part_select == "base_tray")             part_base_tray();
else if (part_select == "base_core")             part_base_core();
else if (part_select == "base_electronics")      part_base_electronics();
else if (part_select == "switch_cartridge_front") part_switch_cartridge(1, for_print=true);
else if (part_select == "switch_cartridge_rear")  part_switch_cartridge(-1, for_print=true);
else if (part_select == "base_modular")          part_base_modular_assembled();
else if (part_select == "detent_insert")         part_detent_insert();
else if (part_select == "lever_core")            part_lever_core();
else if (part_select == "case_sleeve")           part_case_sleeve();
else if (part_select == "case_sleeve_snap")      part_case_sleeve_snap();
else if (part_select == "case_rear")             part_case_rear();
else if (part_select == "case_front")            part_case_front();
else if (part_select == "case_clamshell")        { full_assembly(inc_case=false); part_case_clamshell_assembled(0); }
else if (part_select == "case_clamshell_open")   { full_assembly(inc_case=false); part_case_clamshell_assembled(85); }
else if (part_select == "knob")                  part_knob();
else if (part_select == "knob_24mm_arcade")      part_knob_24mm_arcade();
else if (part_select == "ots_simlab")            ots_simlab();
else if (part_select == "ots_tnuts")             ots_tnuts();
else if (part_select == "ots_pillars")           ots_pillars();
else if (part_select == "ots_detent_washers")    ots_detent_washers();
else if (part_select == "ots_yoke")              ots_yoke();
else if (part_select == "ots_ball_plunger")      ots_ball_plunger(0);
else if (part_select == "ots_couplings")         ots_couplings();
else if (part_select == "ots_spring_pins")       ots_spring_pins();
else if (part_select == "ots_stick")             ots_stick();
else if (part_select == "ots_top_button")        ots_top_button(0);
else if (part_select == "ots_wire_harness")      ots_wire_harness();
else if (part_select == "ots_sloop_wires")       ots_sloop_wires(0);
else if (part_select == "ots_base_wires")        ots_base_wires();
else if (part_select == "ots_bearings")          ots_bearings();
else if (part_select == "ots_return_springs")    ots_return_springs(0);
else if (part_select == "ots_yoke_bolts")        ots_yoke_bolts();
else if (part_select == "ots_stop_bolts")        ots_stop_bolts();
else if (part_select == "ots_bolts")             ots_bolts();
else if (part_select == "ots_switches")          ots_switches();
else if (part_select == "ots_wagos")             ots_wagos();
else if (part_select == "ots_pico_pigtails")     ots_pico_pigtails();
else if (part_select == "ots_pico_screws")       ots_pico_screws();
else if (part_select == "ots_usb_cable")         ots_usb_cable();
else if (part_select == "ots_zip_ties")          ots_zip_ties();
else if (part_select == "ots_pico")              ots_pico();
else if (part_select == "hardware") {
    ots_simlab(); ots_tnuts(); ots_pillars(); ots_detent_washers();
    ots_yoke(); ots_ball_plunger(0); ots_couplings(); ots_spring_pins(); ots_stick(); ots_top_button(0);
    ots_wire_harness(); ots_sloop_wires(0); ots_base_wires(); ots_bearings();
    ots_return_springs(0); ots_yoke_bolts(); ots_stop_bolts(); ots_bolts(); ots_switches(); ots_wagos(); ots_pico();
    ots_pico_pigtails(); ots_pico_screws(); ots_usb_cable(); ots_zip_ties();
}
