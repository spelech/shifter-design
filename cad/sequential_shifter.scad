// ============================================================================
// DIY Sequential Sim Shifter (Sim-Lab GT1 40mm Top-Mount, Lockout Reverse)
// ============================================================================
// Coordinate System:
//   X: Left (-X) / Right (+X) across the 40mm Sim-Lab arm
//   Y: Rear / Pull-Upshift (-Y)  <--->  Front / Push-Downshift & Reverse (+Y)
//   Z: Top of Sim-Lab 40x80 arm (Z = 0) upward (+Z)
//
// Zero-Machining Metal Core (McMaster-Carr / 80/20 40-Series + Standard Hardware):
//   - Base Spine: 1x 40-series 4-hole flat plate (160 x 39.8 x 6 mm, 80/20 #40-4305)
//   - Side Plates: 2x 40-series 3-hole flat plates (120 x 39.8 x 6 mm, 80/20 #40-4306)
//   - Pivot: 1x M8 shoulder bolt / M8x80 partial-thread bolt + 2x 608-2RS bearings
//   - Centering: 2x ISO 10243 die springs (16 mm OD x 8 mm ID x 32 mm, Green or Blue)
//   - Tactile Snap: 1x M10 ball-nose spring plunger riding on a 3D-printed V-cam
//   - Switches: 3x Omron V-156-1C25 (or clone) roller-lever microswitches
//   - MCU: Raspberry Pi Pico (51 x 21 mm) wired as 3-button USB HID gamepad
// ============================================================================

/* [Assembly Selection] */
// Select individual part for printing or full assembly for inspection
part_select = "all"; // [all: Full Assembly, exploded: Exploded View, housing: Main Housing, lever: Lever Pivot Yoke, gate: Top Lockout Gate, collar: Reverse Lockout Collar, knob: Shift Knob, lid: Pico Bay Lid, hardware: Reference Hardware Only]

/* [Print Tolerances & Quality] */
$fn = 64;
eps = 0.01;
fit_press = 0.12;   // Bearing press-fit diametral allowance
fit_slide = 0.25;   // Sliding clearance per side
fit_loose = 0.40;   // Free-running clearance

/* [Kinematics Preview (for inspection only)] */
// Shift lever angle in degrees (-10 = Upshift, 0 = Neutral, +10 = Downshift, +17 = Reverse)
preview_angle = 0; // [-10:1:17]
// Reverse lockout collar lift in mm (0 = locked, 9 = lifted for Reverse)
preview_collar_lift = 0; // [0:1:10]
// Show ghosted McMaster/Amazon hardware in assembly views
show_hardware = true;

/* [Primary Dimensions (mm)] */
pivot_z = 64.0;
bay_w = 42.0;               // Inner housing bay width (X = -21 .. +21)
wall_side = 7.5;            // Printed side wall thickness around bearing pockets
housing_w = bay_w + 2 * wall_side; // 57.0 mm printed housing width
plate_4306_len = 120.0;
plate_4306_w   = 39.8;
plate_4306_t   = 6.0;
plate_4305_len = 160.0;
plate_4305_w   = 39.8;
plate_4305_t   = 6.0;

housing_y_min = -78.0;      // Rear face
housing_y_max = 104.0;      // Front face (includes Pi Pico bay at +68..+100)
housing_len   = housing_y_max - housing_y_min; // 182.0 mm
housing_top_z = 84.0;       // Top deck where gate cover bolts down
floor_z       = 12.0;       // Inner chamber floor (above 6mm Al spine + 6mm printed floor)

// Spring & Cam Geometry
spring_z      = 36.0;       // 28 mm below pivot
spring_od     = 16.0;
spring_len    = 32.0;       // ISO 10243 16x8x32mm (fits 25mm w/ spacer puck too)
cam_z         = 20.0;       // M10 ball plunger centerline

// Shaft & Lockout Geometry
shaft_dia     = 10.0;       // M10x1.5 threaded rod (180-200 mm)
gate_top_z    = 94.0;       // Gate top surface (30 mm above pivot)
stop_step_z   = 92.0;       // Height of internal downshift lockout wall

// Switch Geometry (Omron V-156-1C25)
sw_len = 27.8;
sw_h   = 15.9;
sw_w   = 10.3;
sw_hole_dx = 22.2;
sw_hole_dz = 10.3;
sw_hole_inset = 2.8;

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

// Horizontal teardrop hole along X (prevents bridge droop on FDM prints)
module teardrop_x(d, h, center=true) {
    r = d / 2;
    rotate([0, 90, 0])
    linear_extrude(height=h, center=center)
    hull() {
        circle(r=r);
        polygon([[0, 0], [-r * 0.707, r * 0.707], [0, r * 1.35], [r * 0.707, r * 0.707]]);
    }
}

// Horizontal teardrop hole along Y
module teardrop_y(d, h, center=true) {
    rotate([0, 0, 90]) teardrop_x(d, h, center=center);
}

// ============================================================================
// PART: Main Housing
// COLOR: #1E293B
// EXPLODE: [0, 0, -1]
// ============================================================================
module part_housing() {
    difference() {
        union() {
            // Main central housing block
            translate([-housing_w/2, housing_y_min, 0])
                rbox([housing_w, housing_len, housing_top_z], r=3);

            // Base clamping ears along Sim-Lab 40mm arm (for M8 T-nut bolts at Y = +-60)
            // Kept within 57mm width so it stays clean on top of the 40mm extrusion
            translate([-housing_w/2, -76, 0])
                rbox([housing_w, 152, 14], r=3);
        }

        // 1. Bottom recess for 80/20 #40-4305 aluminum spine (160 x 39.8 x 6 mm)
        //    Sits metal-on-metal against the Sim-Lab extrusion at Z=0..6
        translate([-(plate_4305_w + 0.6)/2, -plate_4305_len/2 - 0.5, -eps])
            cube([plate_4305_w + 0.6, plate_4305_len + 1.0, plate_4305_t + 0.3]);

        // 2. Main internal mechanism bay (X = -21..+21, Y = -50..+50, Z = 12..84+eps)
        translate([-bay_w/2, -50.0, floor_z])
            cube([bay_w, 100.0, housing_top_z - floor_z + eps]);

        // 3. M8 Rig Mounting Bolts at Y = -60 and Y = +60 (through 40-4305 end holes)
        for (yy = [-60, 60]) {
            // M8 clearance shaft through printed floor (Z = 6..12)
            translate([0, yy, -eps])
                cylinder(d=8.5, h=floor_z + 2*eps);
            // Open top socket-wrench access chimney
            translate([0, yy, floor_z])
                cylinder(d=16.5, h=housing_top_z - floor_z + eps);
            // Access slot from the top for easy Allen key insertion
            translate([-8.25, yy - 8.25, floor_z])
                cube([16.5, 16.5, housing_top_z - floor_z + eps]);
        }

        // 4. Outer recesses on Left/Right walls for 80/20 #40-4306 side plates (120 x 39.8 x 6 mm)
        //    Recessed 1.5 mm into the printed outer side wall for positive alignment
        for (sx = [-1, 1]) {
            x_face = sx * (housing_w/2);
            translate([sx > 0 ? x_face - 1.5 : x_face - plate_4306_t + 1.5, -plate_4306_len/2 - 0.3, pivot_z - plate_4306_w/2 - 0.3])
                cube([plate_4306_t, plate_4306_len + 0.6, plate_4306_w + 0.6]);
        }

        // 5. 608-2RS Bearing Pockets (22 mm OD x 7 mm thick, loaded from outside, retained by 40-4306 plates)
        for (sx = [-1, 1]) {
            // Bearing outer pocket (from outer recessed face inward 7.2 mm)
            translate([sx * (housing_w/2 - 1.5 - 3.6), 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=22.0 + fit_press, h=7.4, center=true);
            // Through-bore for M8 pivot shaft & inner race clearance
            translate([sx * (housing_w/2), 0, pivot_z])
                teardrop_x(d=14.0, h=wall_side * 2 + 4);
        }

        // 6. Front & Rear M8 cross-bolt holes (align with 40-4306 outer holes at Y = +-40, Z = 64)
        for (yy = [-40, 40]) {
            translate([0, yy, pivot_z])
                teardrop_x(d=8.5, h=housing_w + 10);
        }

        // 7. Die Spring Pockets (centered at X = 0, Z = 36, back walls at Y = +-46)
        //    Open pockets facing Y=0 starting at Y = +-14 out to Y = +-46 (32mm spring + 2mm cap)
        for (sy = [-1, 1]) {
            translate([0, sy * 30.0, spring_z])
                rotate([90, 0, 0])
                cylinder(d=spring_od + 0.8, h=32.5, center=true);
        }

        // 8. M10 Ball-Nose Spring Plunger bore on Right (+X) wall at Y = 0, Z = 20
        translate([housing_w/2 - wall_side/2, 0, cam_z])
            rotate([0, 90, 0])
            cylinder(d=8.8, h=wall_side + 4, center=true); // Printable M10x1.5 tap/thread pilot
        // M10 nut trap (hex across flats 17 mm, thickness 8 mm) recessed in outer right wall
        translate([housing_w/2 - 3.5, 0, cam_z])
            rotate([0, 90, 0])
            cylinder(d=19.6, h=7.2, $fn=6, center=true);

        // 9. Microswitch Mounting Holes (M3, 22.2 x 10.3 mm diagonal pitch)
        //    Switch bodies sit inside bay at X = +-15.8 mm, Z = 12..27.9 mm
        //    Downshift (Left -X, Rear -Y): body Y = -47.8..-20.0
        //    Upshift   (Left -X, Front +Y): body Y = +20.0..+47.8
        //    Reverse   (Right +X, Rear -Y): body Y = -47.8..-20.0
        //    M3 holes run horizontally through the 7.5 mm side wall with outer hex nut traps
        // Left wall (-X): Downshift & Upshift switches
        for (hpos = [
            [-45.0, floor_z + 2.8], [-22.8, floor_z + 2.8 + sw_hole_dz], // Downshift
            [ 45.0, floor_z + 2.8], [ 22.8, floor_z + 2.8 + sw_hole_dz]  // Upshift
        ]) {
            translate([-housing_w/2 + wall_side/2, hpos[0], hpos[1]])
                teardrop_x(d=3.3, h=wall_side + 4);
            // Outer M3 nut trap
            translate([-housing_w/2 + 1.5, hpos[0], hpos[1]])
                rotate([0, 90, 0])
                cylinder(d=6.4, h=3.2, $fn=6, center=true);
        }
        // Right wall (+X): Reverse switch
        for (hpos = [
            [-45.0, floor_z + 2.8], [-22.8, floor_z + 2.8 + sw_hole_dz]
        ]) {
            translate([housing_w/2 - wall_side/2, hpos[0], hpos[1]])
                teardrop_x(d=3.3, h=wall_side + 4);
            translate([housing_w/2 - 1.5, hpos[0], hpos[1]])
                rotate([0, 90, 0])
                cylinder(d=6.4, h=3.2, $fn=6, center=true);
        }

        // 10. Raspberry Pi Pico Electronics Bay at Front (Y = +70..+98, X = -27..+27, Z = 14..78)
        translate([-26.5, 70.0, 14.0])
            cube([53.0, 29.0, housing_top_z - 14.0 + eps]);
        // Wire pass-through slots from switch chamber (+50) into Pico bay (+70) on Left/Right flanks
        for (sx = [-1, 1]) {
            translate([sx * 16.0 - 4.0, 49.0, 15.0])
                cube([8.0, 22.0, 14.0]);
        }
        // USB cable exit cutout on Left (-X) wall of Pico bay (aligned with Z=18mm Pico USB port)
        translate([-housing_w/2 - eps, 77.5, 17.5])
            cube([wall_side + 2*eps, 14.0, 12.0]);

        // 11. Top Gate Mounting Holes (4x M4 heat-set / tap holes at corners + 4x Pico lid M3)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 24.0, sy * 53.0, housing_top_z - 14.0])
                cylinder(d=3.5, h=14.0 + eps); // Tap M4 or enlarge to 5.6 for M4 heat-set insert
        }
        for (sx = [-1, 1], yy = [67.0, 100.5]) {
            translate([sx * 24.0, yy, housing_top_z - 12.0])
                cylinder(d=2.8, h=12.0 + eps); // Pico bay lid M3 tap
        }
    }

    // Add Raspberry Pi Pico M2 standoffs inside front bay (47 x 11.4 mm hole pattern)
    // Mounted vertically-ish or flat on floor of Pico bay (Z = 14..18)
    difference() {
        union() {
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * 23.5, 84.5 + sy * 5.7, 14.0 - eps])
                    cylinder(d=5.0, h=4.0 + eps);
            }
        }
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 23.5, 84.5 + sy * 5.7, 14.0])
                cylinder(d=1.8, h=4.2); // M2 self-tapping pilot
        }
    }
}

// ============================================================================
// PART: Lever Pivot Yoke (Holds M10 shaft, V-cam, spring cups, switch cams)
// COLOR: #3B82F6
// EXPLODE: [0, 0, 1.2]
// ============================================================================
module part_lever() {
    yoke_w = 24.0;
    boss_w = bay_w - 0.6; // 41.4 mm total width across bearing inner-race bosses

    difference() {
        union() {
            // 1. Main pivot hub
            translate([0, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=28.0, h=yoke_w, center=true);

            // 2. Bearing inner-race spacer bosses (keep yoke centered between 608 bearings)
            translate([0, 0, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=14.0, h=boss_w, center=true);

            // 3. Upper shaft socket tower (accepts M10 rod + lockout collar stop)
            translate([0, 0, pivot_z])
                cylinder(d=24.0, h=20.0);

            // 4. Lower spring-pusher block (from Z=26 to Z=64, X=-8.5..+8.5, Y=-11..+11)
            translate([-8.5, -11.0, 26.0])
                rbox([17.0, 22.0, pivot_z - 26.0], r=2);

            // 5. Lower V-Cam Sector (+X face at X = +8.0..+13.5, Z = 15..28)
            //    rotate([0, 90, 0]) maps +x_2d -> -Z_local, so x_2d = 36..49 -> Z = 15..28 mm
            translate([8.0, 0, pivot_z])
            rotate([0, 90, 0])
            linear_extrude(height=5.5)
            polygon([
                [36, -16], [49, -16], [49, 16], [36, 16], [28, 11], [28, -11]
            ]);

            // 6. Switch Cam Wings (at Z = 32.2..42.2, extending out to roller positions at X = +-15.5)
            //    Left (-X): Downshift (-Y roller at Y=-13) & Upshift (+Y roller at Y=+13)
            translate([-19.5, -16.0, 32.2])
                rbox([11.5, 32.0, 10.0], r=1.5);
            //    Right (+X): Reverse (-Y roller at Y=-13)
            translate([8.0, -16.0, 32.2])
                rbox([11.5, 16.0, 10.0], r=1.5);
        }

        // Subtract M8 pivot axle through-bore
        translate([0, 0, pivot_z])
            rotate([0, 90, 0])
            cylinder(d=8.3, h=boss_w + 4, center=true);

        // Subtract M10 threaded shaft bore (extends down to Z = pivot_z - 6)
        translate([0, 0, pivot_z - 6.0])
            cylinder(d=10.4, h=30.0);
        // Cross-slot at Z = pivot_z + 8 for M10 jam nut insertion (17mm flats -> 17.6mm slot)
        translate([-8.8, -8.8, pivot_z + 8.0])
            cube([17.6, 22.0, 8.5]);

        // Subtract V-Cam detent profile on +X side of cam block (X = +10.2 .. +12.3)
        // At 0 deg, center notch sits at X = +10.2 (ball protrudes into notch);
        // +-4 deg peaks at X = +12.3 (pushes ball back 2.1mm); outer rest at X = +10.2
        translate([0, 0, 14.0])
        linear_extrude(height=14.0)
        polygon([
            [10.2,  0.0],   // Center detent valley
            [12.3,  3.2],   // +Y snap peak (~4 deg)
            [10.2,  7.5],   // Outer rest valley
            [10.2, 17.0],
            [15.0, 17.0],
            [15.0, -17.0],
            [10.2, -17.0],
            [10.2, -7.5],   // Outer rest valley
            [12.3, -3.2]    // -Y snap peak (~4 deg)
        ]);

        // Carve Switch Cam Profiles on undersides of Left & Right cam wings
        // Unpressed roller top is at Z = 35.5 mm; depressed target is Z = 33.0 mm
        // Downshift Cam (Left -X, -Y side): clear for Y = -16..-10.5, ramp -10.5..-8.5, plateau -8.5..-2
        translate([-20.0, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=12.5)
        polygon([
            [-37.5, -17.0], [-37.5, -10.5], // 2mm clearance above unpressed roller at 0 deg
            [-32.8,  -8.5], [-32.8,  -2.0], // 2.5mm depressed plateau from 8 deg to 18 deg
            [-30.0,  -2.0], [-30.0, -17.0]
        ]);
        // Upshift Cam (Left -X, +Y side): mirror of Downshift
        translate([-20.0, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=12.5)
        polygon([
            [-37.5, 17.0], [-37.5, 10.5],
            [-32.8,  8.5], [-32.8,  2.0],
            [-30.0,  2.0], [-30.0, 17.0]
        ]);
        // Reverse Cam (Right +X, -Y side): stays clear through 11 deg (Y_local = -6.8), depresses 14..18 deg
        translate([7.5, 0, 0])
        rotate([0, 90, 0])
        linear_extrude(height=12.5)
        polygon([
            [-37.5, -17.0], [-37.5, -6.5],
            [-32.6,  -4.6], [-32.6, -1.5],
            [-30.0,  -1.5], [-30.0, -17.0]
        ]);
    }

    // Spring centering guide nubs on front/rear of lower lever block (at Z = 36)
    for (sy = [-1, 1]) {
        translate([0, sy * 11.0, spring_z])
            rotate([90, 0, 0])
            cylinder(d=7.4, h=5.0, center=true);
    }
}

// ============================================================================
// PART: Top Lockout Gate Cover
// COLOR: #10B981
// EXPLODE: [0, 0, 2.0]
// ============================================================================
module part_gate() {
    gate_w = housing_w;
    gate_len = 120.0;
    gate_h = gate_top_z - housing_top_z; // 10 mm

    difference() {
        translate([-gate_w/2, -gate_len/2, housing_top_z])
            rbox([gate_w, gate_len, gate_h], r=3);

        // Through-slot for 10mm shaft all the way from Upshift (-12.5) to Reverse (+14.0)
        translate([-5.8, -12.5, housing_top_z - eps])
            rbox([11.6, 26.5, gate_h + 2*eps], r=3.0);

        // Lower collar slot (Z = 84..91.5): 18.4 mm wide ONLY from Upshift (-12.5) to Downshift (+11.5)
        // Lockout collar nose (18mm OD) hits the front step wall at Y = +11.5 (~10 deg)
        translate([-9.2, -12.5, housing_top_z - eps])
            rbox([18.4, 24.0, 7.6], r=4.0);

        // Upper lifted collar clearance (Z = 91.5..94+eps): opens up to Y = +16.5 for Reverse
        translate([-9.5, -12.5, housing_top_z + 7.5])
            rbox([19.0, 29.0, 4.0], r=4.0);

        // 4x M4 mounting holes + counterbores
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 24.0, sy * 53.0, housing_top_z - eps])
                cylinder(d=4.4, h=gate_h + 2*eps);
            translate([sx * 24.0, sy * 53.0, housing_top_z + 5.5])
                cylinder(d=8.0, h=gate_h);
        }
    }
}

// ============================================================================
// PART: Reverse Lockout Collar (Slides along M10 rod, returned by light spring)
// COLOR: #F59E0B
// EXPLODE: [0, 0, 2.8]
// ============================================================================
module part_collar() {
    // At rest (0mm lift): bottom sits at Z = 85.0 (inside gate slot Z=84..91.5)
    // Lifted (+8mm): bottom clears Z = 93.0 (clears the Z=91.5 step!)
    difference() {
        union() {
            // Lower 18mm OD lockout skirt (Z = 85..100)
            translate([0, 0, 85.0])
                cylinder(d=18.0, h=15.0);
            // Tapered grip sleeve (Z = 100..136)
            translate([0, 0, 100.0])
                cylinder(d=20.0, h=36.0);
            // Two-finger pull flange at top (Z = 136..142)
            translate([0, 0, 136.0])
                cylinder(d1=20.0, d2=32.0, h=6.0);
            translate([0, 0, 142.0])
                cylinder(d=32.0, h=4.0);
        }

        // Sliding bore for M10 rod (10.5 mm)
        translate([0, 0, 85.0 - eps])
            cylinder(d=10.5, h=62.0);

        // Internal pocket for light return spring (15 mm OD x 25 mm spring around M10 shaft)
        // Spring presses between M10 shaft collar (inside pocket at Z = 105) and top of collar pocket (Z = 138)
        translate([0, 0, 85.0 - eps])
            cylinder(d=15.8, h=53.0);
    }
}

// ============================================================================
// PART: Shift Knob (Threaded onto top of M10x1.5 shaft, Z = 165..225)
// COLOR: #EF4444
// EXPLODE: [0, 0, 3.6]
// ============================================================================
module part_knob() {
    difference() {
        union() {
            translate([0, 0, 165.0])
                cylinder(d1=24.0, d2=38.0, h=20.0);
            translate([0, 0, 185.0])
                cylinder(d=38.0, h=30.0);
            translate([0, 0, 215.0])
                sphere(d=38.0);
        }
        // Trim bottom flat & top flat slightly if needed
        // M10 nut pocket + rod bore
        translate([0, 0, 165.0 - eps])
            cylinder(d=10.4, h=38.0);
        translate([0, 0, 165.0 - eps])
            cylinder(d=19.2, h=9.0, $fn=6); // Captive M10 hex nut
    }
}

// ============================================================================
// PART: Pi Pico Front Electronics Bay Lid
// COLOR: #8B5CF6
// EXPLODE: [0, 0.8, 2.0]
// ============================================================================
module part_lid() {
    lid_w = housing_w;
    lid_len = 40.0; // Covers Y = +64 .. +104
    lid_h = 4.0;
    difference() {
        translate([-lid_w/2, 64.0, housing_top_z])
            rbox([lid_w, lid_len, lid_h], r=3);

        // 4x M3 mounting holes aligning with housing (Y = +67.0 and Y = +100.5)
        for (sx = [-1, 1], yy = [67.0, 100.5]) {
            translate([sx * 24.0, yy, housing_top_z - eps])
                cylinder(d=3.3, h=lid_h + 2*eps);
        }
    }
}

// ============================================================================
// REFERENCE HARDWARE (Ghosted in Assembly Views — Not Printed)
// ============================================================================
module ots_simlab() {
    color([0.25, 0.27, 0.30, 0.45])
    difference() {
        translate([-20, -110, -80]) cube([40, 220, 80]);
        translate([-4.1, -111, -12]) cube([8.2, 222, 13]);
    }
}

module ots_4305() {
    color([0.78, 0.81, 0.85, 0.95])
    difference() {
        translate([-plate_4305_w/2, -plate_4305_len/2, 0])
            cube([plate_4305_w, plate_4305_len, plate_4305_t]);
        for (yy = [-60, -20, 20, 60])
            translate([0, yy, -eps]) cylinder(d=8.3, h=plate_4305_t + 2*eps);
    }
}

module ots_4306() {
    color([0.82, 0.85, 0.89, 0.95])
    for (sx = [-1, 1]) {
        x0 = sx > 0 ? (housing_w/2 - 1.5) : (-housing_w/2 + 1.5 - plate_4306_t);
        difference() {
            translate([x0, -plate_4306_len/2, pivot_z - plate_4306_w/2])
                cube([plate_4306_t, plate_4306_len, plate_4306_w]);
            for (yy = [-40, 0, 40])
                translate([x0 - eps, yy, pivot_z])
                    rotate([0, 90, 0]) cylinder(d=8.3, h=plate_4306_t + 2*eps);
        }
    }
}

module ots_bearings() {
    color([0.55, 0.58, 0.62, 0.95])
    for (sx = [-1, 1]) {
        translate([sx * (housing_w/2 - 1.5 - 3.5), 0, pivot_z])
            rotate([0, 90, 0])
            difference() {
                cylinder(d=22.0, h=7.0, center=true);
                cylinder(d=8.0, h=8.0, center=true);
            }
    }
}

module ots_bolts() {
    // M8x80 cross & pivot bolts + M10 ball plunger + M8 mounting bolts
    color([0.35, 0.38, 0.42, 0.95]) {
        for (yy = [-40, 0, 40]) {
            translate([0, yy, pivot_z])
                rotate([0, 90, 0])
                cylinder(d=8.0, h=80.0, center=true);
        }
        // M8 rig mounting bolts at Y = +-60
        for (yy = [-60, 60]) {
            translate([0, yy, -4.0]) cylinder(d=8.0, h=20.0);
            translate([0, yy, 12.0]) cylinder(d=13.0, h=8.0);
        }
        // M10 ball-nose spring plunger (Right wall Y=0, Z=20)
        translate([19.5, 0, cam_z]) rotate([0, 90, 0]) cylinder(d=10.0, h=19.0, center=true);
        translate([10.0, 0, cam_z]) sphere(d=5.0);
    }
}

module ots_springs() {
    color([0.1, 0.65, 0.25, 0.9])
    for (sy = [-1, 1]) {
        translate([0, sy * 29.0, spring_z])
            rotate([90, 0, 0])
            cylinder(d=spring_od, h=spring_len, center=true);
    }
}

module ots_switches() {
    color([0.15, 0.15, 0.18, 0.95]) {
        // Left Downshift & Upshift
        translate([-20.8, -47.8, floor_z]) cube([sw_w, sw_len, sw_h]);
        translate([-20.8,  20.0, floor_z]) cube([sw_w, sw_len, sw_h]);
        // Right Reverse
        translate([ 10.5, -47.8, floor_z]) cube([sw_w, sw_len, sw_h]);
    }
}

module ots_pico() {
    color([0.0, 0.55, 0.25, 0.95])
    translate([-25.5, 74.0, 18.0])
        cube([51.0, 21.0, 1.5]);
}

module ots_shaft() {
    color([0.8, 0.82, 0.85, 0.95])
    translate([0, 0, pivot_z])
    rotate([-preview_angle, 0, 0])
    cylinder(d=shaft_dia, h=145.0);
}

module ref_hardware() {
    ots_simlab();
    ots_4305();
    ots_4306();
    ots_bearings();
    ots_bolts();
    ots_springs();
    ots_switches();
    ots_pico();
    ots_shaft();
}

// ============================================================================
// ASSEMBLY LOGIC
// ============================================================================
if (part_select == "all") {
    color("#2563EB") part_housing();
    color("#10B981") part_gate();
    color("#8B5CF6") part_lid();

    // Moving lever group rotated around pivot (0, 0, pivot_z)
    translate([0, 0, pivot_z])
    rotate([-preview_angle, 0, 0])
    translate([0, 0, -pivot_z]) {
        color("#06B6D4") part_lever();
        translate([0, 0, preview_collar_lift])
            color("#F59E0B") part_collar();
        color("#EF4444") part_knob();
    }

    if (show_hardware) ref_hardware();
} else if (part_select == "exploded") {
    e = 35.0;
    color("#2563EB") part_housing();
    translate([0, 0, e * 1.0]) color("#06B6D4") part_lever();
    translate([0, 0, e * 2.0]) color("#10B981") part_gate();
    translate([0, 0, e * 2.8]) color("#F59E0B") part_collar();
    translate([0, 0, e * 3.6]) color("#EF4444") part_knob();
    translate([0, e * 0.8, e * 1.4]) color("#8B5CF6") part_lid();
    if (show_hardware) ref_hardware();
} else if (part_select == "housing") {
    part_housing();
} else if (part_select == "lever") {
    part_lever();
} else if (part_select == "gate") {
    part_gate();
} else if (part_select == "collar") {
    part_collar();
} else if (part_select == "knob") {
    part_knob();
} else if (part_select == "lid") {
    part_lid();
} else if (part_select == "hardware") {
    ref_hardware();
} else if (part_select == "ots_simlab") {
    ots_simlab();
} else if (part_select == "ots_4305") {
    ots_4305();
} else if (part_select == "ots_4306") {
    ots_4306();
} else if (part_select == "ots_bearings") {
    ots_bearings();
} else if (part_select == "ots_bolts") {
    ots_bolts();
} else if (part_select == "ots_springs") {
    ots_springs();
} else if (part_select == "ots_switches") {
    ots_switches();
} else if (part_select == "ots_pico") {
    ots_pico();
} else if (part_select == "ots_shaft") {
    ots_shaft();
}
