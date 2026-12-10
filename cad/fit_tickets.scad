// ============================================================================
// Printable Pre-Flight Fit Tickets (< 20 g total, ~40 min on Prusa MK3.5S)
// Inherits live production geometry from `sequential_shifter.scad` (zero drift).
// ============================================================================
include <sequential_shifter.scad>

part_select = "none";
ticket_select = "all_plate"; // [all_plate, ticket_a_pico_wago_sleeve, ticket_b_lever_core_hub, ticket_c_knob_24mm_arcade, ticket_d_switch_flag_bay]

// Ticket A: `case_sleeve_snap` Front Pico Snap-Clips + Micro-USB Bezel + Zip-Tie Bridge (zero wire clips/Wago holsters in sleeve!)
// Print Orientation: Already flipped 180 deg onto flat roof (Z = 0, 21.0 mm tall, ZERO supports!)
module ticket_a_pico_wago_sleeve() {
    translate([0, 59.0, gate_z0 + gate_h])
        rotate([180, 0, 0])
        intersection() {
            part_case_sleeve_snap();
            // Full front Pico roof shelf, 4x 47-deg snap-clips, BOOTSEL hole, Micro-USB + zip-tie bridge (`Z = 72.5..93.5`)
            translate([-15.5, 30.5, 72.5])
                cube([31.0, 58.0, 21.5]);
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

// Ticket D: Omron `7779K62` Switch Pocket + `base_tray` Front `+X` `2x3` Wago U-Cradle & `+X` Wire Raceway
// Print Orientation: Monolithic slice sits flat on Z = 0 (ZERO supports!)
module ticket_d_switch_flag_bay() {
    // Front switch block + `+X` wire raceway + `2x3` Wago U-cradle + zip-tie tunnel (`Y = 35.8..84.8, Z = 3.5..38.0 mm`)
    translate([-6.0, -60.0, -3.5])
        intersection() {
            part_base_tray();
            translate([-23.0, 35.8, 3.5])
                cube([58.0, 49.0, 34.5]);
        }
}

if (ticket_select == "ticket_a_pico_wago_sleeve")       ticket_a_pico_wago_sleeve();
else if (ticket_select == "ticket_b_lever_core_hub")    ticket_b_lever_core_hub();
else if (ticket_select == "ticket_c_knob_24mm_arcade")  ticket_c_knob_24mm_arcade();
else if (ticket_select == "ticket_d_switch_flag_bay")   ticket_d_switch_flag_bay();
else if (ticket_select == "all_plate") {
    translate([ 58.0,  -34.0, 0]) ticket_b_lever_core_hub();
    translate([ 22.0,  -36.0, 0]) ticket_a_pico_wago_sleeve();
    translate([-48.0,   32.0, 0]) ticket_c_knob_24mm_arcade();
    translate([ 54.0,   32.0, 0]) ticket_d_switch_flag_bay();
}
