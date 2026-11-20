// ============================================================================
// DIY Sequential Sim Shifter v3.1 — Architecture A (SAE 10-Series · Collar Alt-Mode)
// Dual Opposed Roller-Cam Die-Spring Units · Sim-Lab GT1 M8 Drop-In T-Nut Mount
// ============================================================================
// v3.1 Engineering Upgrades (Datasheet-Verified + Flick-Damped + Collar Alt-Mode):
//   1. Collar-Up "Alt Mode" Reverse & Neutral (Symmetric +-10.0 deg Throw):
//      Lifting the non-rotating collar (+9.5..10.5 mm) actuates the stationary 3rd
//      7779K62 (Omron V-156-1C25) roller switch mounted directly on `part_gate`
//      (zero wires on the moving stick!). Pushing +10 deg w/ Collar Up fires USB
//      REVERSE; pulling -10 deg w/ Collar Up fires USB NEUTRAL.
//   2. Datasheet-Calibrated Switch Overtravel (<= 1.27 mm @ +-10 deg vs 1.60 mm max):
//      Centered symmetric Front (`SW_UP`) & Rear (`SW_DOWN`) 7779K62 pockets click at
//      exact +-8.5 deg (OP = 20.7 mm) with +-10.25 deg hard stops in `part_gate`.
//   3. Verified R4-2Z Inner-Race Shims (Ø7.50 mm < 7.62 mm [0.300"] max abutment) so
//      shims never rub the 2Z metal dust shields; Red 9584K32 kept at ~20% optimal defl.
//   4. Integrated Pivot Nyogel 767A Labyrinth Shear-Damping Rings (0.34 mm shear gap
//      against 47065T278 cheeks) to eliminate multi-bounce ringing on open-palm flicks!
// ============================================================================

/* [Assembly Selection] */
part_select = "all"; // [all: Full Assembly, exploded: Exploded View, base_spacer: Base Spacer & Switch Carrier, lever_core: Lever Core & Opposed Cams, cam_cradle: Symmetric Spring Cradle (Print 2x), cam_rocker: 2x R4-2Z Rocker Arm (Print 2x), gate: Top Alt-Switch & Stop Gate, collar: Keyed Alt-Mode Collar, knob: Shift Knob (3/8-16), pico_mount: Rear Pi Pico Pod, bearing_sleeve: 608-to-1/4in Pivot Sleeves (2x), spring_cap: Guided Die-Spring Preload Caps (2x), roller_shim: R4-2Z Ø7.5mm Inner-Race Shims (4x), hardware: Reference OTS Hardware]

/* [Print Tolerances & Quality] */
$fn = 64;
eps = 0.01;
fit_press = 0.12;
fit_slide = 0.25;
fit_loose = 0.40;

/* [Kinematics Preview] */
// Shift lever angle in degrees (-10 = Upshift / Alt-Neutral, 0 = Center, +10 = Downshift / Alt-Reverse)
preview_angle = 0; // [-10:1:10]
// Alt-Mode collar lift in mm (0 = Normal Up/Downshift, 10 = Alt Mode -> Downshift=Reverse, Upshift=Neutral)
preview_collar_lift = 0; // [0:0.5:11]
// Show OTS hardware in assembly views
show_hardware = true;

/* [Primary Grid Dimensions — 1.000" (25.4 mm) 10-Series on 40 mm Metric Spine] */
inch        = 25.4;
bay_w       = 35.0;          // Inner clear bay X = -17.50..+17.50 mm
plate_t     = 4.7625;        // 3/16" (0.1875") 47065T278 plate thickness (total width = 44.525 mm)
spine_w     = 36.0;          // 5537T951 width (X = -18..+18, Z = 0..6)
spine_len   = 156.0;         // 5537T951 centered at Y = -78..+78 (M8 holes @ -60, -20, +20, +60)

tower_z0    = 17.0;          // Bottom edge of 47065T278 (11.0 mm riser above 5537T951 -> top = 93.2 mm)
tie_z       = tower_z0 + 12.7;   // 29.7 mm (bottom 3-hole crossbar @ Y = -25.4, 0, +25.4)
mid_z       = tower_z0 + 38.1;   // 55.1 mm (middle stem hole)
pivot_z     = tower_z0 + 63.5;   // 80.5 mm (Main Pivot @ top hole of upright 47065T278)
tower_top_z = tower_z0 + 76.2;   // 93.2 mm

stick_y     = 12.7;          // 0.500" forward of pivot (centered between (0,80.5) and (+25.4,80.5))
yoke_gap    = 9.60;          // X = -4.80..+4.80 mm (clamps 3/8"-16 = 9.525 mm steel rod directly!)

// Symmetric Opposed Rocker & 3/4" x 1.50" Die-Spring Coordinates (mirrored across Y = 0)
rock_piv_y  = 54.0;          // Rocker pivot Y (+54.0 front, -54.0 rear)
rock_piv_z  = 48.3;          // Rocker pivot Z
rol_y0      = 50.0;          // 2x R4-2Z roller axle Y at Neutral (0 deg)
rol_z0      = 70.3;          // 2x R4-2Z roller axle Z at Neutral (0 deg)
spr_y0      = 59.5;          // Rocker spring spigot base Y at Neutral (0 deg)
spr_z0      = 82.8;          // Die-spring centerline Z
spr_seat_y0 = 93.6;          // Nominal spring preload cap face Y (34.1 mm compressed from 38.1 mm = 4.0 mm preload)
cradle_end_y = 101.5;        // Outer face of Front (+101.5) & Rear (-101.5) spring cradles

gate_z0     = 107.3;         // Bottom of Top Lockout Gate Bridge (clears 3/8"-16 jam nut at -10 deg!)
gate_h      = 8.0;           // Gate thickness (Z = 107.3..115.3)

// Switch Geometry (McMaster 7779K62: 27.8 x 15.9 x 10.3 mm)
sw_len = 27.8;
sw_h   = 15.9;
sw_w   = 10.3;

// Exact non-bridging Two-Stage Centering + Kthunk Cam Polygon (+Y Front lobe in Y-Z plane;
// -Y Rear lobe is exact mirror [-y, z]!). Synthesized for 2x R4-2Z (OD = 15.875 mm, R = 7.9375 mm):
cam_lobe_pts = [
    [28.000, 58.283],
    [36.924, 58.283], [37.494, 59.261], [38.038, 60.249], [38.555, 61.252], [39.045, 62.268],
    [39.509, 63.296], [39.946, 64.336], [40.355, 65.388], [40.737, 66.449], [41.091, 67.520],
    [41.417, 68.600], [41.714, 69.689], [41.983, 70.784], [42.223, 71.887], [42.434, 72.995],
    [42.474, 73.379], [42.480, 73.431], [42.973, 74.109], [43.456, 74.793], [43.930, 75.482],
    [44.352, 76.112], [44.608, 76.531], [44.811, 76.908], [44.967, 77.244], [45.082, 77.540],
    [45.164, 77.796], [45.218, 78.022], [45.344, 78.663], [45.463, 79.314], [45.572, 79.967],
    [45.672, 80.623], [45.762, 81.281], [45.843, 81.941], [45.915, 82.603], [45.977, 83.267],
    [46.030, 83.933], [46.073, 84.600], [46.107, 85.269], [46.131, 85.940], [46.146, 86.611],
    [46.151, 87.284], [46.146, 87.957], [46.132, 88.632], [46.122, 88.931],
    [28.000, 88.931]
];

// Approximate rocker outward deflection angle (deg) for OpenSCAD preview_angle
function rocker_deflect_deg(active_ang) =
    active_ang <= 0 ? 0 :
    active_ang <= 1.35 ? (0.50 * active_ang / 22.36) * (180 / PI) :
    active_ang <= 6.35 ? ((0.675 + 0.50*(active_ang - 1.35) - 0.5*0.075*pow(active_ang - 1.35, 2)) / 22.36) * (180 / PI) :
    ((2.238 + 0.125*(active_ang - 6.35)) / 22.36) * (180 / PI);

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

// ============================================================================
// PART 1: Central Base Spacer, Nyogel Shear-Damped Bearing Carrier & Symmetric Switch Towers
// ============================================================================
module part_base_spacer() {
    half_bay = bay_w / 2 - 0.06;       // 17.44 mm (0.06 mm/side slip fit inside 35.00 mm bay)
    outer_w  = bay_w / 2 + plate_t;    // 22.2625 mm

    difference() {
        union() {
            // 1. Left & right tower riser rails under 47065T278 (Z = 6.04..16.96, Y = -42.5..+42.5)
            //    Leaves center X = -10.2..+10.2 OPEN at Y = +-20 so M8x16 + M8 washer seats metal-to-metal on 5537T951!
            for (sx = [-1, 1]) {
                x_pad = sx > 0 ? 10.2 : -outer_w;
                translate([x_pad, -42.5, 6.04])
                    rbox([outer_w - 10.2, 85.0, tower_z0 - 6.08], r=1.5);
                // Wrap-down key skirts hugging 5537T951 edges (X = +-18.15..+-22.26, Z = 0.2..6.5)
                x_sk = sx > 0 ? 18.15 : -outer_w;
                translate([x_sk, -38.0, 0.2])
                    rbox([outer_w - 18.15, 76.0, 6.3], r=1.0);
            }

            // 2. Center cross-bridges at Y = -4.5..+4.5 and outer ends Y = -42.5..-31.0 & +31.0..+42.5
            translate([-half_bay, -4.5, 6.04])
                rbox([half_bay * 2, 9.0, 5.5], r=1.2);
            for (sy = [-1, 1]) {
                y_br = sy > 0 ? 31.0 : -42.5;
                translate([-half_bay, y_br, 6.04])
                    rbox([half_bay * 2, 11.5, 5.5], r=1.2);
            }

            // 3. Side structural columns + captive 1/4"-20 nut bosses at (+-25.4, 29.7) & (0, 29.7)
            for (sx = [-1, 1]) {
                x_col = sx > 0 ? 10.2 : -half_bay;
                // Symmetric Rear & Front tie-bolt side legs (|Y| = 18.0..42.5, Z = 11.0..45.0)
                translate([x_col, -42.5, 11.0])
                    rbox([half_bay - 10.2, 24.5, 34.0], r=1.4);
                translate([x_col, 18.0, 11.0])
                    rbox([half_bay - 10.2, 24.5, 34.0], r=1.4);
                // Mid bearing column linking lower pad up to 608-2RS carrier (Y = -12.7..+12.7, Z = 16.5..93.2)
                translate([x_col, -12.7, 16.5])
                    rbox([half_bay - 10.2, 25.4, tower_top_z - 16.5], r=1.5);
                // Upper 608-2RS bearing housing widening to Y = -14.5..+14.5 at Z = 66.5..93.2
                translate([x_col, -14.5, 66.5])
                    rbox([half_bay - 10.2, 29.0, tower_top_z - 66.5], r=1.5);

                // 3b. Integrated Pivot Nyogel 767A Labyrinth Shear-Damping Ring (X = +-9.90..+-10.25, Ø24.6 mm)
                //     Creates a calibrated 0.34 mm viscous grease-shear gap against the moving X = +-9.56 mm
                //     47065T278 anodized aluminum yoke cheeks to kill snap-release bounce without hurting Kthunk!
                translate([sx * 10.08, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=24.6, h=0.36, center=true);
            }

            // 4. Dead-Symmetric Centered Front (`SW_UP`) & Rear (`SW_DOWN`) 7779K62 Switch Housings!
            //    Full bay bridge at |Y| = 32.2..42.5 (Z = 13.5..43.5) + centered rear nose |Y| = 42.0..49.8
            //    inside X = -9.4..+9.4 (clears cam_cradle X = +-11.8 walls and Z <= 10.0 floor by >= 3.5 mm!)
            for (sy = [-1, 1]) {
                scale([1, sy, 1]) {
                    translate([-half_bay, 32.2, 13.5])
                        rbox([half_bay * 2, 10.3, 30.0], r=1.4);
                    translate([-9.4, 41.5, 13.5])
                        rbox([18.8, 8.3, 30.0], r=1.2);
                }
            }
        }

        // A. Sim-Lab M8x16 Bolt Access at Y = -20 & +20: Ø15.4 mm head pocket (Z = 6..16.8) + Ø9.6 mm 6mm-hex-key chimney!
        for (ym = [-20.0, 20.0]) {
            translate([0, ym, 6.0 - eps])
                cylinder(d=15.4, h=11.0);
            translate([0, ym, 16.5])
                cylinder(d=9.6, h=48.0);
        }

        // B. 2x User 608-2RS Bearing Pockets (8 x 22 x 7 mm at X = +-10.16..+-17.16, Y = 0, Z = 80.5)
        //    + Annular Nyogel 767A grease-retention groove (Ø18.0..Ø21.6 mm, 0.8 mm deep) on shear face!
        for (sx = [-1, 1]) {
            translate([sx * 13.65, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=22.0 + fit_press, h=7.10, center=true);
            translate([sx * 17.2, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=13.5, h=1.6, center=true);
            // Center clearance through shear ring for Ø11.6 mm bearing_sleeve flange
            translate([sx * 10.05, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=13.8, h=1.2, center=true);
            // Annular Nyogel labyrinth reservoir groove (OD 21.8, ID 17.4, depth 0.75 mm)
            translate([sx * 10.25, 0, pivot_z])
                rotate([0, 90, 0])
                difference() {
                    cylinder(d=21.8, h=0.80, center=true);
                    cylinder(d=17.4, h=1.00, center=true);
                }
        }
        // Top-front relief (Y = +9.0..+15.0, Z = 91.2..93.5) so Ø22.4 mm 3/8"-16 jam-nut boss clears at +10 deg!
        translate([-12.0, 9.0, 91.2])
            cube([24.0, 6.2, 2.5]);

        // C. 1/4"-20 Tie-Bolt Holes & Inner Hex Nut Traps at (-25.4, 29.7), (0, 29.7), (+25.4, 29.7)
        for (yy = [-25.4, 0.0, 25.4]) {
            translate([0, yy, tie_z])
                teardrop_x(d=6.7, h=outer_w * 2 + 4);
            for (sx = [-1, 1]) {
                translate([sx * 12.2, yy, tie_z])
                    rotate([0, 90, 0])
                    cylinder(d=13.1, h=4.4, center=true, $fn=6);
            }
        }
        // Clear 1/4"-20 yoke cross-bolt heads/nuts & stem sweeping through Y = -31.8..+31.8 inside X = +-16.2!
        translate([-16.2, -31.8, 16.0])
            cube([32.4, 63.6, 48.0]);

        // D. Symmetric Centered Front (`SW_UP`) & Rear (`SW_DOWN`) 7779K62 (Omron V-156-1C25) Switch Pockets:
        //    Body X = -5.30..+5.30 (10.6 mm), |Y| = 32.6..48.5 (15.9 mm), Z = 14.5..42.3 (27.8 mm).
        //    Rear M3 hole @ |Y| = 45.7 -> Datasheet OP (20.7 mm) = |Y| = 25.00 mm (clicks @ +-8.50 deg, +1.27 mm OT @ +-10.0 deg!).
        for (sy = [-1, 1]) {
            scale([1, sy, 1]) {
                translate([-5.30, 32.2 - eps, 14.3])
                    cube([10.60, 16.40, 28.30]);
                // Diagonal 10.3 x 22.2 mm M3 mounting holes + counterbores so M3 x 30 mm fits flush!
                for (sh = [[35.4, 39.5], [45.7, 17.3]]) {
                    translate([0, sh[0], sh[1]])
                        teardrop_x(d=3.3, h=bay_w + 4);
                }
                // Front hole (35.4, 39.5) sits inside full-bay bridge -> 4.2 mm outer counterbores:
                translate([-half_bay - eps, 35.4, 39.5])
                    rotate([0, 90, 0])
                    cylinder(d=6.4, h=4.2);
                translate([half_bay - 4.2, 35.4, 39.5])
                    rotate([0, 90, 0])
                    cylinder(d=6.7, h=4.2 + eps, $fn=6);
                // Rear hole (45.7, 17.3) sits directly across the X = -9.4..+9.4 nose (18.8 mm span -> fits M3x20 or M3x25!):
                translate([9.4 - 2.6, 45.7, 17.3])
                    rotate([0, 90, 0])
                    cylinder(d=6.7, h=2.6 + eps, $fn=6);
            }
        }
    }
}

// ============================================================================
// PART 2: Symmetric Lever Core & Dual Opposed Kthunk Cam Lobes (Single Manifold)
// ============================================================================
module part_lever_core() {
    core_w = yoke_gap - 0.16; // 9.44 mm (snug slip inside 9.60 mm gap between 47065T278 cheeks)

    difference() {
        union() {
            // 1. Central stem web clamped by (0, 29.7) and (0, 55.1) 1/4"-20 bolts (Z = 23.0..68.0)
            translate([-core_w/2, -12.5, 23.0])
                rbox([core_w, 25.0, 45.0], r=1.4);

            // 2. Upper crossbar web clamped by (-25.4, 80.5), (0, 80.5), (+25.4, 80.5) (Y = -36..+36, Z = 67.0..93.2)
            translate([-core_w/2, -36.0, 67.0])
                rbox([core_w, 72.0, 26.2], r=1.4);

            // 3. Stick clamping spine bridging Y = +6..+18.5 from Z = 35.0..93.2 around 3/8"-16 shaft
            translate([-core_w/2, 6.0, 35.0])
                rbox([core_w, 12.5, 58.2], r=1.2);

            // 4. Top 3/8"-16 Jam-Nut Boss above 47065T278 yoke (Z = 93.0..101.2)
            translate([0, stick_y, 93.0])
                cylinder(d=18.4, h=2.0);
            translate([0, stick_y, 94.8])
                cylinder(d=22.4, h=6.4);

            // 5. Front (+Y) Two-Stage Centering + Kthunk Cam Lobe (X = -4.90..+4.90 = 9.80 mm wide!)
            //    Engages Front 2x R4-2Z roller (9.96 mm wide) for Downshift / Alt-Reverse (+10 deg)
            rotate([90, 0, 90])
                linear_extrude(height=9.80, center=true)
                polygon(cam_lobe_pts);

            // 6. Rear (-Y) Mirror Two-Stage Centering + Kthunk Cam Lobe (X = -4.90..+4.90 = 9.80 mm wide!)
            //    Engages Rear 2x R4-2Z roller (9.96 mm wide) for Upshift / Alt-Neutral (-10 deg)
            mirror([0, 1, 0])
            rotate([90, 0, 90])
                linear_extrude(height=9.80, center=true)
                polygon(cam_lobe_pts);

            // 7. Symmetric Centered Switch Striker Bar (X = -4.72..+4.72, Y = -17.50..+17.50, Z = 24.4..32.4):
            //    Hits exact OP = +-25.00 mm at +-8.50 deg, with +1.27 mm safe overtravel at +-10.00 deg (< 1.60 mm max OT)!
            translate([-core_w/2, -17.50, 24.4])
                rbox([core_w, 35.00, 8.0], r=1.2);
        }

        // A. 3/8"-16 Stick Bore (Ø9.0 mm thread-forming grip Z = 36..94.8 + Ø9.9 mm clear + 9/16" AF = 16.8 mm hex jam nut!)
        translate([0, stick_y, 36.0])
            cylinder(d=9.0, h=59.0);
        translate([0, stick_y, 94.6])
            cylinder(d=9.9, h=7.0);
        translate([0, stick_y, 95.2])
            cylinder(d=16.8, h=6.4, $fn=6);

        // B. 5x 1/4"-20 Clamp & Pivot Bolt Holes on 1.000" (25.4 mm) 47065T278 Grid:
        //    (-25.4, 80.5), (0, 80.5), (+25.4, 80.5), (0, 55.1), (0, 29.7)
        for (hb = [[-25.4, pivot_z], [0.0, pivot_z], [25.4, pivot_z], [0.0, mid_z], [0.0, tie_z]]) {
            translate([0, hb[0], hb[1]])
                teardrop_x(d=6.6, h=24.0);
        }

        // C. Clear Inverted 47065T278 Aluminum Cheeks (X = +-4.78..+-9.70) across stem & top crossbar!
        for (sx = [-1, 1]) {
            x_pl = sx > 0 ? 4.78 : -9.70;
            // Stem region (Y = -12.9..+12.9, Z = 16.8..93.4)
            translate([x_pl, -12.9, 16.8])
                cube([4.92, 25.8, 76.6]);
            // Top crossbar region (Y = -38.3..+38.3, Z = 67.6..93.4)
            translate([x_pl, -38.3, 67.6])
                cube([4.92, 76.6, 25.8]);
        }
    }
}

// ============================================================================
// PART 3: Symmetric Opposed Die-Spring Cradle (Print 2x: Front +Y & Rear -Y!)
// ============================================================================
module part_cam_cradle() {
    outer_w = bay_w/2 + plate_t; // 22.2625 mm

    difference() {
        union() {
            // 1. Outboard tie-bolt ears clamping outside 47065T278 at (+25.4, 29.7) w/ 1/4"-20 x 5/8" screws
            for (sx = [-1, 1]) {
                x_ear = sx > 0 ? (outer_w + 0.15) : -(outer_w + 4.15);
                translate([x_ear, 18.0, 21.5])
                    rbox([4.0, 27.2, 16.4], r=1.5);

                // Smooth gusset stepping inward at Y = 44.5..46.5 (completely clear of base_spacer & 47065T278!)
                x_wall = sx > 0 ? 11.8 : -outer_w;
                hull() {
                    translate([x_ear, 43.0, 21.5])
                        cube([4.0, 2.2, 16.4]);
                    translate([x_wall, 45.2, 10.0])
                        cube([outer_w - 11.8, 3.0, 32.0]);
                }

                // Main side frame wall (X = +-11.8..+-22.26, Y = 45.2..101.5, Z = 6.04..58.0)
                translate([x_wall, 45.2, 6.04])
                    rbox([outer_w - 11.8, cradle_end_y - 45.2, 51.96], r=1.5);

                // Wrap-down key skirts along 5537T951 spine (X = +-18.15..+-22.26, Y = 45.2..78.0, Z = 0.2..6.5)
                x_sk = sx > 0 ? 18.15 : -outer_w;
                translate([x_sk, 45.2, 0.2])
                    rbox([outer_w - 18.15, 32.8, 6.3], r=1.0);

                // Stepped inner rocker pivot boss reaching X = +-9.20 around rocker hub (54.0, 48.3)
                x_boss = sx > 0 ? 9.20 : -14.0;
                translate([x_boss, rock_piv_y, rock_piv_z])
                    rotate([0, 90, 0])
                    cylinder(d=13.0, h=4.8);

                // Upper open-window spring trough cheeks (Y = 66.0..101.5, Z = 56.0..93.2)
                // Leaves Y = 43.5..66.0 OPEN above Z = 58 so the 2x R4-2Z roller & cam lobe are visible!
                translate([x_wall, 66.0, 56.0])
                    rbox([outer_w - 11.8, cradle_end_y - 66.0, tower_top_z - 56.0], r=1.5);
            }

            // 2. Solid 4.0 mm Sim-Lab Rig Mounting Floor over 5537T951 Y = +60.0 M8 hole!
            //    (Z = 6.04..10.00; w/ 1.6 mm M8 washer + M8x20 SHCS -> tip Z = -8.40 mm in drop-in T-nut!)
            translate([-outer_w, 46.5, 6.04])
                rbox([outer_w * 2, 29.5, 3.96], r=1.5);

            // 3. Outer Endwall & 1/4"-20 Preload Adjuster Block (Y = 92.0..101.5, Z = 6.04..93.2)
            //    Supports 3/4" x 1.50" die spring at Z = 82.8 and M3 Pico pod bosses below!
            translate([-outer_w, 92.0, 6.04])
                rbox([outer_w * 2, cradle_end_y - 92.0, tower_top_z - 6.04], r=1.5);

            // 4. Lower spring trough floor (Y = 67.5..93.0, Z = 66.8..70.8)
            translate([-outer_w, 67.5, 66.8])
                rbox([outer_w * 2, 25.5, 4.0], r=1.0);
        }

        // A. Sim-Lab M8x20 mounting hole at (0, 60.0) + full vertical wrench/head access chimney (Ø16.0 mm)!
        translate([0, 60.0, 6.0 - eps])
            cylinder(d=8.5, h=4.0 + 2*eps);
        translate([0, 60.0, 10.0])
            cylinder(d=16.0, h=62.0);

        // B. Outboard 1/4"-20 tie-bolt holes at (+25.4, 29.7)
        for (sx = [-1, 1]) {
            translate([sx * (outer_w + 2.15), 25.4, tie_z])
                teardrop_x(d=6.7, h=8.0);
        }

        // C. Rocker Pivot 1/4"-20 Bore at (54.0, 48.3) + 4.5 mm outer counterbores
        //    Span between counterbore floors = 44.52 - 9.0 = 35.52 mm -> fits standard 1/4"-20 x 1-1/2" (38.1 mm) SHCS + locknut flush!
        translate([0, rock_piv_y, rock_piv_z])
            teardrop_x(d=6.6, h=outer_w * 2 + 4.0);
        translate([-outer_w - eps, rock_piv_y, rock_piv_z])
            rotate([0, 90, 0])
            cylinder(d=11.0, h=4.5);
        translate([outer_w - 4.5, rock_piv_y, rock_piv_z])
            rotate([0, 90, 0])
            cylinder(d=13.1, h=4.5 + eps, $fn=6);

        // D. Cylindrical 3/4" Die-Spring Trough (Ø19.8 mm clear for Ø18.5 mm spring + guided preload cap!)
        translate([0, 65.5, spr_z0])
            rotate([-90, 0, 0])
            cylinder(d=19.8, h=28.3);

        // E. 1/4"-20 Preload Adjuster Bolt Bore & Top-Drop Captive 1/4"-20 Hex Nut Slot (7/16" AF = 11.11 mm -> 11.45 mm slot!)
        translate([0, 96.5, spr_z0])
            teardrop_y(d=6.7, h=14.0);
        translate([-5.725, 94.8, spr_z0 - 6.6])
            cube([11.45, 4.9, 20.0]);

        // F. 2x M3 Mounting Holes in lower outer endwall (X = +-13.0, Z = 20.0 & 48.0) for Rear Pi Pico Pod
        for (sx = [-1, 1], zz = [20.0, 48.0]) {
            translate([sx * 13.0, 96.5, zz])
                teardrop_y(d=2.9, h=12.0);
        }
    }
}

// ============================================================================
// PART 4: High-Ratio (1.57x) 2x R4-2Z Cam Rocker Arm (Print 2x: Front & Rear!)
// ============================================================================
module part_cam_rocker() {
    // Fork clear pocket = 10.60 mm (X = -5.30..+5.30) -> fits 2x R4-2Z (9.96 mm) + 2x 0.30 mm inner-race shims!
    difference() {
        union() {
            // 1. Lower pivot hub barrel (X = -8.9..+8.9 = 17.8 mm wide, Ø13.5 mm)
            translate([0, rock_piv_y, rock_piv_z])
                rotate([0, 90, 0])
                cylinder(d=13.5, h=17.8, center=true);

            // 2. Left & right fork cheeks (X = -8.9..-5.3 and +5.3..+8.9 = 3.6 mm thick!)
            //    Roller boss Ø11.0 mm (R=5.5 < R=7.94 bearing!) leaves >5.2 mm air gap to 47065T278 wing!
            for (sx = [-1, 1]) {
                x_c = sx * 7.10;
                hull() {
                    translate([x_c, rock_piv_y, rock_piv_z])
                        rotate([0, 90, 0])
                        cylinder(d=13.2, h=3.60, center=true);
                    translate([x_c, rol_y0, rol_z0])
                        rotate([0, 90, 0])
                        cylinder(d=11.0, h=3.60, center=true);
                    translate([x_c, spr_y0 - 2.0, spr_z0])
                        rotate([0, 90, 0])
                        cylinder(d=12.0, h=3.60, center=true);
                }
            }

            // 3. Upper Die-Spring Thrust Face (Ø18.4 mm flange at Y = 56.0..59.5, Z = 82.8 — clears Ø15.88 roller below!)
            hull() {
                translate([-8.9, 56.0, spr_z0 - 6.5])
                    rbox([17.8, 3.5, 13.0], r=1.2);
                translate([0, 56.0, spr_z0])
                    rotate([-90, 0, 0])
                    cylinder(d=18.4, h=3.5);
            }

            // 4. Integral Ø9.4 x 9.5 mm Spring Guide Spigot (fits inside 3/4" die spring's 3/8" [9.5-10.2 mm] ID!)
            translate([0, spr_y0 - eps, spr_z0])
                rotate([-90, 0, 0])
                cylinder(d=9.4, h=8.5);
            translate([0, spr_y0 + 8.4, spr_z0])
                rotate([-90, 0, 0])
                cylinder(d1=9.4, d2=7.0, h=1.5);
        }

        // A. Rocker Pivot 1/4"-20 Axle Bore at (54.0, 48.3)
        translate([0, rock_piv_y, rock_piv_z])
            teardrop_x(d=6.55, h=22.0);

        // B. 2x R4-2Z Roller 1/4"-20 Axle Bore at (50.0, 70.3) (fits 1/4"-20 x 1" SHCS + 1/4"-20 hex nut!)
        translate([0, rol_y0, rol_z0])
            teardrop_x(d=6.55, h=22.0);
    }
}

// ============================================================================
// PART 5: Top Symmetric +-10.25 deg Hard-Stop & Stationary Alt-Mode Switch Gate
// ============================================================================
module part_gate() {
    outer_w = bay_w/2 + plate_t; // 22.2625 mm

    difference() {
        union() {
            // 1. Top gate deck (X = -22.26..+22.26, Y = -14.0..+36.5, Z = 107.3..115.3)
            //    + Integrated +X Stationary Alt-Switch Wing (X = +16.0..+35.8, Y = -2.5..+28.5, Z = 107.3..115.3)
            //      carrying SW_ALT (McMaster 7779K62 #3) with ZERO wires on the moving stick!
            translate([-outer_w, -14.0, gate_z0])
                rbox([outer_w * 2, 50.5, gate_h], r=3.0);
            translate([14.0, -2.5, gate_z0])
                rbox([21.8, 31.0, gate_h], r=2.5);

            // 2. Side mounting legs clamping outside 47065T278 at (0, 80.5)
            //    Total pivot span = 44.68 + 2*3.6 = 51.88 mm -> fits 1/4"-20 x 2-1/4" (57.15 mm) SHCS + locknut!
            for (sx = [-1, 1]) {
                x_ear = sx > 0 ? (outer_w + 0.08) : -(outer_w + 3.68);
                translate([x_ear, -15.5, 72.0])
                    rbox([3.6, 31.0, gate_z0 + gate_h - 72.0], r=1.5);
                // Anti-rotation saddle lugs hugging 47065T278's 25.4 mm stem edges (Y = +-12.7)
                x_lug = sx > 0 ? (outer_w - 4.5) : -outer_w;
                translate([x_lug, -16.7, 84.0])
                    rbox([4.5, 3.85, gate_z0 - 84.0 + eps], r=1.0);
                translate([x_lug,  12.85, 84.0])
                    rbox([4.5, 3.85, gate_z0 - 84.0 + eps], r=1.0);
            }
        }

        // A. Symmetric +-10.25 deg Hard-Stop Guide Slot (X = -8.65..+8.65, Y = -1.95..+27.75):
        //    Keys `part_collar`'s 16.80 mm flat-sided stem against rotation while stopping throw solidly at +-10.25 deg!
        translate([-8.65, -1.95, gate_z0 - eps])
            rbox([17.30, 29.70, gate_h + 2*eps], r=8.40);

        // B. +X Keyway Through-Slot for `part_collar`'s X = +12.20 mm Flat Alt-Cam Cheek (Y = -4.2..+30.0):
        //    Allows the Alt-Cam Cheek to rest flush inside `part_gate` when down and rise cleanly into `SW_ALT` when lifted!
        translate([0.0, -4.2, gate_z0 - eps])
            rbox([12.65, 34.2, gate_h + 2*eps], r=1.5);

        // C. 2x Vertical M3 Mounting Holes + Bottom Hex Nut Traps on +X Wing for `SW_ALT` (7779K62 #3):
        //    Switch body sits on Z = 115.3 at X = +18.6..+34.5, Y = -1.0..+26.8 -> OP = X = +11.00 mm!
        for (gh = [[21.4, 1.8], [31.7, 24.0]]) {
            translate([gh[0], gh[1], gate_z0 - eps])
                cylinder(d=3.3, h=gate_h + 2*eps);
            translate([gh[0], gh[1], gate_z0 - eps])
                cylinder(d=6.7, h=3.2, $fn=6);
        }

        // D. 1/4"-20 Main Pivot Clamping Bore at (0, 80.5)
        translate([0, 0, pivot_z])
            teardrop_x(d=6.65, h=outer_w * 2 + 12);
    }
}

// ============================================================================
// PART 6: Non-Rotating Alt-Mode Sliding Collar (Zero Moving Wires · Invariant Cam Arc)
// ============================================================================
module part_collar() {
    difference() {
        union() {
            // 1. Flat-sided anti-rotation guide barrel (X = -8.40..+8.40, Y = +4.30..+21.10, Z = 103.8..132.0):
            //    Stays engaged in `part_gate` (Z = 107.3..115.3) across full 0..+10.5 mm lift & provides +-10.25 deg stops!
            translate([-8.40, stick_y - 8.40, 103.8])
                rbox([16.80, 16.80, 28.2], r=8.39);

            // 2. +X Flat Alt-Cam Cheek (X = +12.20 mm) w/ Pivot-Concentric R = 36.2->38.0 mm Top Bevel:
            //    - Collar Down (lift=0): top bevel stays at Z_world <= 116.24 mm across ALL -10..+10 deg (2.1 mm below SW_ALT roller!)
            //    - Collar Up (lift=+9.5..10.5): flat X = +12.20 mm cheek rises across Z = 118.3..122.6 mm, depressing SW_ALT
            //      by exact +1.20 mm past X_OP = +11.00 mm (< 1.60 mm max OT) with 0.000 mm X-variation from -10 to +10 deg!
            intersection() {
                translate([0.0, stick_y - 10.5, 104.2])
                    rbox([12.20, 21.0, 14.5], r=1.4);
                translate([0, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(r1=38.0, r2=36.2, h=14.0);
            }
            intersection() {
                translate([0.0, stick_y - 10.5, 104.2])
                    rbox([12.20, 21.0, 14.5], r=1.4);
                translate([0, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(r=36.2, h=26.0, center=true);
            }

            // 3. Upper ergonomic grip transition & Ø32.0 mm Two-Finger Alt-Pull Flange (Z = 128.0..136.5)
            translate([0, stick_y, 127.5])
                cylinder(d1=16.8, d2=23.6, h=4.0);
            translate([0, stick_y, 131.5])
                cylinder(d=32.0, h=5.0);
        }

        // Central 3/8"-16 sliding bore (Ø10.1 mm clears 9.525 mm OD cleanly)
        translate([0, stick_y, 103.8 - eps])
            cylinder(d=10.1, h=33.0);

        // Internal return-spring pocket (Ø14.0 mm, Z = 122.5..136.5+eps; accepts spare/hardware return spring)
        translate([0, stick_y, 122.5])
            cylinder(d=14.0, h=14.2);
    }
}

// ============================================================================
// PART 7: Sequential Barrel Shift Knob (Fits Uncut 3/8"-16 x 8" Rod, Z = 150..242)
// ============================================================================
module part_knob() {
    difference() {
        union() {
            // Lower collar-stop neck (Ø23.6 mm, Z = 150.0..165.0 -> 13.5 mm lift clearance above collar!)
            translate([0, stick_y, 150.0])
                cylinder(d=23.6, h=15.0);
            // Tapered transition (Z = 163.0..177.0)
            translate([0, stick_y, 163.0])
                cylinder(d1=23.6, d2=34.0, h=14.0);
            // Main sequential barrel + domed top (Ø34.0 mm, Z = 177.0..242.0 -> grip center @ Z = 209.0!)
            translate([0, stick_y, 177.0])
                cylinder(d=34.0, h=48.0);
            translate([0, stick_y, 225.0])
                sphere(d=34.0);
        }

        // 3/8"-16 rod bore (Z = 150.0..239.5) + rear-entry captive 3/8"-16 hex nut slot (9/16" AF = 14.29 mm) at Z = 164
        translate([0, stick_y, 150.0 - eps])
            cylinder(d=9.9, h=89.6);
        translate([0, stick_y, 164.0])
            cylinder(d=16.8, h=8.8, $fn=6);
        translate([-7.4, stick_y - 16.0, 164.0])
            cube([14.8, 16.0, 8.8]);

        // Upper return-spring recess (Ø14.2 mm, Z = 150.0..158.0)
        translate([0, stick_y, 150.0 - eps])
            cylinder(d=14.2, h=8.2);
    }
}

// ============================================================================
// PART 8: Bolt-On Rear Raspberry Pi Pico Pod (Mounts to Rear Cradle Endwall)
// ============================================================================
module part_pico_mount() {
    // Bolts cleanly onto Rear Cradle (-Y = -101.5) via 4x M3 holes at X = +-13.0, Z = 20.0 & 48.0,
    // staying below Z = 65.0 so the Rear 1/4"-20 Preload Adjuster Screw at Z = 82.8 is 100% unobstructed!
    difference() {
        union() {
            translate([-16.5, -116.5, 8.0])
                rbox([33.0, 15.0, 57.0], r=2.0);
        }

        // Open-top Pi Pico pocket (51 x 21 mm upright in X-Z: X = -11.2..+11.2, Z = 10.5..65.5)
        translate([-11.2, -113.0, 10.5])
            cube([22.4, 11.6, 55.5]);

        // Wire pass-through slot from Rear Cradle (-Y)
        translate([-7.0, -105.0, 12.0])
            cube([14.0, 5.0, 18.0]);

        // 4x M3 mounting holes + recessed head pockets into Rear Cradle
        for (sx = [-1, 1], zz = [20.0, 48.0]) {
            translate([sx * 13.0, -109.0, zz])
                teardrop_y(d=3.4, h=18.0);
            translate([sx * 13.0, -116.5 - eps, zz])
                rotate([-90, 0, 0])
                cylinder(d=6.2, h=5.0);
        }
    }

    // 4x M2 standoffs for Raspberry Pi Pico (47.0 x 11.4 mm pitch)
    difference() {
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -113.0, 37.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=4.6, h=3.2);
        }
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -113.0 - eps, 37.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=1.8, h=3.6);
        }
    }
}

// ============================================================================
// PART 9: Flanged 608-2RS -> 1/4"-20 Pivot Bearing Sleeves (2x)
// ============================================================================
module part_bearing_sleeve() {
    // Adapts User 608-2RS (8 x 22 x 7 mm @ X = +-10.16..+-17.16) to 1/4"-20 (6.35 mm) main pivot bolt
    // with 0.60 mm inner-race thrust flange (Ø11.6 mm @ X = +-9.56..+-10.16) spacing 47065T278 yoke cleanly!
    for (sx = [-1, 1]) {
        difference() {
            union() {
                translate([sx * 9.86, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=11.6, h=0.58, center=true);
                translate([sx * 13.55, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=7.94, h=7.50, center=true);
            }
            translate([sx * 13.30, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=6.50, h=9.0, center=true);
        }
    }
}

// ============================================================================
// PART 10: Guided Die-Spring Preload Caps (2x: Front & Rear)
// ============================================================================
module part_spring_cap_single() {
    // Non-rotating spring follower seated at Y = spr_seat_y0 (93.6 mm) inside Ø19.8 mm cradle bore:
    // Ø18.6 mm flange backs the 3/4" die spring, Ø9.4 mm spigot centers its 3/8" ID, and rear conical dimple
    // centers the 1/4"-20 preload screw tip!
    difference() {
        union() {
            translate([0, spr_seat_y0, spr_z0])
                rotate([-90, 0, 0])
                cylinder(d=18.6, h=2.6);
            translate([0, spr_seat_y0 - 6.0, spr_z0])
                rotate([-90, 0, 0])
                cylinder(d=9.4, h=6.0 + eps);
        }
        translate([0, spr_seat_y0 + 1.2, spr_z0])
            rotate([-90, 0, 0])
            cylinder(d1=4.0, d2=6.8, h=1.5);
    }
}

module part_spring_cap() {
    part_spring_cap_single();
    rotate([0, 0, 180]) part_spring_cap_single();
}

// ============================================================================
// PART 11: Datasheet-Verified R4-2Z Inner-Race Centering Shims (4x: 2 per Rocker)
// ============================================================================
module part_roller_shim_pair() {
    // Centers 2x R4-2Z (2 x 4.978 = 9.96 mm wide) inside 10.60 mm rocker fork (X = +-4.98..+-5.28)
    // Verified R4-2Z max inner-ring shoulder d_a = 0.300" (7.62 mm) -> Ø7.50 mm OD clears the 2Z dust shields 100%!
    for (sx = [-1, 1]) {
        translate([sx * 5.13, rol_y0, rol_z0])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=7.50, h=0.28, center=true);
                cylinder(d=6.50, h=1.0, center=true);
            }
    }
}

module part_roller_shim() {
    part_roller_shim_pair();
    rotate([0, 0, 180]) part_roller_shim_pair();
}

// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE — Exact Sim-Lab T-Nuts, 10-Series Al & SAE Parts
// ============================================================================

module ots_simlab() {
    // Sim-Lab GT1 40x80 mm Slot-8 Aluminum Extrusion (Z = -80..0, X = -20..+20)
    // Exact Slot-8 top cavity: 8.0 mm throat (Z = -4.5..0), 16.8 x 7.5 mm inner cavity (Z = -12.0..-4.5).
    // HARD SLOT FLOOR AT Z = -12.0 mm!
    color([0.24, 0.27, 0.32, 0.42])
    difference() {
        translate([-20.0, -125.0, -80.0])
            cube([40.0, 250.0, 80.0]);
        // Top center Slot-8 T-slot (Z = -12.0..0)
        translate([-4.0, -126.0, -4.5])
            cube([8.0, 252.0, 4.6]);
        translate([-8.4, -126.0, -12.0])
            cube([16.8, 252.0, 7.55]);
        // Side Slot-8 grooves at Z = -20 & Z = -60 for visual fidelity
        for (sx = [-1, 1], zz = [-20.0, -60.0]) {
            x_th = sx > 0 ? 15.5 : -20.1;
            x_cv = sx > 0 ? 8.0 : -15.55;
            translate([x_th, -126.0, zz - 4.0]) cube([4.6, 252.0, 8.0]);
            translate([x_cv, -126.0, zz - 8.4]) cube([7.55, 252.0, 16.8]);
        }
    }
}

module ots_tnuts() {
    // 4x Sim-Lab Slot-8 Roll-In / Drop-In M8 Spring-Ball T-Nuts @ Y = -60, -20, +20, +60 mm
    // Pulled flush against Z = -4.5 mm slot lip: body Z = -11.8..-4.5 (7.3 mm), neck Z = -4.5..-3.3 (1.2 mm).
    color([0.82, 0.68, 0.28])
    for (ym = [-60.0, -20.0, 20.0, 60.0]) {
        difference() {
            union() {
                // Main roll-in body (13.6 mm wide x 22.0 mm long x 7.3 mm tall, rounded bottom corners)
                hull() {
                    translate([-6.8, ym - 11.0, -8.8])
                        cube([13.6, 22.0, 4.3]);
                    for (sx = [-1, 1]) {
                        translate([sx * 3.8, ym, -8.8])
                            rotate([90, 0, 0])
                            cylinder(r=3.0, h=22.0, center=true);
                    }
                }
                // Slot-8 alignment neck (7.6 mm wide x 22.0 mm long, Z = -4.5..-3.3)
                translate([-3.8, ym - 11.0, -4.5])
                    cube([7.6, 22.0, 1.2]);
            }
            // M8x1.25 threaded bore (Ø6.8 mm minor diameter; M8 bolt threads engage Z = -3.3..-8.40 mm!)
            translate([0, ym, -12.0])
                cylinder(d=6.8, h=9.0);
        }
    }
}

module ots_spine() {
    // 1x McMaster 5537T951 (156 x 36 x 6.0 mm Al plate, centered at Y = -78..+78; Ø8.4 mm @ -60, -20, +20, +60)
    color([0.78, 0.81, 0.85])
    difference() {
        translate([-spine_w/2, -spine_len/2, 0.0])
            cube([spine_w, spine_len, 6.0]);
        for (ym = [-60.0, -20.0, 20.0, 60.0]) {
            translate([0, ym, -eps])
                cylinder(d=8.4, h=6.0 + 2*eps);
        }
    }
}

module plate_47065T278_2d() {
    // McMaster 47065T278: 3.00" x 3.00" (76.2 x 76.2 mm) Tee Surface Bracket for 1" Rail (5x Ø0.281" = 7.14 mm @ 1.00" pitch)
    difference() {
        union() {
            translate([-38.1, 0.0]) square([76.2, 25.4]);
            translate([-12.7, 0.0]) square([25.4, 76.2]);
        }
        for (pt = [[-25.4, 12.7], [0.0, 12.7], [25.4, 12.7], [0.0, 38.1], [0.0, 63.5]]) {
            translate(pt) circle(d=7.14);
        }
    }
}

module ots_towers() {
    // 2x Upright McMaster 47065T278 Outer Fixed Towers (X = +-17.50..+-22.2625, Z = 17.0..93.2)
    color([0.85, 0.88, 0.92, 0.55])
    for (sx = [-1, 1]) {
        x0 = sx > 0 ? bay_w/2 : -(bay_w/2 + plate_t);
        translate([x0, 0, tower_z0])
            rotate([90, 0, 90])
            linear_extrude(height=plate_t)
            plate_47065T278_2d();
    }
}

module ots_yoke() {
    // 2x Inverted McMaster 47065T278 Moving Lever Yoke Cheeks (X = +-4.80..+-9.5625, Z = 17.0..93.2)
    // Top crossbar at Z = 67.8..93.2 (holes @ (-25.4,80.5), (0,80.5), (+25.4,80.5)); stem holes @ (0,55.1), (0,29.7)!
    color([0.62, 0.68, 0.76])
    for (sx = [-1, 1]) {
        x0 = sx > 0 ? yoke_gap/2 : -(yoke_gap/2 + plate_t);
        translate([x0, 0, tower_top_z])
            mirror([0, 0, 1])
            rotate([90, 0, 90])
            linear_extrude(height=plate_t)
            plate_47065T278_2d();
    }
}

module ots_stick() {
    // 1x McMaster 99086A352 (3/8"-16 x 8.00" = 203.2 mm Grade B7 steel threaded rod, uncut: Z = 36.0..239.2)
    // + 2x 3/8"-16 steel hex nuts (1x jammed at Z = 95.2, 1x captive in knob at Z = 164.0)
    color([0.90, 0.92, 0.95]) {
        translate([0, stick_y, 36.0])
            cylinder(d=9.525, h=203.2);
        translate([0, stick_y, 95.2])
            cylinder(d=16.5, h=6.0, $fn=6);
        translate([0, stick_y, 164.2])
            cylinder(d=16.5, h=8.3, $fn=6);
    }
}

module ots_bearings() {
    // 2x User 608-2RS Main Pivot Bearings (8 x 22 x 7 mm @ X = +-10.16..+-17.16, Y = 0, Z = 80.5)
    color([0.35, 0.40, 0.46])
    for (sx = [-1, 1]) {
        translate([sx * 13.66, 0, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=22.0, h=7.0, center=true);
                cylinder(d=8.0, h=7.4, center=true);
            }
    }
}

module ots_cam_roller_single() {
    // 2x McMaster 60355K246 (R4-2Z: 1/4" [6.35mm] ID x 5/8" [15.875mm] OD x 0.196" [4.978mm] W) side-by-side
    // + 1/4"-20 x 1" (25.4 mm) SHCS & 1/4"-20 hex nut!
    color([0.38, 0.44, 0.52])
    for (sx = [-1, 1]) {
        translate([sx * 2.49, rol_y0, rol_z0])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=15.875, h=4.95, center=true);
                cylinder(d=6.35, h=5.2, center=true);
            }
    }
    color([0.22, 0.25, 0.30]) {
        translate([-8.9, rol_y0, rol_z0])
            rotate([0, 90, 0])
            cylinder(d=6.35, h=25.4);
        translate([-15.25, rol_y0, rol_z0])
            rotate([0, 90, 0])
            cylinder(d=9.52, h=6.35);
        translate([8.9, rol_y0, rol_z0])
            rotate([0, 90, 0])
            cylinder(d=12.7, h=5.5, $fn=6);
    }
}

module ots_cam_springs() {
    // 2x McMaster 9584K32 Red Chrome-Silicon Die Springs (3/4" Hole [OD 18.5 mm] x 1.50" [38.1 mm] free length)
    color([0.85, 0.16, 0.16])
    for (sy = [-1, 1]) {
        scale([1, sy, 1])
        translate([0, spr_y0, spr_z0])
            rotate([-90, 0, 0])
            difference() {
                cylinder(d=18.5, h=spr_seat_y0 - spr_y0);
                cylinder(d=10.2, h=spr_seat_y0 - spr_y0 + 1.0);
            }
    }
}

module ots_yoke_bolts() {
    // 4x 1/4"-20 x 1" (25.4 mm) Button-Head / Low-Profile Socket Screws + 1/4"-20 Hex Nuts clamping Lever Yoke
    // (Button-head height = 3.35 mm -> total span = 28.75 mm inside 35.0 mm bay!)
    color([0.22, 0.25, 0.30])
    for (hb = [[-25.4, pivot_z], [25.4, pivot_z], [0.0, mid_z], [0.0, tie_z]]) {
        translate([-9.56, hb[0], hb[1]])
            rotate([0, 90, 0])
            cylinder(d=6.35, h=25.4);
        translate([-12.91, hb[0], hb[1]])
            rotate([0, 90, 0])
            cylinder(d=11.1, h=3.35);
        translate([9.56, hb[0], hb[1]])
            rotate([0, 90, 0])
            cylinder(d=12.7, h=5.5, $fn=6);
    }
}

module ots_bolts() {
    outer_w = bay_w/2 + plate_t; // 22.2625 mm

    color([0.22, 0.25, 0.30]) {
        // 1. RIG MOUNTING BOLTS (ALL 4 REACH EXACTLY Z = -8.40 mm IN M8 T-NUTS — 3.60 mm CLEAR OF Z = -12.0 FLOOR!):
        //    1a. Inner 2x User M8 x 16 mm SHCS + 1.6 mm DIN 125 washer directly on 6.0 mm 5537T951 @ Y = -20, +20:
        //        Shank spans Z = -8.40..+7.60 (16.0 mm); washer Z = 6.0..7.6; head Z = 7.6..15.6!
        for (ym = [-20.0, 20.0]) {
            translate([0, ym, -8.40]) cylinder(d=8.0, h=16.0);
            translate([0, ym,  6.04]) cylinder(d=15.0, h=1.56);
            translate([0, ym,  7.60]) cylinder(d=13.0, h=8.00);
        }
        //    1b. Outer 2x User M8 x 20 mm SHCS + 1.6 mm DIN 125 washer on 4.0 mm Cradle Floor + 6.0 mm 5537T951 @ Y = -60, +60:
        //        Shank spans Z = -8.40..+11.60 (20.0 mm); washer Z = 10.04..11.6; head Z = 11.6..19.6!
        for (ym = [-60.0, 60.0]) {
            translate([0, ym, -8.40]) cylinder(d=8.0, h=20.0);
            translate([0, ym, 10.04]) cylinder(d=15.0, h=1.56);
            translate([0, ym, 11.60]) cylinder(d=13.0, h=8.00);
        }

        // 2. Main Pivot Axle: 1x 1/4"-20 x 2-1/4" (57.15 mm) SHCS + 1/4"-20 Locknut @ (0, 80.5)
        translate([-(outer_w + 3.75), 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=6.35, h=57.15);
        translate([-(outer_w + 3.75 + 6.35), 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=9.52, h=6.35);
        translate([outer_w + 3.75, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=12.7, h=5.5, $fn=6);

        // 3. 4x Cradle-to-Tower Tie Screws: 1/4"-20 x 5/8" (15.88 mm) @ (X = +-26.41, Y = +-25.4, Z = 29.7)
        //    Engages captive 1/4"-20 nuts in base_spacer while stopping at X = +-10.53 (0.97 mm clear of swinging yoke!)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (outer_w + 4.20), sy * 25.4, tie_z])
                rotate([0, sx > 0 ? -90 : 90, 0])
                cylinder(d=6.35, h=15.88);
        }

        // 4. 2x Rocker Pivot Bolts: 1/4"-20 x 1-1/2" (38.1 mm) SHCS + Locknut @ (0, +-54.0, 48.3)
        for (sy = [-1, 1]) {
            translate([-(outer_w - 4.45), sy * rock_piv_y, rock_piv_z])
                rotate([0, 90, 0])
                cylinder(d=6.35, h=38.1);
        }

        // 5. 2x Die-Spring Preload Adjuster Screws: 1/4"-20 x 1" (25.4 mm) SHCS + Captive 1/4"-20 Hex Nut @ Z = 82.8
        for (sy = [-1, 1]) {
            scale([1, sy, 1]) {
                translate([0, spr_seat_y0 + 1.5, spr_z0])
                    rotate([-90, 0, 0])
                    cylinder(d=6.35, h=20.0);
                translate([0, 115.0, spr_z0])
                    rotate([-90, 0, 0])
                    cylinder(d=9.52, h=6.35);
                translate([0, 95.0, spr_z0])
                    rotate([-90, 30, 0])
                    cylinder(d=12.7, h=4.5, $fn=6);
            }
        }
    }
}

module ots_switches() {
    // 3x McMaster 7779K62 (Omron V-156-1C25) SPDT Roller Microswitches — Exact Datasheet OP = 20.7 mm!
    color([0.12, 0.12, 0.14]) {
        // 1 & 2. Symmetric Centered Front (`SW_UP`) & Rear (`SW_DOWN`) Vertical Switches:
        //        X = -5.15..+5.15 (10.3), |Y| = 32.6..48.5 (15.9), Z = 14.5..42.3 (27.8)
        for (sy = [-1, 1]) {
            scale([1, sy, 1])
                translate([-sw_w/2, 32.6, 14.5])
                cube([sw_w, sw_h, sw_len]);
        }
        // 3. Stationary Top-Gate Alt-Mode Switch (`SW_ALT`) on +X Wing of `part_gate`:
        //    X = +18.6..+34.5 (15.9), Y = -1.0..+26.8 (27.8), Z = 115.32..125.62 (10.3)
        translate([18.6, -1.0, gate_z0 + gate_h + 0.02])
            cube([sw_h, sw_len, sw_w]);
    }
    // Datasheet-accurate Ø4.8 mm roller actuators (resting at FP = OP +- 1.5 mm!)
    color([0.75, 0.78, 0.82]) {
        for (sy = [-1, 1]) {
            translate([0, sy * 25.9, 28.4])
                rotate([0, 90, 0])
                cylinder(d=4.8, h=4.2, center=true);
        }
        translate([11.9, 12.9, gate_z0 + gate_h + sw_w/2])
            cylinder(d=4.8, h=4.2, center=true);
    }
}

module ots_pico() {
    // Raspberry Pi Pico (21 x 51 x 1.6 mm PCB upright inside rear pod)
    color([0.08, 0.50, 0.24])
        translate([-10.5, -109.8, 12.0])
        cube([21.0, 1.6, 51.0]);
}

// ============================================================================
// ARTICULATED SUB-ASSEMBLIES & FULL RENDER DISPATCH
// ============================================================================

module moving_lever_group(ang=0, col_lift=0, inc_ots=true) {
    translate([0, 0, pivot_z])
    rotate([-ang, 0, 0])
    translate([0, 0, -pivot_z]) {
        color([0.02, 0.71, 0.83]) part_lever_core();
        translate([0, 0, col_lift])
            color([0.96, 0.62, 0.04]) part_collar();
        color([0.94, 0.27, 0.27]) part_knob();
        if (inc_ots) {
            ots_yoke();
            ots_stick();
            ots_yoke_bolts();
        }
    }
}

module articulated_rocker_front(ang=0, inc_ots=true) {
    d_ang = rocker_deflect_deg(ang);
    translate([0, rock_piv_y, rock_piv_z])
    rotate([-d_ang, 0, 0])
    translate([0, -rock_piv_y, -rock_piv_z]) {
        color([0.52, 0.80, 0.09]) part_cam_rocker();
        color([0.98, 0.45, 0.09]) part_roller_shim_pair();
        if (inc_ots) ots_cam_roller_single();
    }
}

module articulated_rocker_rear(ang=0, inc_ots=true) {
    d_ang = rocker_deflect_deg(-ang);
    rotate([0, 0, 180])
    translate([0, rock_piv_y, rock_piv_z])
    rotate([-d_ang, 0, 0])
    translate([0, -rock_piv_y, -rock_piv_z]) {
        color([0.52, 0.80, 0.09]) part_cam_rocker();
        color([0.98, 0.45, 0.09]) part_roller_shim_pair();
        if (inc_ots) ots_cam_roller_single();
    }
}

module full_assembly(ang=preview_angle, col_lift=preview_collar_lift) {
    color([0.15, 0.39, 0.92]) part_base_spacer();
    color([0.06, 0.65, 0.91]) part_cam_cradle();
    color([0.06, 0.65, 0.91]) rotate([0, 0, 180]) part_cam_cradle();
    color([0.06, 0.73, 0.51]) part_gate();
    color([0.55, 0.36, 0.96]) part_pico_mount();
    color([0.08, 0.72, 0.65]) part_bearing_sleeve();
    color([0.93, 0.28, 0.60]) part_spring_cap();

    articulated_rocker_front(ang, show_hardware);
    articulated_rocker_rear(ang, show_hardware);
    moving_lever_group(ang, col_lift, show_hardware);

    if (show_hardware) {
        ots_simlab();
        ots_tnuts();
        ots_spine();
        ots_towers();
        ots_bearings();
        ots_cam_springs();
        ots_bolts();
        ots_switches();
        ots_pico();
    }
}

module exploded_assembly() {
    color([0.15, 0.39, 0.92]) part_base_spacer();
    translate([0,  34, 0]) color([0.06, 0.65, 0.91]) part_cam_cradle();
    translate([0, -34, 0]) color([0.06, 0.65, 0.91]) rotate([0, 0, 180]) part_cam_cradle();
    translate([0,   0, 52]) color([0.06, 0.73, 0.51]) part_gate();
    translate([0, -56, 0]) color([0.55, 0.36, 0.96]) part_pico_mount();
    color([0.08, 0.72, 0.65]) part_bearing_sleeve();
    translate([0,  34, 0]) color([0.93, 0.28, 0.60]) part_spring_cap_single();
    translate([0, -34, 0]) color([0.93, 0.28, 0.60]) rotate([0, 0, 180]) part_spring_cap_single();

    translate([0,  22, 22]) articulated_rocker_front(0, show_hardware);
    translate([0, -22, 22]) articulated_rocker_rear(0, show_hardware);
    translate([0,   0, 26]) moving_lever_group(0, 42, show_hardware);

    if (show_hardware) {
        translate([0, 0, -28]) ots_simlab();
        translate([0, 0, -18]) ots_tnuts();
        translate([0, 0, -10]) ots_spine();
        ots_towers();
        ots_bearings();
        ots_bolts();
        ots_switches();
        translate([0, -56, 0]) ots_pico();
    }
}

// Dispatch based on part_select
if (part_select == "all")                 full_assembly();
else if (part_select == "exploded")       exploded_assembly();
else if (part_select == "base_spacer")    part_base_spacer();
else if (part_select == "lever_core")     part_lever_core();
else if (part_select == "cam_cradle")     part_cam_cradle();
else if (part_select == "cam_rocker")     part_cam_rocker();
else if (part_select == "gate")           part_gate();
else if (part_select == "collar")         part_collar();
else if (part_select == "knob")           part_knob();
else if (part_select == "pico_mount")     part_pico_mount();
else if (part_select == "bearing_sleeve") part_bearing_sleeve();
else if (part_select == "spring_cap")     part_spring_cap();
else if (part_select == "roller_shim")    part_roller_shim();
// Individual OTS export targets for colored GLB & WebGL simulator:
else if (part_select == "ots_simlab")     ots_simlab();
else if (part_select == "ots_tnuts")      ots_tnuts();
else if (part_select == "ots_spine")      ots_spine();
else if (part_select == "ots_towers")     ots_towers();
else if (part_select == "ots_yoke")       ots_yoke();
else if (part_select == "ots_stick")      ots_stick();
else if (part_select == "ots_bearings")   ots_bearings();
else if (part_select == "ots_cam_roller_front") ots_cam_roller_single();
else if (part_select == "ots_cam_roller_rear")  rotate([0, 0, 180]) ots_cam_roller_single();
else if (part_select == "ots_cam_springs") ots_cam_springs();
else if (part_select == "ots_yoke_bolts") ots_yoke_bolts();
else if (part_select == "ots_bolts")      ots_bolts();
else if (part_select == "ots_switches")   ots_switches();
else if (part_select == "ots_pico")       ots_pico();
else if (part_select == "hardware") {
    ots_simlab(); ots_tnuts(); ots_spine(); ots_towers(); ots_yoke();
    ots_stick(); ots_bearings(); ots_cam_roller_single();
    rotate([0, 0, 180]) ots_cam_roller_single();
    ots_cam_springs(); ots_yoke_bolts(); ots_bolts(); ots_switches(); ots_pico();
}
