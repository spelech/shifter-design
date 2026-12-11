// ============================================================================
// Printable Pre-Flight Fit Tickets (< 20 g total, ~40 min on Prusa MK3.5S)
// Inherits live production geometry from `sequential_shifter.scad` (zero drift).
// ============================================================================
include <sequential_shifter.scad>

part_select = "none";
ticket_select = "all_plate"; // [all_plate, ticket_a_pico_wago_sleeve, ticket_b_lever_core_hub, ticket_c_knob_24mm_arcade, ticket_d_switch_flag_bay]

// Ticket A: `base_tray` Integrated On-Edge Pi Pico Card-Slot Cradle + Micro-USB Nose + Bolt-Down `7618K614` Euro Strip Pad
// Print Orientation: Flat on Z = 0 (`Y = 79.2..138.0, Z = 0.0..34.0 mm` incl. bottom captive M3 bridges, ZERO supports!)
module ticket_a_pico_wago_sleeve() {
    translate([-4.3, -108.6, 0.0])
        intersection() {
            part_base_tray();
            translate([-26.0, 79.2, -0.1])
                cube([60.6, 58.8, 34.2]);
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

// Ticket D: Omron `7779K62` Switch Pocket + `7820K11` Flag Bays + `base_tray` `+X` Switch-Wire Raceway
// Print Orientation: Monolithic slice sits flat on Z = 0 (ZERO supports!)
module ticket_d_switch_flag_bay() {
    // Front switch block + captive M3 nut slots + bottom/side flag bays + `+X` wire raceway (`Y = 35.8..66.4, Z = 3.5..32.5 mm`)
    translate([-6.0, -51.1, -3.5])
        intersection() {
            part_base_tray();
            translate([-23.0, 35.8, 3.5])
                cube([58.0, 30.6, 29.0]);
        }
}

// Ticket E: 4-Piece Modular Base Dovetail + `+X` M3 Side-Lock Test Coupon (`~10 g`, 0 supports!)
// Slices live `base_core` Dovetail #2 + mating `base_electronics` socket & `+X` flush M3 side-lock bore side-by-side flat on Z = 0.
module ticket_e_base_dovetail_joint() {
    // Male dovetail coupon from `base_core` (`X = 12..34.5, Y = 78.5..92.0`)
    translate([-26.0, -85.0, 0.0])
        intersection() {
            part_base_core();
            translate([12.0, 78.5, -0.1])
                cube([22.6, 13.5, 12.2]);
        }
    // Female dovetail + flush M3 side-lock coupon from `base_electronics` (`X = 12..34.5, Y = 83.8..95.0`)
    translate([4.0, -89.4, 0.0])
        intersection() {
            part_base_electronics();
            translate([12.0, 83.8, -0.1])
                cube([22.6, 11.2, 12.2]);
        }
}

if (ticket_select == "ticket_a_pico_wago_sleeve")       ticket_a_pico_wago_sleeve();
else if (ticket_select == "ticket_b_lever_core_hub")    ticket_b_lever_core_hub();
else if (ticket_select == "ticket_c_knob_24mm_arcade")  ticket_c_knob_24mm_arcade();
else if (ticket_select == "ticket_d_switch_flag_bay")   ticket_d_switch_flag_bay();
else if (ticket_select == "ticket_e_base_dovetail_joint") ticket_e_base_dovetail_joint();
else if (ticket_select == "all_plate") {
    translate([-12.0,  -38.0, 0]) ticket_b_lever_core_hub();
    translate([ 36.0,  -38.0, 0]) ticket_a_pico_wago_sleeve();
    translate([-42.0,   32.0, 0]) ticket_c_knob_24mm_arcade();
    translate([ 42.0,   32.0, 0]) ticket_d_switch_flag_bay();
    translate([  0.0,   72.0, 0]) ticket_e_base_dovetail_joint();
}
