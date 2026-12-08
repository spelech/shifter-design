// ============================================================================
// Printable Pre-Flight Fit Tickets (< 20 g total, ~40 min on Prusa MK3.5S)
// Inherits live production geometry from `sequential_shifter.scad` (zero drift).
// ============================================================================
include <sequential_shifter.scad>

part_select = "none";
ticket_select = "all_plate"; // [all_plate, ticket_a_pico_wago_sleeve, ticket_b_lever_core_hub, ticket_c_knob_24mm_arcade, ticket_d_switch_flag_bay]

// Ticket A: `case_sleeve_snap` Rear Pico Snap-Clips + Micro-USB Bezel + `+X` Wago Holster
// Print Orientation: Already flipped 180 deg onto flat roof (Z = 0, ZERO supports!)
module ticket_a_pico_wago_sleeve() {
    translate([0, 59.0, gate_z0 + gate_h])
        rotate([180, 0, 0])
        intersection() {
            part_case_sleeve_snap();
            union() {
                // Full rear Pico roof shelf, 4x 47-deg snap-clips, BOOTSEL hole & Micro-USB + zip-tie bridge
                translate([-15.0, -88.5, 72.5])
                    cube([41.5, 58.0, 21.5]);
                // Full `+X` 3-high Wago 221-412 C-holster & integral zip-tie wall strap (`Z = 39.0..93.5`)
                translate([10.0, -62.5, 39.0])
                    cube([16.5, 23.0, 55.0]);
            }
        }
}

// Ticket B: `lever_core` Center Hub Coupon (Bronze Bushings + Brass-Hex Pinch Collar + 4" Bar & 5/8"-11 Chutes)
// Print Orientation: Already rotated -90 deg Y (`-X = -16.15 mm` cheek flat on Z = 0, use Organic build-plate supports!)
module ticket_b_lever_core_hub() {
    translate([-52.0, 0, lever_cheek_x])
        rotate([0, -90, 0])
        intersection() {
            part_lever_core();
            translate([-17.0, -23.5, 21.0])
                cube([36.5, 47.0, 62.0]);
        }
}

// Ticket C: `knob_24mm_arcade` Dual End-Coupons (1: M24x2.0 Arcade Thread & Bezel Dish; 2: Brass-Hex Crush Ribs + M3 Lock)
// Print Orientation: Both rings sit flat on Z = 0 (ZERO supports!)
module ticket_c_knob_24mm_arcade() {
    // Ring C1: Coarse M24 x 2.0 internal threads + Ø27.6 mm arcade bezel dish (`Z = 278.5..293.0 mm`)
    translate([-22.0, 0, -278.5])
        intersection() {
            part_knob_24mm_arcade();
            translate([-20.0, -20.0, 278.5])
                cube([40.0, 40.0, 15.0]);
        }
    // Ring C2: Multi-lot 5/8" brass-hex crush ribs + 45-deg stop cone + rear M3 lock screw/nut (`Z = 236.0..256.5 mm`)
    translate([22.0, 0, -236.0])
        intersection() {
            part_knob_24mm_arcade();
            translate([-20.0, -20.0, 236.0])
                cube([40.0, 40.0, 20.5]);
        }
}

// Ticket D: Omron `7779K62` Switch Pocket (w/ Bent NC-Tab Relief) + `case_sleeve` `+X` `7820K11` Flag Bump-Out Arch
// Print Orientation: Both slices sit flat on Z = 0 (ZERO supports!)
module ticket_d_switch_flag_bay() {
    // Slice D1: Front switch block from `base_tray` (`Y = 47.0..67.0, Z = 8.5..31.8 mm`)
    translate([-24.0, -57.0, -8.5])
        intersection() {
            part_base_tray();
            translate([-23.0, 47.0, 8.5])
                cube([45.0, 20.5, 24.0]);
        }
    // Slice D2: Matching `+X` flag bump-out ring from `case_sleeve` (`Y = 45.0..73.5, Z = 8.5..35.8 mm`, flipped flat)
    translate([26.0, 59.0, 35.8])
        rotate([180, 0, 0])
        intersection() {
            part_case_sleeve();
            translate([16.0, 45.0, 8.5])
                cube([14.5, 29.0, 27.3]);
        }
}

if (ticket_select == "ticket_a_pico_wago_sleeve")       ticket_a_pico_wago_sleeve();
else if (ticket_select == "ticket_b_lever_core_hub")    ticket_b_lever_core_hub();
else if (ticket_select == "ticket_c_knob_24mm_arcade")  ticket_c_knob_24mm_arcade();
else if (ticket_select == "ticket_d_switch_flag_bay")   ticket_d_switch_flag_bay();
else if (ticket_select == "all_plate") {
    translate([ 58.0,  -34.0, 0]) ticket_b_lever_core_hub();
    translate([ 20.0, -148.0, 0]) ticket_a_pico_wago_sleeve();
    translate([-48.0,   32.0, 0]) ticket_c_knob_24mm_arcade();
    translate([ 54.0,   32.0, 0]) ticket_d_switch_flag_bay();
}
