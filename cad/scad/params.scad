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

d_base_shift   = 4.80;          // Outward +4.80 mm spring/stop/switch/electronics shift -> full 100% 94846A213 engagement + optional 2nd jam nut (+1.41 mm spring clearance!)
core_split_y   = 22.60;         // Symmetric 3-piece base_core split seam outside 5537T951 side cheeks (±18.08) & detent_insert (±20.40) -> 2.02 mm solid wall!
spr_y          = 29.00 + d_base_shift; // 33.80 mm -> clears lower 94846A213 jam nut by +1.41 mm at any wrench angle!
pin_z_bot      = 9.05;          // 91259A617 (3/8" x 3/8" shoulder screw) head bottom on solid 9.05 mm CF-PLA foundation!
spr_seat_z     = 15.40;         // Flush top of 91259A617's Ø14.29 x 6.35 mm hardened alloy-steel head!
spr_top0_z     = 48.40;

stop_x         = -4.10;         // Offset -4.10 mm under 22.225 mm 47065T259 spine (preserves >=2.1 mm wall to +6.10 mm switch M3 nut pocket!)
stop_y         = 46.12 + d_base_shift; // 50.92 mm -> dead-centered under Y_world=52.11 mm end of 47065T259 steel bar at ±13.40°!
stop_head_z    = 36.95;         // Exact Z where tilted `47065T259` bottom face lands on the `Ø10.5` rim at `±13.40°`

det_bolt_x     = 10.20;         // Diagonal M3x8 detent_insert bolt X (gives >=2.35 mm wall around bottom M3 hex nuts)
det_bolt_y     = 16.80;         // Diagonal M3x8 detent_insert bolt Y
rear_bolt_y    = -81.50 - d_base_shift; // -86.30 mm rear M8 top-slot rig mounting bolt
front_bolt_y   =  74.50 + d_base_shift; // +79.30 mm front M8x16 top-slot rig bolt

sw_y           = 58.60 + d_base_shift;  // ±63.40 mm -> existing printed switch_cartridge_front/rear drop right in!
sw_z_bot       = 12.20;         // Roller top free = 37.17 mm, OP = 35.57 mm, full-throw pad = 35.17 mm (2.00 mm vertical depression!)
sw_x_off       = -5.00;
sw_len         = 27.8;
sw_h           = 15.9;
sw_w           = 10.3;

pico_x_mid     = -20.00;        // On-edge forward-pointing Pi Pico PCB midplane (`X = -20.50..-19.50`, components `+X`, Pins 1-20 on top!)
pico_y_rear    = 80.65 + d_base_shift;  // +85.45 mm (rigid +4.80 mm translation along 40x80 T-slot -> 0 reprint of printed base_electronics!)
pico_z_mid     = 21.00;         // Pico PCB `Z = 10.50..31.50 mm` (`Pins 3..8` accessible along top edge @ `Z = 29.89 mm`)
tb_xc          = 11.50;         // Bolt-down `McMaster 7618K614` 6-circuit Touch-Safe Euro Terminal Strip center X (`X = -11.23..+34.23 mm`)
tb_yc          = 96.65 + d_base_shift;  // +101.45 mm transverse Euro strip center Y
tb_z0          = 11.85;         // Seats flat on `Z = 11.80 mm` coplanar front deck (`Z = 11.85..30.90 mm`, wire bores @ `Z = 20.57 mm`)
gate_z0        = 85.00;         // Underside of passive `case_sleeve` roof (`8.50 mm` solid top gate deck)
gate_h         = 8.50;          // Top deck at Z = 93.50 mm
case_wall      = 3.20;          // 3.20 mm solid perimeter shell
case_x_extra_neg = 3.50;        // Driver (-X) flush over -26.00 mm cheek (`-29.50 mm` outer / `-26.30 mm` inner, +10.0 mm narrower on driver side!)
case_x_extra   = 13.50;         // Far (+X) electronics/flag bay (`+39.50 mm` outer / `+36.30 mm` inner -> 69.0 mm body, centerline shifted +5.0 mm right!)
case_x_neg     = outer_w + case_x_extra_neg; // 29.50 mm driver-side magnitude (-29.50 mm)
case_x_pos     = outer_w + case_x_extra;     // 39.50 mm far-side (+39.50 mm)
case_y_front   = 137.75 + d_base_shift; // +142.55 mm compact front USB face
case_y_rear    = -73.20 - d_base_shift; // -78.00 mm compact rear wall

// 2-Piece Hinged Fore/Aft Clamshell Parameters (`Y = 0` magnetic split, 0-support upside-down print, 45° fastback!)
clamshell_wall     = 2.40;      // Slim passive cover walls (`2.40 mm` = 5-6 lines, 0.4 mm nozzle)
clamshell_roof     = 4.00;      // Slim passive top deck (`Z = 85.00..89.00 mm`, saves ~55 g vs 8.5 mm!)
clamshell_z_top    = gate_z0 + clamshell_roof; // 89.00 mm
clamshell_fastback_y0 = 88.00 + d_base_shift; // +92.80 mm 45° fastback start
hinge_rear_y       = -72.00 - d_base_shift;   // -76.80 mm rear M3 hinge pin axis on `base_core_rear`
hinge_rear_z       = 6.00;
hinge_front_y      = 135.50 + d_base_shift;   // +140.30 mm front M3 hinge pin axis on `base_electronics`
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


// Self-supporting +X-peaked (45 deg when printed -X down!) 3D polyline conduit sweep — ZERO round ceiling overhangs!
module teardrop_x_conduit(pts, d=6.20) {
    r = d / 2;
    for (i = [0 : len(pts) - 2]) {
        if (norm(pts[i+1] - pts[i]) > 0.001)
            hull() {
                for (p = [pts[i], pts[i+1]])
                    translate(p)
                    hull() {
                        sphere(d=d, $fn=20);
                        translate([r * 1.38, 0, 0]) sphere(d=0.90, $fn=12);
                    }
            }
    }
}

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

