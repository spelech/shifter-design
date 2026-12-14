// ============================================================================
// SEQUENTIAL SIM SHIFTER — Top-Level Modular OpenSCAD Entry Point
// Modular geometry sources live in `cad/scad/*.scad`.
// ============================================================================

use <vendor/mcmaster_7618K614_mesh.scad>
use <vendor/mcmaster_3408A125_mesh.scad>
use <vendor_stl/vendor_meshes.scad>

include <scad/params.scad>
include <scad/parts_base.scad>
include <scad/parts_lever.scad>
include <scad/parts_case.scad>
include <scad/parts_knobs.scad>
include <scad/ots_mechanics.scad>
include <scad/ots_electronics_and_wiring.scad>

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
else if (part_select == "base_core_rear")        part_base_core_rear();
else if (part_select == "base_core_center")      part_base_core_center();
else if (part_select == "base_core_front")       part_base_core_front();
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
