// ============================================================================
// DIY Sequential Sim Shifter v3 — Sleek Open-Frame 25-Series Edition
// (DIY Sim Studio–Inspired, Zero Metal Machining, Sim-Lab GT1 Top-Mount)
// ============================================================================
// Built around stock McMaster 25-Series (25 mm pitch, 4 mm thick, M6) plates
// on a 40 mm M8 spine so ALL lever, pivot, and spring loads stay in metal,
// while keeping the entire body ONLY 42 mm wide (1.0 mm/side over the 40 mm
// Sim-Lab GT1 arm) and 89 mm tall with an exposed forward (+Y) spring rod.
//
// Coordinate System:
//   X: Left (-X) / Right (+X) across the 40mm Sim-Lab arm
//   Y: Rear / Pull-Upshift (-Y)  <--->  Front / Push-Downshift & Reverse (+Y)
//   Z: Top of Sim-Lab 40x80 arm (Z = 0) upward (+Z)
//
// Off-The-Shelf (OTS) Hardware (Zero Machining):
//   - Base Spine:         1x McMaster 5537T951 (156 x 36 x 6 mm, 4x M8 @ 40 mm)
//   - Outer Side Towers:  2x McMaster 4844N125 (75 x 75 x 4 mm 5-hole Tee plates)
//   - Lever Yoke Cheeks:  2x McMaster 4844N132 (75 x 75 x 4 mm 5-hole 90-deg angles)
//   - Spring Anchor:      1x McMaster 5537T937 (40 x 40 x 36 mm, 40-series M8 bracket)
//   - Shift Stick Shaft:  1x McMaster 99055A322 (M10 x 200 mm Class 8.8 rod + nuts)
//   - Pivot Bearings:     2x User 608-2RS (main pivot, 8->6 sleeves) + 2x McMaster 7804K113 (6x13x5mm V-cam roller)
//   - Rod End & Stud:     1x M6 RH SI6T/K rod end + M6x150 mm stud + printed 0.5 mm spacers
//   - Centering Springs:  2x McMaster 1804N119 (12.2 mm OD x 6 mm ID x 51 mm Green)
//   - Kthunk Cam Spring:  1x McMaster 1804N19 Red (or 1804N159 Blue / 1804N115 Green) 12.5x25 mm
//   - Frame Mounting:     4x User M8x16/20 mm SHCS + M8 4040/4080 drop-in T-nuts
//   - Switches & MCU:     3x McMaster 7779K62 + User M3<=30mm + Pi Pico (USB HID)
// ============================================================================

/* [Assembly Selection] */
part_select = "all"; // [all: Full Assembly, exploded: Exploded View, base_spacer: Base Spacer & Switch Carrier, lever_core: Lever Insert & V-Cam Nose, gate: Top Lockout Gate Bridge, collar: Reverse Lockout Collar, knob: Shift Knob, pico_mount: Rear Pico Cradle, spring_bushing: Spring Anchor M6-to-9mm Bushing, bearing_sleeve: 608-2RS 8-to-6mm Bearing Sleeves (2x), rod_spacer: Rod-End & Cam-Roller Centering Washers (4x), cam_cradle: Front V-Cam Spring Cradle, cam_rocker: 7804K113 V-Cam Rocker Arm, hardware: Reference Hardware Only]

/* [Print Tolerances & Quality] */
$fn = 64;
eps = 0.01;
fit_press = 0.12;
fit_slide = 0.25;
fit_loose = 0.40;

/* [Kinematics Preview (for inspection only)] */
// Shift lever angle in degrees (-10 = Upshift, 0 = Neutral, +10 = Downshift, +17 = Reverse)
preview_angle = 0; // [-10:1:17]
// Reverse lockout collar lift in mm (0 = locked, 13 = lifted for Reverse)
preview_collar_lift = 0; // [0:1:14]
// Show OTS McMaster hardware in assembly views
show_hardware = true;

/* [Primary Grid Dimensions (25 mm 25-Series & 40 mm Base)] */
bay_w       = 34.0;          // Inner clear bay between outer 4844N125 plates (X = -17.0..+17.0; fits 608-2RS + 0.5mm retaining lip!)
plate_t     = 4.0;           // 25-series plate thickness (outer width = 42.0 mm, 1.0 mm/side over 40 mm arm)
spine_w     = 36.0;          // 5537T951 width (Z = 0..6)
spine_len   = 156.0;         // 5537T951 length (Y = -58..+98; M8 holes @ -40, 0, +40, +80)
spine_y0    = -58.0;

tower_z0    = 14.0;          // Bottom edge of 4844N125 & 4844N132 (8 mm riser above 5537T951)
spring_z    = 26.5;          // Centerline of SI6TK rod end & M6x150 centering stud
pivot_z     = 76.5;          // Main Pivot (50 mm above spring_z -> exact 2x 25-series pitch!)
stick_y     = 12.5;          // M10 stick centerline (halfway between (0, 76.5) and (+25, 76.5))
yoke_gap    = 10.0;          // Gap between 4844N132 cheeks (fits 9mm SI6TK + 2x 0.5mm printed spacers!)

gate_z0     = 100.0;         // Bottom of Top Lockout Gate Bridge (clears M10 jam nut at -10 deg!)
gate_h      = 8.0;           // Gate thickness (Z = 100..108)

// Switch Geometry (7779K62 / V-156-1C25 mounted inside 34.0 mm bay)
sw_len = 27.8;
sw_h   = 15.9;
sw_w   = 10.3;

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
// PART 1: Slim Base Spacer & Internal Switch/Bearing Carrier (Single Manifold)
// ============================================================================
module part_base_spacer() {
    outer_x = bay_w / 2;     // 16.6 mm

    difference() {
        union() {
            // 1. Tower riser pads under 4844N125 (Z = 6..14 under outer towers, Y = -40..+40)
            for (sx = [-1, 1]) {
                x_pad = sx > 0 ? 10.0 : -(outer_x + plate_t);
                translate([x_pad, -40.0, 6.0])
                    rbox([outer_x + plate_t - 10.0, 80.0, 8.0], r=1.5);
            }
            // Rear inner bridge at Y = -33..-22.5 (Z = 6..11) — leaves Y = -40 open for direct M8x16 on 5537T951!
            translate([-outer_x, -33.0, 6.0])
                rbox([bay_w, 10.5, 5.0], r=1.5);
            // Front inner floor at Y = +30..+47.5 (Z = 6..9.5 = 3.5 mm thick so M8x20 + washer fits!)
            translate([-outer_x, 30.0, 6.0])
                rbox([bay_w, 17.5, 3.5], r=1.2);

            // 2. Rear Switch Tower (Y = -40.0..-22.5):
            //    Lower side legs (X = +-10..+-16.6, Z = 11..79) clear 4844N132 at +17 deg and leave Y=-40 center open!
            for (sx = [-1, 1]) {
                x_rl = sx > 0 ? 10.0 : -outer_x;
                translate([x_rl, -40.0, 11.0])
                    rbox([outer_x - 10.0, 17.5, 68.0], r=1.5);
            }
            //    Upper Rear Switch Block (X = -16.6..+16.6, Y = -40.0..-22.5, Z = 49..79)
            //    Holds Downshift (-X) & Reverse (+X) 7779K62 switches vertically above 4844N132 sweep!
            translate([-outer_x, -40.0, 49.0])
                rbox([bay_w, 17.5, 30.0], r=1.5);

            // 3. Front Upshift Switch Carrier (below 4844N132 +17 deg sweep and above 12.2 mm spring & fender washer!):
            //    Outer support legs at X = +-10..+-16.6, Y = +19..+45.5, Z = 9.5..50.2
            for (sx = [-1, 1]) {
                x_fl = sx > 0 ? 10.0 : -outer_x;
                translate([x_fl, 19.0, 9.5])
                    rbox([outer_x - 10.0, 26.5, 40.7], r=1.5);
            }
            //    Center Upshift Switch Tray (X = -16.6..+16.6, Y = +30.6..+42.0, Z = 33.7..49.4)
            //    Z >= 33.7 clears spring at +17 deg; Z <= 49.4 clears 4844N132 at +17 deg; Y <= 42.0 clears fender washer!
            translate([-outer_x, 30.6, 33.7])
                rbox([bay_w, 11.4, 15.7], r=1.2);

            // 4. Bearing Carrier Arms inside 4844N125 top leg (X = +-10..+-16.6, Y = -23..+13.5, Z = 62.5..89)
            //    Accommodates 22 mm OD 608-2RS bearings cleanly with >= 2.4 mm front/bottom wall!
            for (sx = [-1, 1]) {
                x_b = sx > 0 ? 10.0 : -outer_x;
                translate([x_b, -23.0, 62.5])
                    rbox([outer_x - 10.0, 36.5, 26.5], r=1.5);
            }
        }

        // --- Subtractions ---

        // A. Sim-Lab M8 mounting hole at Y = +40 (3.5 mm floor -> M8x20 + washer = 9..10.5 mm thread reach)
        //    Plus top wrench pass-through (d=14.2) in Upshift tray floor so M8x20 can be tightened before snapping in switch!
        translate([0, 40.0, 6.0 - eps])
            cylinder(d=8.5, h=4.0 + 2*eps);
        translate([0, 40.0, 33.3])
            cylinder(d=14.2, h=4.0);

        // B. 608-2RS Bearing Pockets (8 x 22 x 7 mm at X = +-9.5..+-16.5, Y = 0, Z = 76.5)
        //    Leaves 0.5 mm outer retaining lip (X = +-16.5..+-17.0) with Ø13 mm inner-race bore so 4844N125 never rubs!
        //    Plus front-top corner relief (Y = +8.5..+14.0, Z = 87.5..89.5) so M10 nut boss clears at +17 deg!
        for (sx = [-1, 1]) {
            translate([sx * 12.95, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=22.0 + fit_press, h=7.1, center=true);
            translate([sx * 16.5, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=13.0, h=2.0, center=true);
        }
        translate([-outer_x - eps, 8.5, 87.5])
            cube([bay_w + 2*eps, 5.5, 2.0]);

        // C. Outboard M6 tie-bolt holes & inner hex nut pockets at (-25, 26.5) and (+25, 26.5)
        for (yy = [-25.0, 25.0]) {
            translate([0, yy, spring_z])
                teardrop_x(d=6.4, h=bay_w + 4);
            for (sx = [-1, 1]) {
                translate([sx * 12.3, yy, spring_z])
                    rotate([0, 90, 0])
                    cylinder(d=11.4, h=4.2, center=true, $fn=6);
            }
        }

        // D. Rear Downshift (-X) & Reverse (+X) Switch Pockets (vertical, rollers facing +Y)
        //    At X = +-1.4..+-11.7 (body 10.3x15.9x27.8) so 3.5 mm outer counterbores leave 1.7 mm solid wall!
        for (sx = [-1, 1]) {
            x_sw = sx > 0 ? 1.3 : -11.8;
            translate([x_sw, -40.0 - eps, 49.8])
                cube([10.5, 16.5, 28.2]);
        }
        // M3 mounting holes through rear switch block (X = -17.0..+17.0) with 3.5 mm outer counterbores
        // so user's M3 x 30 mm hardware + M3 hex nut spans the block flush inside 27 mm!
        for (sw_h = [[-36.7, 52.8], [-26.4, 75.0]]) {
            translate([0, sw_h[0], sw_h[1]])
                teardrop_x(d=3.3, h=bay_w + 4);
            translate([-outer_x - eps, sw_h[0], sw_h[1]])
                rotate([0, 90, 0])
                cylinder(d=6.2, h=3.6);
            translate([outer_x - 3.5, sw_h[0], sw_h[1]])
                rotate([0, 90, 0])
                cylinder(d=6.6, h=3.6 + eps, $fn=6);
        }

        // E. Front Upshift Switch Pocket (horizontal across X: 28.2mm X x 10.6mm Y x 16.4mm Z)
        //    Switch sits at Y = +30.8..+41.1, Z = 33.9..49.8 (clears spring below and 4844N132 at +17 deg above!)
        translate([-14.1, 30.6, 33.9])
            cube([28.2, 10.8, 16.4]);
        // M3 holes along Y through front bridge for Upshift switch (X = +-11.1, Z = 36.7 & 47.0) -> M3 x 16 mm!
        for (uh = [[-11.1, 36.7], [11.1, 47.0]]) {
            translate([uh[0], 39.0, uh[1]])
                teardrop_y(d=3.3, h=18.0);
        }
    }
}

// ============================================================================
// PART 2: Lever Core Insert & Anti-Overtravel Switch Cam Block
// ============================================================================
module part_lever_core() {
    // Fits snugly in the 10.0 mm gap (X = -5.0..+5.0) between the two 4844N132 cheeks,
    // locking the M10 stick at Y = +12.5, capturing an M10 jam nut on top (Z = 91.6),
    // and providing anti-overtravel switch cams on the rear (-Y) & front (+Y)!
    difference() {
        union() {
            // 1a. Lower clamping web around M10 stick (X = -4.9..+4.9, Y = -13.0..+21.5, Z = 34..64.0)
            //     Trimmed Y = -13.0..+21.5 so it clears Rear Switch Block at +17 deg and Upshift Switch at -10 deg!
            translate([-4.9, -13.0, 34.0])
                rbox([9.8, 34.5, 30.0], r=1.5);
            // 1b. Upper clamping web carrying (+25, 76.5) bolt (X = -4.9..+4.9, Y = -13.0..+28.5, Z = 63..90.8)
            translate([-4.9, -13.0, 63.0])
                rbox([9.8, 41.5, 27.8], r=1.5);

            // 2. Top M10 nut boss sitting ABOVE Bearing Carrier Arms (Z = 91.3..97.2, d=23.6) with d=18.8 neck
            translate([0, stick_y, 89.0])
                cylinder(d=18.8, h=2.5);
            translate([0, stick_y, 91.3])
                cylinder(d=23.6, h=5.9);

            // 3. Rear (-Y) Switch Cam Wings at Z = 51..59 (aligned with X = +-6.55 switch rollers!)
            //    Left (-X = -9.2..-3.9) = Downshift cam (engages roller at +8..+17 deg, clears -22.5 block!)
            //    Right (+X = +3.9..+9.2) = Reverse cam (engages roller ONLY at +15..+17 deg!)
            translate([-9.2, -14.6, 51.0])
                rbox([5.3, 2.2, 8.0], r=0.6);
            translate([ 3.9, -12.0, 51.0])
                rbox([5.3, 1.5, 8.0], r=0.5);

            // 4. Front (+Y) Upshift Cam Nub (Y = +19.5..+23.3, X = -4.8..+4.8, Z = 35..43)
            //    At -10 deg Upshift, swings to Y = +29.7 (crisp roller actuation, 1.1 mm clear of switch body!)
            translate([-4.8, 19.5, 35.0])
                rbox([9.6, 3.8, 8.0], r=1.2);

            // 5. Forward (+Y) 2x 7804K113 "Kthunk" V-Cam Nose (X = -4.9..+4.9, pinned at (+50, 76.5))
            //    Exact non-bridging V-cam envelope for R=6.5 mm (13 mm OD) 7804K113 roller:
            //    center notch R=68.98 @ Z=76.5 -> +-5.2 deg peaks R=70.37 -> outer drop R=68.20 @ +-9.2 deg
            rotate([90, 0, 90])
            linear_extrude(height=9.8, center=true)
            polygon([
                [26.0, 64.0], [64.02, 58.143], [64.371, 58.648], [64.717, 59.159],
                [65.06, 59.674], [65.398, 60.194], [65.732, 60.719], [66.062, 61.248],
                [66.388, 61.782], [66.71, 62.32], [66.831, 62.903], [66.947, 63.487],
                [67.058, 64.072], [67.164, 64.657], [67.265, 65.244], [67.313, 65.537],
                [67.379, 65.828], [67.502, 66.11], [67.683, 66.385], [67.911, 66.653],
                [68.143, 66.923], [68.374, 67.195], [68.603, 67.468], [68.832, 67.743],
                [69.06, 68.021], [69.286, 68.299], [69.511, 68.58], [69.735, 68.863],
                [69.958, 69.147], [70.151, 69.436], [70.282, 69.733], [70.352, 70.036],
                [70.373, 70.343], [70.366, 70.653], [70.331, 70.965], [70.27, 71.278],
                [70.195, 71.591], [70.12, 71.904], [70.042, 72.216], [69.964, 72.527],
                [69.884, 72.838], [69.803, 73.147], [69.72, 73.456], [69.581, 73.766],
                [69.448, 74.075], [69.334, 74.382], [69.237, 74.687], [69.157, 74.991],
                [69.093, 75.294], [69.043, 75.596], [69.008, 75.898], [68.987, 76.199],
                [68.98, 76.5], [68.987, 76.801], [69.008, 77.102], [69.043, 77.404],
                [69.093, 77.706], [69.157, 78.009], [69.237, 78.313], [69.334, 78.618],
                [69.448, 78.925], [69.581, 79.234], [69.72, 79.544], [69.803, 79.853],
                [69.884, 80.162], [69.964, 80.473], [70.042, 80.784], [70.12, 81.096],
                [70.195, 81.409], [70.27, 81.722], [70.331, 82.035], [70.366, 82.347],
                [70.373, 82.657], [70.352, 82.964], [70.282, 83.267], [70.151, 83.564],
                [69.958, 83.853], [69.735, 84.137], [69.511, 84.42], [69.286, 84.701],
                [69.06, 84.979], [68.832, 85.257], [68.603, 85.532], [68.374, 85.805],
                [68.143, 86.077], [67.911, 86.347], [67.683, 86.615], [67.502, 86.89],
                [67.379, 87.172], [67.313, 87.463], [67.265, 87.756], [67.164, 88.343],
                [67.058, 88.928], [66.947, 89.513], [66.831, 90.097], [66.71, 90.68],
                [66.388, 91.218], [66.062, 91.752], [65.732, 92.281], [65.398, 92.806],
                [65.06, 93.326], [64.717, 93.841], [64.371, 94.352], [64.02, 94.857],
                [63.666, 95.359], [63.307, 95.855], [63.136, 96.407], [62.96, 96.957],
                [26.0, 89.0]
            ]);
        }

        // A. M10 x 1.5 Stick Bore (ø9.4 mm self-tap inside web + ø10.4 clear at top) + top M10 jam nut
        translate([0, stick_y, 34.0 - eps])
            cylinder(d=9.4, h=57.5);
        translate([0, stick_y, 91.2])
            cylinder(d=10.4, h=6.2);
        translate([0, stick_y, 91.6])
            cylinder(d=19.6, h=6.0, $fn=6);

        // B. M6 Clamp Bolt Holes on 4844N132 grid: (0, 76.5), (+25, 76.5), (+50, 76.5), (0, 51.5)
        for (hb = [[0.0, pivot_z], [25.0, pivot_z], [50.0, pivot_z], [0.0, 51.5]]) {
            translate([0, hb[0], hb[1]])
                teardrop_x(d=6.3, h=22.0);
        }

        // C. Clear 4844N132 plates (X = -9.25..-4.95 and +4.95..+9.25) inside Z = 14..89.15
        for (sx = [-1, 1]) {
            x_pl = sx > 0 ? 4.95 : -9.25;
            translate([x_pl, -13.0, 14.0])
                cube([4.30, 80.0, 75.15]);
        }
    }
}

// ============================================================================
// PART 3: Top Reverse Lockout Gate Bridge (Clips over 4844N125 at Z = 100..108)
// ============================================================================
module part_gate() {
    outer_x = bay_w/2 + plate_t; // 21.0 mm (outer face of 4844N125)

    difference() {
        union() {
            // 1. Sleek horizontal gate bridge (X = -21..+21, Y = -14..+41, Z = 100..108)
            translate([-outer_x, -14.0, gate_z0])
                rbox([outer_x * 2, 55.0, gate_h], r=3.0);

            // 2. Outer mounting ears clamping 4844N125 at (0, 76.5) -> 49.0 mm span (fits M6 x 55!)
            for (sx = [-1, 1]) {
                x_ear = sx > 0 ? outer_x : -outer_x - 3.5;
                translate([x_ear, -16.0, 68.0])
                    rbox([3.5, 32.0, gate_z0 + gate_h - 68.0], r=1.5);
                // Front & rear anti-rotation saddle lugs hugging 4844N125 edges (Y = +-12.5)
                x_lug = sx > 0 ? outer_x - 4.0 : -outer_x;
                translate([x_lug, -16.5, 79.0])
                    rbox([4.0, 4.0, gate_z0 - 79.0 + eps], r=1.0);
                translate([x_lug,  12.5, 79.0])
                    rbox([4.0, 4.0, gate_z0 - 79.0 + eps], r=1.0);
            }
        }

        // A. Through-slot for M10 stick (X = -5.4..+5.4) from Upshift (+5) to Reverse (+23)
        translate([-5.4, 2.0, gate_z0 - eps])
            rbox([10.8, 28.0, gate_h + 2*eps], r=3.5);

        // B. Lower lockout collar slot (Z = 100..103.5): capsule r=11.5 ONLY to Y = +28.8 mm!
        //    At +10 deg Downshift, ø22mm collar front edge is at Y = +28.5 mm -> clears +10 deg and locks at +11 deg!
        translate([-11.5, -4.5, gate_z0 - eps])
            rbox([23.0, 33.3, 3.6], r=11.49);

        // C. Upper lifted collar clearance (Z = 103.5..108+eps): opens to Y = +37.5 mm for +17 deg Reverse!
        translate([-11.8, -4.5, gate_z0 + 3.5])
            rbox([23.6, 42.0, 4.6], r=11.79);

        // D. M6 clamping hole through outer ears at Main Pivot (0, 76.5)
        translate([0, 0, pivot_z])
            teardrop_x(d=6.4, h=outer_x * 2 + 12);
    }
}

// ============================================================================
// PART 4: Sleek Round Reverse Lockout Collar (Slides along M10 stick)
// ============================================================================
module part_collar() {
    difference() {
        union() {
            // Lower lockout skirt (ø22 mm, Z = 100.5..113.0)
            translate([0, stick_y, 100.5])
                cylinder(d=22.0, h=12.5);
            // Mid grip barrel (ø24 mm, Z = 113..131)
            translate([0, stick_y, 113.0])
                cylinder(d=24.0, h=18.0);
            // Two-finger pull flange (ø32 mm, Z = 127..132)
            translate([0, stick_y, 127.0])
                cylinder(d=32.0, h=5.0);
        }

        // Central M10 sliding bore (ø10.5 mm)
        translate([0, stick_y, 100.5 - eps])
            cylinder(d=10.5, h=32.0);

        // Internal return-spring pocket (ø14.5 mm, Z = 119..132) for 9657K691 spring
        translate([0, stick_y, 119.0])
            cylinder(d=14.5, h=13.5);
    }
}

// ============================================================================
// PART 5: Sleek Cylindrical Shift Knob (Fits stock M10 x 200 mm rod, Z = 146..238)
// ============================================================================
module part_knob() {
    difference() {
        union() {
            // Lower spring-cap neck (ø24 mm, Z = 146..162; leaves 14mm travel above collar Z = 132)
            translate([0, stick_y, 146.0])
                cylinder(d=24.0, h=16.0);
            // Tapered transition (Z = 160..174)
            translate([0, stick_y, 160.0])
                cylinder(d1=24.0, d2=34.0, h=14.0);
            // Main sequential barrel + domed top (ø34 mm, Z = 174..238 -> fits 200mm rod uncut!)
            translate([0, stick_y, 174.0])
                cylinder(d=34.0, h=47.0);
            translate([0, stick_y, 221.0])
                sphere(d=34.0);
        }

        // M10 rod bore (Z = 146..235) + rear-entry captive M10 hex nut slot at Z = 160
        translate([0, stick_y, 146.0 - eps])
            cylinder(d=10.3, h=89.0);
        translate([0, stick_y, 160.0])
            cylinder(d=19.6, h=8.5, $fn=6);
        translate([-8.8, stick_y - 16.0, 160.0])
            cube([17.6, 16.0, 8.5]);

        // Upper return-spring recess (ø14.5 mm, Z = 146..154 -> 27mm total compressed pocket!)
        translate([0, stick_y, 146.0 - eps])
            cylinder(d=14.5, h=8.2);
    }
}

// ============================================================================
// PART 6: Compact Rear Raspberry Pi Pico Cradle (Outside 4844N125 at rear)
// ============================================================================
module part_pico_mount() {
    outer_x_p = bay_w/2 + plate_t; // 21.0 mm

    difference() {
        union() {
            // Upright back shell (X = -15..+15, Y = -59..-41, Z = 15.0..72.0)
            // Z_min = 15.0 clears the Y=-40 Sim-Lab M8x16 SHCS head (Z = 6..14.0)!
            translate([-15.0, -59.0, 15.0])
                rbox([30.0, 18.0, 57.0], r=2.0);
            // Outboard clamp ears hugging OUTSIDE 4844N125 (X = +-21.2..+-25.2) to (-25, 26.5) bolt!
            for (sx = [-1, 1]) {
                x_e = sx > 0 ? (outer_x_p + 0.2) : -(outer_x_p + 4.2);
                translate([x_e, -45.5, 18.5])
                    rbox([4.0, 27.5, 16.0], r=1.5);
                // Step bridges linking shell (X=+-15) to outboard ears behind base_spacer (Y = -45.5..-40.2)
                x_br = sx > 0 ? 14.0 : -(outer_x_p + 4.2);
                translate([x_br, -45.5, 18.5])
                    rbox([outer_x_p + 4.2 - 14.0, 5.3, 16.0], r=1.2);
            }
        }

        // Hollow pocket for Pi Pico (51 x 21 mm upright in X-Z, X = -11.5..+11.5, Z = 17.0..72.0+eps)
        // Top-facing Micro-USB exit cleanly clears 5537T951 base spine!
        translate([-11.5, -55.0, 17.0])
            cube([23.0, 15.0, 55.5]);

        // M6 cross-bolt holes through outboard ears at (-25, 26.5)
        for (sx = [-1, 1]) {
            translate([sx * (outer_x_p + 2.2), -25.0, spring_z])
                teardrop_x(d=6.4, h=8.0);
        }
    }

    // 4x M2 standoffs for Pi Pico (47 x 11.4 mm pitch, X = +-5.7, Z = 43.5 +- 23.5 -> 20.0 & 67.0)
    difference() {
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -55.0, 43.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=4.6, h=3.5);
        }
        for (sx = [-1, 1], sz = [-1, 1]) {
            translate([sx * 5.7, -55.0 - eps, 43.5 + sz * 23.5])
                rotate([-90, 0, 0])
                cylinder(d=1.8, h=3.8);
        }
    }
}

// ============================================================================
// PART 7: Flanged Centering Bushing for 5537T937 (Ø9.0 -> Ø6.3 mm @ Z=26.5)
// ============================================================================
module part_spring_bushing() {
    // 5537T937's vertical M8 hole sits at Y = +94..+100, Z = 26.0 (0.5 mm below spring_z = 26.5).
    // This slip-in bushing aligns the M6 rod at Z = 26.5 and seats the rear 1804N119 die spring!
    difference() {
        union() {
            // Rear thrust flange (Y = +92.5..+94.0)
            translate([0, 92.5, spring_z])
                rotate([-90, 0, 0])
                cylinder(d=16.0, h=1.5);
            // Barrel centered on 5537T937's Ø9.0 mm bore at Z = 26.0 (Y = +94.0..+100.0)
            translate([0, 94.0, 26.0])
                rotate([-90, 0, 0])
                cylinder(d=8.85, h=6.0);
        }
        // Eccentric Ø6.3 mm M6 rod bore centered at Z = spring_z (26.5 mm)
        translate([0, 92.5 - eps, spring_z])
            rotate([-90, 0, 0])
            cylinder(d=6.3, h=7.5 + 2*eps);
    }
}

// ============================================================================
// PART 8: Flanged 8->6 mm Bearing Sleeves (3x) for User 608-2RS Bearings
// ============================================================================
module part_bearing_sleeve_main() {
    // 2x Main pivot sleeves: adapts 608-2RS (8 x 22 x 7 mm @ X = +-9.5..+-16.5) to M6 pivot bolt
    // and spaces 4844N132 cleanly off the 608-2RS inner race (ø11.8 mm flange @ +-9.02..+-9.48).
    for (sx = [-1, 1]) {
        difference() {
            union() {
                translate([sx * 9.25, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=11.8, h=0.46, center=true);
                translate([sx * 12.75, 0, pivot_z])
                    rotate([0, 90, 0])
                    cylinder(d=7.94, h=7.40, center=true);
            }
            translate([sx * 12.75, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=6.25, h=8.0, center=true);
        }
    }
}

module part_bearing_sleeve() {
    part_bearing_sleeve_main();
}

// ============================================================================
// PART 9: 0.5 mm Rod-End Centering Washers (2x) + 7804K113 Inner-Race Shims (2x)
// ============================================================================
module part_cam_shims() {
    // 2x 0.28 mm inner-race thrust shims centering 2x 7804K113 (X=-5..+5) inside cam_rocker (X=+-5.30)
    for (sx = [-1, 1]) {
        translate([sx * 5.15, 75.5, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=8.5, h=0.28, center=true);
                cylinder(d=6.25, h=1.0, center=true);
            }
    }
}

module part_rod_spacer(cam_shims=false) {
    // Centers 9.0 mm wide SI6T/K rod-end ball (X = -4.5..+4.5) in 10.0 mm yoke gap (X = +-5.0).
    for (sx = [-1, 1]) {
        translate([sx * 4.75, 0, spring_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=11.5, h=0.46, center=true);
                cylinder(d=6.25, h=1.0, center=true);
            }
    }
    if (cam_shims) part_cam_shims();
}

// ============================================================================
// PART 10: Front "Kthunk" V-Cam Spring Cradle (Saddles 5537T937 + (+25, 26.5))
// ============================================================================
module part_cam_cradle() {
    outer_x_c = bay_w/2 + plate_t; // 21.0 mm (keeps main body inside 42.0 mm!)
    yp = 80.5;
    zp = 53.0;

    difference() {
        union() {
            // 1. Outboard tie-bolt ears clamping 4844N125 at (+25, 26.5) with M6x20 SHCS
            //    + tapered tension rails stepping back into X = +-18.15..+-21.0 ahead of Y = +37.5
            for (sx = [-1, 1]) {
                x_ear = sx > 0 ? (outer_x_c + 0.2) : -(outer_x_c + 3.7);
                x_rail = sx > 0 ? 18.15 : -outer_x_c;
                w_rail = outer_x_c - 18.15; // 2.85 mm side cheek outside 5537T937 (X=+-18)

                // Bolt ear at (+25, 26.5)
                translate([x_ear, 18.5, 18.5])
                    rbox([3.5, 21.0, 16.0], r=1.4);

                // Smooth lateral step from outboard ear (Y=37.8..39.8) to side rail (Y=44..47)
                hull() {
                    translate([x_ear, 37.8, 18.5])
                        cube([3.5, 2.0, 16.0]);
                    translate([x_rail, 44.0, 18.5])
                        cube([w_rail, 3.0, 16.0]);
                }

                // Side tension rail along base_spacer & 5537T937 (Y = +44..+104, Z = 14..46.5)
                translate([x_rail, 44.0, 14.0])
                    rbox([w_rail, 60.0, 32.5], r=0.9);

                // Lower pivot cheek wall (Z = 46..61.5, Y = 72.5..120.5)
                x_side = sx > 0 ? 14.5 : -outer_x_c;
                translate([x_side, 72.5, 46.0])
                    rbox([outer_x_c - 14.5, 48.0, 15.5], r=1.4);

                // Stepped inner pivot boss reaching X = +-9.10 around rocker hub (Yp=80.5, Zp=53.0)
                x_boss = sx > 0 ? 9.10 : -15.0;
                translate([x_boss, yp, zp])
                    rotate([0, 90, 0])
                    cylinder(d=14.0, h=5.9);

                // Upper side wall behind roller bolt (Z = 60..89, Y = 87.5..120.5 -> open view!)
                translate([x_side, 87.5, 60.0])
                    rbox([outer_x_c - 14.5, 33.0, 29.0], r=1.4);
            }

            // 2. Rear saddle tie resting on top of 5537T937 (Z = 46.0..49.5)
            //    Leaves Y < 90.0 open in center so V-cam lower nose swings down cleanly at +14..+17 deg!
            translate([-outer_x_c, 90.0, 46.0])
                rbox([outer_x_c * 2, 30.5, 3.5], r=1.0);

            // 3. Anti-pullout saddle lips capturing 5537T937's Y = 94..100 vertical plate
            //    Inner gusset pocket lug (Z = 37..46.2 clears ø18 mm washer Z_max = 35.5!)
            translate([-9.0, 89.5, 37.0])
                rbox([18.0, 4.4, 9.2], r=0.8);
            //    Rear lip behind Y = 100.0 (upper cross-bar + side ears clearing centering spring)
            translate([-outer_x_c, 100.1, 37.5])
                rbox([outer_x_c * 2, 3.9, 8.7], r=0.8);
            for (sx = [-1, 1]) {
                x_rl = sx > 0 ? 10.5 : -outer_x_c;
                translate([x_rl, 100.1, 20.0])
                    rbox([outer_x_c - 10.5, 3.9, 26.2], r=0.8);
            }

            // 4. Rear Die-Spring Backstop Wall (Y = +111.5..+120.5, Z = 46.0..89.0)
            translate([-outer_x_c, 111.5, 46.0])
                rbox([outer_x_c * 2, 9.0, 43.0], r=1.5);
        }

        // A. Outboard M6 tie-bolt holes at (+25, 26.5)
        for (sx = [-1, 1]) {
            translate([sx * (outer_x_c + 1.95), 25.0, spring_z])
                teardrop_x(d=6.4, h=8.0);
        }

        // B. Rocker pivot M6 bore at (80.5, 53.0) + 4.0 mm outer counterbores (fits M6x40 flush!)
        translate([0, yp, zp])
            teardrop_x(d=6.3, h=outer_x_c * 2 + 4.0);
        for (sx = [-1, 1]) {
            translate([sx * (outer_x_c - 4.0), yp, zp])
                rotate([0, sx > 0 ? 90 : -90, 0])
                cylinder(d=11.6, h=5.0);
        }

        // C. Preload M6 adjuster bolt hole & top-drop captive M6 hex nut slot (Z = 76.5)
        translate([0, 116.0, pivot_z])
            teardrop_y(d=6.4, h=14.0);
        // Captive M6 nut slot (10.3 mm across flats in X, 5.3 mm Y thickness, leaves 2.6 mm rear backing!)
        translate([-5.15, 112.6, pivot_z - 5.6])
            cube([10.3, 5.3, 20.0]);
        // 1.0 mm front spring-centering counterbore (d=13.4 mm)
        translate([0, 111.4, pivot_z])
            rotate([-90, 0, 0])
            cylinder(d=13.4, h=1.2);
    }
}

// ============================================================================
// PART 11: Pivoted 2x 7804K113 V-Cam Rocker Arm (6x13x5mm + 1804N19)
// ============================================================================
module part_cam_rocker() {
    yp = 80.5;
    zp = 53.0;
    rcy = 75.5;
    rcz = 76.5;

    difference() {
        union() {
            // 1. Continuous lower pivot barrel (X = -8.8..+8.8, ø13.0 mm)
            translate([0, yp, zp])
                rotate([0, 90, 0])
                cylinder(d=13.0, h=17.6, center=true);

            // 2. Left & right fork cheeks (X = -8.8..-5.3 and +5.3..+8.8 -> 10.60 mm bearing bay)
            //    Straddles 9.8 mm V-cam nose + 2x 7804K113 (10.0 mm) + 2x 0.28 mm inner-race shims!
            //    Front roller boss ø10.8 mm (R=5.4 < 6.5 roller) clears 4844N132 by >= 5.7 mm!
            for (sx = [-1, 1]) {
                x_c = sx * 7.05;
                hull() {
                    translate([x_c, yp, zp])
                        rotate([0, 90, 0])
                        cylinder(d=12.6, h=3.50, center=true);
                    translate([x_c, rcy, rcz])
                        rotate([0, 90, 0])
                        cylinder(d=10.8, h=3.50, center=true);
                    translate([x_c, 85.0, rcz])
                        rotate([0, 90, 0])
                        cylinder(d=10.8, h=3.50, center=true);
                }
            }

            // 3. Rear spring bridge (X = -8.8..+8.8, Y = 85.0..88.4 -> 3.0 mm clear behind ø13 mm roller!)
            translate([-8.8, 85.0, pivot_z - 8.0])
                rbox([17.6, 3.4, 16.0], r=1.1);

            // 4. Integral ø5.95 x 8.0 mm spring centering post inside 1804N19 (ID = 6.3 mm)
            translate([0, 88.35, pivot_z])
                rotate([-90, 0, 0])
                cylinder(d=5.95, h=8.05);
            translate([0, 96.35, pivot_z])
                rotate([-90, 0, 0])
                cylinder(d1=5.95, d2=4.2, h=1.2);
        }

        // A. Pivot axle bore (80.5, 53.0)
        translate([0, yp, zp])
            teardrop_x(d=6.3, h=20.0);

        // B. 2x 7804K113 roller axle bore (75.5, 76.5)
        translate([0, rcy, rcz])
            teardrop_x(d=6.3, h=20.0);
    }
}

// ============================================================================
// OFF-THE-SHELF (OTS) HARDWARE (McMaster-Carr & User Extrusion/M3 Hardware)
// ============================================================================

module ots_simlab() {
    color([0.25, 0.27, 0.30, 0.45])
    difference() {
        translate([-20, -90, -80]) cube([40, 250, 80]);
        translate([-4.1, -91, -12]) cube([8.2, 252, 13]);
    }
}

module ots_4305() {
    // 1x McMaster 5537T951: 156 x 36 x 6.0 mm, 4x ø8.4mm holes @ 40mm pitch (Y = -40, 0, +40, +80)
    color([0.78, 0.81, 0.85, 0.95])
    difference() {
        translate([-spine_w/2, spine_y0, 0])
            cube([spine_w, spine_len, 6.0]);
        for (yy = [-40.0, 0.0, 40.0, 80.0])
            translate([0, yy, -eps]) cylinder(d=8.4, h=6.0 + 2*eps);
    }
}

module ots_25_4140() {
    // 2x McMaster 4844N125: 75 x 75 x 4.0 mm 5-hole Flush Tee Plates (Outer Side Towers!)
    // X = -20..-16 and +16..+20, Y = -37.5..+37.5, Z = 14..89
    color([0.82, 0.85, 0.89, 0.95])
    for (sx = [-1, 1]) {
        x0 = sx > 0 ? (bay_w/2) : (-bay_w/2 - plate_t);
        translate([x0, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=plate_t)
        difference() {
            union() {
                translate([-39.0, -37.5]) square([25.0, 75.0]);
                translate([-89.0, -12.5]) square([75.0, 25.0]);
            }
            for (yy = [-25.0, 0.0, 25.0])
                translate([-spring_z, yy]) circle(d=6.3);
            translate([-51.5, 0.0]) circle(d=6.3);
            translate([-pivot_z, 0.0]) circle(d=6.3);
        }
    }
}

module ots_25_4150() {
    // 2x McMaster 4844N132: 75 x 75 x 4.0 mm 5-hole 90-deg Angle Plates (Moving Lever Yoke!)
    // X = -9.2..-5.2 and +5.2..+9.2; vertical leg Z = 14..89; top leg Y = -12.5..+62.5, Z = 64..89
    color([0.70, 0.75, 0.82, 0.98])
    for (sx = [-1, 1]) {
        x0 = sx > 0 ? (yoke_gap/2) : (-yoke_gap/2 - plate_t);
        translate([x0, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=plate_t)
        difference() {
            union() {
                translate([-89.0, -12.5]) square([75.0, 25.0]);
                translate([-89.0, -12.5]) square([25.0, 75.0]);
            }
            translate([-spring_z, 0.0]) circle(d=6.3);
            translate([-51.5, 0.0]) circle(d=6.3);
            translate([-pivot_z, 0.0]) circle(d=6.3);
            translate([-pivot_z, 25.0]) circle(d=6.3);
            translate([-pivot_z, 50.0]) circle(d=6.3);
        }
    }
}

module ots_25_4132() {
    // 1x McMaster 5537T937: 40 x 40 x 36 mm 40-series M8 corner bracket (Spring Anchor at Y = +60..+100)
    // Sits DIRECTLY on 5537T951 at Z = 6..46 -> vertical hole centers at Z = 26.0 (18.82 mm clear inner gap!)
    color([0.78, 0.82, 0.87, 0.95])
    difference() {
        union() {
            translate([-18.0, 60.0, 6.0]) cube([36.0, 40.0, 6.0]);
            translate([-18.0, 94.0, 6.0]) cube([36.0, 6.0, 40.0]);
            for (sx = [-1, 1]) {
                x_g = sx > 0 ? 9.41 : -18.0;
                translate([x_g, 0, 0])
                rotate([0, 90, 0])
                linear_extrude(height=8.59)
                polygon([[-12.0, 60.0], [-12.0, 94.0], [-46.0, 94.0]]);
            }
        }
        translate([0, 80.0, 5.0]) cylinder(d=9.0, h=8.0);
        translate([0, 93.0, 26.0]) rotate([-90, 0, 0]) cylinder(d=9.0, h=8.0);
    }
}

module ots_stick() {
    // 1x McMaster 99055A322: M10 x 200 mm Class 8.8 threaded shaft at Y = +12.5, Z = 34..234 (uncut!)
    color([0.85, 0.87, 0.90, 0.98])
    translate([0, stick_y, 34.0])
        cylinder(d=10.0, h=200.0);
}

module ots_rod_end() {
    // McMaster 59935K52 M6 RH spherical rod end (9mm ball, 19mm OD, 30mm ctr lg) + 93675A520 M6x150 mm stud
    color([0.85, 0.87, 0.90, 0.98]) {
        rotate([0, 90, 0])
        difference() {
            cylinder(d=12.7, h=9.0, center=true);
            cylinder(d=6.0, h=11.0, center=true);
        }
        rotate([0, 90, 0]) cylinder(d=19.0, h=6.75, center=true);
        translate([0, 18.0, 0]) rotate([-90, 0, 0]) cylinder(d=10.0, h=15.0, center=true);
    }
    color([0.42, 0.45, 0.50, 0.98]) {
        // M6 x 150 mm stud threaded 14 mm into rod end -> Y = +16..+166
        translate([0, 16.0, 0]) rotate([-90, 0, 0]) cylinder(d=6.0, h=150.0);
        // Rear jam nut + 95211A160 fender washer (spring seat at Y = +44.5)
        translate([0, 38.0, 0]) rotate([-90, 0, 0]) cylinder(d=11.5, h=5.0, $fn=6);
        translate([0, 43.0, 0]) rotate([-90, 0, 0]) cylinder(d=18.0, h=1.5);
        // Front preload washer + locknut (Y = +150; moves with stud!)
        translate([0, 150.0, 0]) rotate([-90, 0, 0]) cylinder(d=18.0, h=1.5);
        translate([0, 151.5, 0]) rotate([-90, 0, 0]) cylinder(d=11.5, h=6.0, $fn=6);
    }
}

module ots_bearings() {
    // 2x User 608-2RS (8 x 22 x 7 mm) ball bearings at X = +-13.0, Y = 0, Z = 76.5
    color([0.55, 0.58, 0.62, 0.95])
    for (sx = [-1, 1]) {
        translate([sx * 13.0, 0, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=22.0, h=7.0, center=true);
                cylinder(d=8.0, h=8.0, center=true);
            }
    }
}

module ots_cam_roller() {
    // 2x McMaster 7804K113 (6 x 13 x 5 mm) V-cam rollers at (+-2.50, 75.5, 76.5) + M6 axle bolt & locknut
    color([0.55, 0.58, 0.62, 0.95])
    for (sx = [-1, 1]) {
        translate([sx * 2.50, 75.5, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=13.0, h=5.0, center=true);
                cylinder(d=6.0, h=6.0, center=true);
            }
    }
    color([0.35, 0.38, 0.42, 0.95])
    translate([0, 75.5, pivot_z]) {
        translate([-8.8, 0, 0]) rotate([0, 90, 0]) cylinder(d=6.0, h=25.0);
        translate([-14.3, 0, 0]) rotate([0, 90, 0]) cylinder(d=10.0, h=5.5);
        translate([8.8, 0, 0]) rotate([0, 90, 0]) cylinder(d=11.4, h=5.5, $fn=6);
    }
}

module ots_cam_spring(spr_len=19.62) {
    // 1x McMaster 1804N19 Red Heavy-Duty Die Spring (12.5 mm OD x 6.3 mm ID x 25 mm free)
    color([0.82, 0.16, 0.16, 0.95])
    translate([0, 108.0 - spr_len/2, pivot_z])
        rotate([90, 0, 0])
        difference() {
            cylinder(d=12.5, h=spr_len, center=true);
            cylinder(d=6.3, h=spr_len + 2, center=true);
        }
}

module ots_cam_preload_hw() {
    // Fixed M6x20 preload adjuster bolt, captive hex nut (Y=115.2), jam nut & washer seat (Y=108.0)
    color([0.35, 0.38, 0.42, 0.95]) {
        translate([0, 108.0, pivot_z]) rotate([-90, 0, 0]) cylinder(d=12.0, h=1.5);
        translate([0, 109.5, pivot_z]) rotate([-90, 0, 0]) cylinder(d=6.0, h=20.0);
        translate([0, 129.5, pivot_z]) rotate([-90, 0, 0]) cylinder(d=10.0, h=5.5);
        translate([0, 112.7, pivot_z]) rotate([-90, 0, 0]) cylinder(d=11.4, h=5.0, $fn=6);
        translate([0, 121.0, pivot_z]) rotate([-90, 0, 0]) cylinder(d=11.4, h=5.0, $fn=6);
    }
}

module ots_bolts() {
    color([0.35, 0.38, 0.42, 0.95]) {
        // Main Pivot M6 x 55 bolt (spans X = -24.5..+24.5 + locknut)
        translate([0, 0, pivot_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=55.0, center=true);
        // Cam Cradle Rocker Pivot M6 x 40 bolt at (80.5, 53.0) inside 42 mm counterbores
        translate([0, 80.5, 53.0]) rotate([0, 90, 0]) cylinder(d=6.0, h=40.0, center=true);
        // Outboard M6x20 tie-bolts at (-25, 26.5) [pico_mount] and (+25, 26.5) [cam_cradle] into base_spacer nut traps
        for (sx = [-1, 1]) {
            translate([sx * 18.0, -25.0, spring_z])
                rotate([0, 90, 0])
                cylinder(d=6.0, h=16.0, center=true);
            translate([sx * 18.0, 25.0, spring_z])
                rotate([0, 90, 0])
                cylinder(d=6.0, h=16.0, center=true);
        }
        // All 4 Sim-Lab extrusion mounting bolts use User M8 drop-in T-nuts + M8x16/20 SHCS!
        // Y = -40 (M8x16 on 5537T951), Y = 0 (M8x16), Y = +40 (M8x20 thru 3.5mm floor), Y = +80 (M8x20 thru 5537T937)
        for (bm = [[-40.0, 6.0], [0.0, 6.0], [40.0, 9.5], [80.0, 12.0]]) {
            translate([0, bm[0], bm[1] - 16.0]) cylinder(d=8.0, h=16.0);
            translate([0, bm[0], bm[1]]) cylinder(d=13.0, h=8.0);
        }
    }
    ots_cam_preload_hw();
}

module ots_springs(ang=0) {
    // 2x McMaster 1804N119 Green Die Springs (12.21 mm OD x 6 mm ID x 51 mm nominal)
    ry = rod_arm_y(ang);
    y_rear_end = 92.5 - ry;
    y_front_start = 101.5 - ry;
    l1 = max(33.1, min(51.0, y_rear_end - 44.5));
    l2 = max(33.1, min(51.0, 150.0 - y_front_start));
    color([0.10, 0.62, 0.28, 0.92]) {
        translate([0, y_rear_end - l1/2, 0]) rotate([90, 0, 0])
            difference() { cylinder(d=12.21, h=l1, center=true); cylinder(d=6.4, h=l1+2, center=true); }
        translate([0, y_front_start + l2/2, 0]) rotate([90, 0, 0])
            difference() { cylinder(d=12.21, h=l2, center=true); cylinder(d=6.4, h=l2+2, center=true); }
    }
}

module ots_switches() {
    color([0.15, 0.15, 0.18, 0.95]) {
        // Rear Downshift (-X) & Reverse (+X) mounted vertically at Y = -39.5..-23.6, Z = 50.0..77.8, X = +-1.4..+-11.7
        translate([-11.7, -39.5, 50.0]) cube([sw_w, sw_h, sw_len]);
        translate([  1.4, -39.5, 50.0]) cube([sw_w, sw_h, sw_len]);
        // Front Upshift (horizontal across X) at Y = +30.8..+41.1, Z = 33.9..49.8
        translate([-13.9, 30.8, 33.9]) cube([sw_len, sw_w, sw_h]);
    }
}

module ots_pico() {
    color([0.0, 0.55, 0.25, 0.95])
    translate([-10.5, -51.5, 18.0])
        cube([21.0, 1.5, 51.0]);
}

function rod_arm_y(ang) = -(pivot_z - spring_z) * sin(ang);
function rod_arm_z(ang) = pivot_z - (pivot_z - spring_z) * cos(ang);
function rod_tilt(ang)  = atan2(spring_z - rod_arm_z(ang), 97.0 - rod_arm_y(ang));

// Exact front-nose 2x 7804K113 rocker deflection (deg) & compressed 1804N19 length (mm) for preview_angle
function cam_rocker_delta(ang) = lookup(ang, [
    [-10.0,  1.71], [-8.0, -2.22], [-5.25, -3.98], [-3.0, -2.92], [0.0, 0.04],
    [  3.0, -3.21], [ 5.25, -3.98], [ 8.0, -1.85], [10.0,  1.32], [12.0, 1.96],
    [ 14.0,  2.91], [17.0,  5.62]
]);
function cam_spring_len(ang) = lookup(ang, [
    [-10.0, 20.31], [-8.0, 18.70], [-5.25, 18.00], [-3.0, 18.42], [0.0, 19.62],
    [  3.0, 18.30], [ 5.25, 18.00], [ 8.0, 18.85], [10.0, 20.14], [12.0, 20.41],
    [ 14.0, 20.80], [17.0, 21.95]
]);

module ref_hardware() {
    ots_simlab();
    ots_4305();
    ots_25_4140();
    ots_25_4132();
    // Fixed front M6 fender washer seated against outside face of 5537T937 (Y = +100..+101.5)
    color([0.42, 0.45, 0.50, 0.98])
        translate([0, 100.0, spring_z]) rotate([-90, 0, 0]) cylinder(d=18.0, h=1.5);
    ots_bearings();
    ots_bolts();
    ots_switches();
    ots_pico();

    translate([0, 0, pivot_z])
    rotate([-preview_angle, 0, 0])
    translate([0, 0, -pivot_z]) {
        ots_25_4150();
        ots_stick();
        color([0.35, 0.38, 0.42, 0.95]) {
            translate([0, 0, spring_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=22.0, center=true);
            translate([0, 25.0, pivot_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=24.0, center=true);
            translate([0, 50.0, pivot_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=24.0, center=true);
        }
    }

    // Articulated 2x 7804K113 roller + 1804N19 Red cam die spring
    d_rock = cam_rocker_delta(preview_angle);
    translate([0, 80.5, 53.0])
    rotate([d_rock, 0, 0])
    translate([0, -80.5, -53.0]) {
        ots_cam_roller();
    }
    ots_cam_spring(cam_spring_len(preview_angle));

    // Exact articulated centering rod & coaxial die springs aligned through 5537T937 hole (Y=97, Z=spring_z)
    ry = rod_arm_y(preview_angle);
    rz = rod_arm_z(preview_angle);
    ra = rod_tilt(preview_angle);
    translate([0, ry, rz])
    rotate([ra, 0, 0]) {
        ots_rod_end();
        ots_springs(preview_angle);
    }
}

// ============================================================================
// ASSEMBLY LOGIC
// ============================================================================
if (part_select == "all") {
    color("#2563EB") part_base_spacer();
    color("#10B981") part_gate();
    color("#8B5CF6") part_pico_mount();
    color("#EC4899") part_spring_bushing();
    color("#14B8A6") part_bearing_sleeve_main();
    color("#0EA5E9") part_cam_cradle();

    d_rock = cam_rocker_delta(preview_angle);
    translate([0, 80.5, 53.0])
    rotate([d_rock, 0, 0])
    translate([0, -80.5, -53.0]) {
        color("#84CC16") part_cam_rocker();
        color("#F97316") part_cam_shims();
    }

    translate([0, 0, pivot_z])
    rotate([-preview_angle, 0, 0])
    translate([0, 0, -pivot_z]) {
        color("#06B6D4") part_lever_core();
        color("#F97316") part_rod_spacer(false);
        translate([0, 0, preview_collar_lift])
            color("#F59E0B") part_collar();
        color("#EF4444") part_knob();
    }

    if (show_hardware) ref_hardware();
} else if (part_select == "exploded") {
    e = 30.0;
    color("#2563EB") part_base_spacer();
    color("#EC4899") translate([0, 18.0, 0]) part_spring_bushing();
    color("#14B8A6") part_bearing_sleeve_main();
    color("#F97316") part_rod_spacer(false);
    color("#06B6D4") part_lever_core();
    color("#0EA5E9") translate([0, e * 1.1, 0]) part_cam_cradle();
    color("#84CC16") translate([0, e * 0.6, e * 0.8]) { part_cam_rocker(); color("#F97316") part_cam_shims(); }
    translate([0, 0, e * 1.3]) color("#10B981") part_gate();
    translate([0, 0, e * 2.1]) color("#F59E0B") part_collar();
    translate([0, 0, e * 2.9]) color("#EF4444") part_knob();
    translate([0, -e * 0.9, 0]) color("#8B5CF6") part_pico_mount();
    if (show_hardware) ref_hardware();
} else if (part_select == "base_spacer") {
    part_base_spacer();
} else if (part_select == "lever_core") {
    part_lever_core();
} else if (part_select == "gate") {
    part_gate();
} else if (part_select == "collar") {
    part_collar();
} else if (part_select == "knob") {
    part_knob();
} else if (part_select == "pico_mount") {
    part_pico_mount();
} else if (part_select == "spring_bushing") {
    part_spring_bushing();
} else if (part_select == "bearing_sleeve") {
    part_bearing_sleeve();
} else if (part_select == "bearing_sleeve_main") {
    part_bearing_sleeve_main();
} else if (part_select == "rod_spacer") {
    part_rod_spacer(true);
} else if (part_select == "cam_cradle") {
    part_cam_cradle();
} else if (part_select == "cam_rocker") {
    part_cam_rocker();
} else if (part_select == "hardware") {
    ref_hardware();
} else if (part_select == "ots_simlab") {
    ots_simlab();
} else if (part_select == "ots_4305") {
    ots_4305();
} else if (part_select == "ots_25_4140") {
    ots_25_4140();
} else if (part_select == "ots_25_4150") {
    ots_25_4150();
} else if (part_select == "ots_25_4132") {
    ots_25_4132();
} else if (part_select == "ots_stick") {
    ots_stick();
} else if (part_select == "ots_rod_end") {
    translate([0, 0, spring_z]) ots_rod_end();
    translate([0, 100.0, spring_z]) rotate([-90, 0, 0]) cylinder(d=18.0, h=1.5);
} else if (part_select == "ots_bearings") {
    ots_bearings();
} else if (part_select == "ots_cam_roller") {
    ots_cam_roller();
} else if (part_select == "ots_cam_spring") {
    ots_cam_spring();
} else if (part_select == "ots_bolts") {
    ots_bolts();
    translate([0, 0, spring_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=22.0, center=true);
    translate([0, 25.0, pivot_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=24.0, center=true);
    translate([0, 50.0, pivot_z]) rotate([0, 90, 0]) cylinder(d=6.0, h=24.0, center=true);
} else if (part_select == "ots_springs") {
    translate([0, 0, spring_z]) ots_springs(0);
} else if (part_select == "ots_switches") {
    ots_switches();
} else if (part_select == "ots_pico") {
    ots_pico();
}
