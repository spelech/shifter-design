"""Declarative Single Source of Truth manifest for all build123d parts, assemblies, collisions, and WebGL meshes."""
from __future__ import annotations

from dataclasses import dataclass

from cad.b123d import params as P


@dataclass(frozen=True)
class PartTargetSpec:
    """Master specification for a build123d printable STL or OTS hardware target."""

    name: str
    is_printed: bool
    asm_z_offset: float = 0.0
    kinematic_group: str = "standalone"  # "static" | "moving" | "standalone"
    glb_node_name: str | None = None
    hex_rgba: str = "#94A3B8FF"
    metallic: float = 0.05
    roughness: float = 0.50
    explode_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0)


@dataclass(frozen=True)
class SimMeshSpec:
    """Articulated WebGL motion simulator mesh specification pointing to a PartTargetSpec."""

    sim_id: str
    label: str
    target_name: str
    color: str
    alpha: float
    group: str
    alpha_xray: float
    explode_xyz: tuple[float, float, float]


PART_TARGETS: tuple[PartTargetSpec, ...] = (
    # 13 Rigid CF-PLA Printable STLs
    PartTargetSpec("base_core", True, 0.0, "standalone", None, "#2563EBFF", 0.05, 0.50, (0.0, 0.0, 0.0)),
    PartTargetSpec("base_core_rear", True, 0.0, "static", "Printed_Modular_Base_Core_Rear", "#2563EBFF", 0.05, 0.50, (0.0, -14.0, 0.0)),
    PartTargetSpec("base_core_center", True, 0.0, "static", "Printed_Modular_Base_Core_Center", "#7C3AEDFF", 0.05, 0.50, (0.0, 0.0, 0.0)),
    PartTargetSpec("base_core_front", True, 0.0, "static", "Printed_Modular_Base_Core_Front", "#0891B2FF", 0.05, 0.50, (0.0, 14.0, 0.0)),
    PartTargetSpec("base_electronics", True, 0.0, "static", "Printed_Modular_Base_Electronics", "#0D9488FF", 0.05, 0.50, (0.0, 34.0, 0.0)),
    PartTargetSpec("switch_cartridge_front", True, P.MOD_SW_Z0, "static", "Printed_Switch_Cartridge_Front", "#D97706FF", 0.05, 0.50, (0.0, 0.0, 18.0)),
    PartTargetSpec("switch_cartridge_rear", True, P.MOD_SW_Z0, "static", "Printed_Switch_Cartridge_Rear", "#EA580CFF", 0.05, 0.50, (0.0, 0.0, 18.0)),
    PartTargetSpec("detent_insert", True, 0.0, "static", "Printed_TopDrop_Detent_Insert", "#F97316FF", 0.05, 0.45, (0.0, 0.0, 18.0)),
    PartTargetSpec("lever_core", True, 0.0, "moving", "Printed_Rocker_Bronze_Pinch_Collar", "#06B6D4FF", 0.05, 0.45, (0.0, 0.0, 32.0)),
    PartTargetSpec("case_rear", True, 0.0, "static", "Printed_Clamshell_Rear_Half", "#1E293BFF", 0.08, 0.42, (0.0, -34.0, 62.0)),
    PartTargetSpec("case_front", True, 0.0, "static", "Printed_Clamshell_Front_Fastback", "#1E3A5FFF", 0.08, 0.42, (0.0, 34.0, 62.0)),
    PartTargetSpec("knob", True, 0.0, "moving", "Printed_Clean_Barrel_Knob_NPT", "#EF4444FF", 0.05, 0.40, (0.0, 0.0, 150.0)),
    PartTargetSpec("knob_24mm_arcade", True, 0.0, "standalone", None, "#EF4444FF", 0.05, 0.40, (0.0, 0.0, 150.0)),
    # 24 Assembly OTS Hardware & Wire Harness STLs (GLB + Collision + Sectioning)
    PartTargetSpec("ots_simlab", False, 0.0, "static", "OTS_SimLab_40x80_Slot8_Arm", "#33415566", 0.60, 0.40, (0.0, 0.0, -28.0)),
    PartTargetSpec("ots_tnuts", False, 0.0, "static", "OTS_Free_M8_DropIn_TNuts_6x", "#D4AF37FF", 0.85, 0.25, (0.0, 0.0, -18.0)),
    PartTargetSpec("ots_pillars", False, 0.0, "static", "OTS_McMaster_5537T951_Pillars_2x", "#E2E8F0EE", 0.90, 0.20, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_detent_washers", False, 0.0, "static", "OTS_Grade8_10SAE_Washers_3x", "#EAB308FF", 0.90, 0.20, (0.0, 0.0, 28.0)),
    PartTargetSpec("ots_yoke", False, 0.0, "moving", "OTS_McMaster_47065T259_7in8x4_Spine", "#94A3B8FF", 0.90, 0.20, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_ball_plunger", False, 0.0, "moving", "OTS_McMaster_3408A87_5in8_Plunger", "#CBD5E1FF", 0.92, 0.18, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_couplings", False, 0.0, "moving", "OTS_McMaster_50785K92_Brass_Couplings", "#D97706FF", 0.88, 0.22, (0.0, 0.0, 44.0)),
    PartTargetSpec("ots_spring_pins", False, 0.0, "static", "OTS_McMaster_91259A617_Shoulder_Pins", "#334155FF", 0.90, 0.25, (0.0, 0.0, 6.0)),
    PartTargetSpec("ots_stick", False, 0.0, "moving", "OTS_McMaster_4830K138_1in4_NPTx6_304", "#F1F5F9EE", 0.92, 0.16, (0.0, 0.0, 58.0)),
    PartTargetSpec("ots_top_button", False, 0.0, "moving", "OTS_19mm_Flush_Stainless_Button", "#E2E8F0FF", 0.90, 0.18, (0.0, 0.0, 182.0)),
    PartTargetSpec("ots_wire_harness", False, 0.0, "moving", "OTS_20AWG_Stick_Conduit_Pair", "#EF4444FF", 0.10, 0.55, (0.0, 0.0, 58.0)),
    PartTargetSpec("ots_sloop_wires", False, 0.0, "standalone", "OTS_20AWG_Side_Corridor_Flex_Loop", "#FB7185FF", 0.10, 0.55, (0.0, 0.0, 10.0)),
    PartTargetSpec("ots_base_wires", False, 0.0, "static", "OTS_20AWG_Raceway_Switch_Trunk", "#38BDF8FF", 0.10, 0.55, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_bearings", False, 0.0, "moving", "OTS_McMaster_6338K453_Bronze_Bushings", "#C88A3BFF", 0.88, 0.24, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_return_springs", False, 0.0, "standalone", "OTS_Vertical_Die_Springs_2x", "#2563EBFF", 0.50, 0.35, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_yoke_bolts", False, 0.0, "moving", "OTS_1in4_20_Spine_Bolts_2x", "#334155FF", 0.85, 0.30, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_stop_bolts", False, 0.0, "static", "OTS_1in4_20_Steel_HardStop_Bolts_2x", "#F59E0BFF", 0.88, 0.25, (0.0, 0.0, 12.0)),
    PartTargetSpec("ots_bolts", False, 0.0, "static", "OTS_Free_M8_Rig_And_Pivot_Bolts", "#334155FF", 0.85, 0.30, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_switches", False, 0.0, "static", "OTS_V156_Roller_Switches_2x", "#18181BFF", 0.10, 0.65, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_wagos", False, 0.0, "static", "OTS_McMaster_7618K614_Euro_Strip_6P", "#F1F5F9FF", 0.10, 0.45, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico", False, 0.0, "static", "OTS_Raspberry_Pi_Pico_OnEdge", "#15803DFF", 0.15, 0.50, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico_pigtails", False, 0.0, "static", "OTS_22AWG_Pico_Pigtails_6x", "#FACC15FF", 0.10, 0.55, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico_screws", False, 0.0, "static", "OTS_M3x8_Pico_Keeper_Screws_2x", "#334155FF", 0.85, 0.30, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_usb_cable", False, 0.0, "static", "OTS_Micro_USB_Straight_Cable", "#18181BFF", 0.10, 0.60, (0.0, 18.0, 0.0)),
    # 6 Articulated Sub-Meshes pre-exported into cad/ots_stl/ for sub-second WebGL simulator packing
    PartTargetSpec("ots_sw_roller_f", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.25, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_sw_roller_r", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.25, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_plunger_body", False, 0.0, "standalone", None, "#CBD5E1FF", 0.92, 0.18, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_plunger_ball", False, 0.0, "standalone", None, "#F8FAFCFF", 0.95, 0.10, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_btn_bezel", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.18, (0.0, 0.0, 182.0)),
    PartTargetSpec("ots_btn_cap", False, 0.0, "standalone", None, "#38BDF8FF", 0.20, 0.35, (0.0, 0.0, 186.0)),
    # 4 Parametric Metric M3 Fastener Groups (zero-interference B-Rep verified)
    PartTargetSpec("ots_hinge_bolts", False, 0.0, "standalone", None, "#FBBF24FF", 0.85, 0.25, (42.0, 0.0, 12.0)),
    PartTargetSpec("ots_dovetail_bolts", False, 0.0, "standalone", None, "#F472B6FF", 0.85, 0.25, (36.0, 42.0, 16.0)),
    PartTargetSpec("ots_switch_bolts", False, 0.0, "standalone", None, "#34D399FF", 0.85, 0.25, (32.0, 0.0, 28.0)),
    PartTargetSpec("ots_euro_bolts", False, 0.0, "standalone", None, "#A78BFAFF", 0.85, 0.25, (0.0, 56.0, 26.0)),
    # 2 Clamshell Seam Magnet Groups (8x genuine McMaster 5862K103 N52 1/4"x1/8" disc magnets)
    PartTargetSpec("ots_case_magnets_rear", False, 0.0, "static", "OTS_McMaster_5862K103_Magnets_Rear", "#E2E8F0FF", 0.94, 0.14, (0.0, -34.0, 62.0)),
    PartTargetSpec("ots_case_magnets_front", False, 0.0, "static", "OTS_McMaster_5862K103_Magnets_Front", "#E2E8F0FF", 0.94, 0.14, (0.0, 34.0, 62.0)),
)

PART_TARGETS_BY_NAME: dict[str, PartTargetSpec] = {t.name: t for t in PART_TARGETS}

PRINTED_STL_NAMES: tuple[str, ...] = tuple(f"{t.name}.stl" for t in PART_TARGETS if t.is_printed)

# Native B-Rep assembly label styles used by cad/b123d/exporters.py (GLB & 3MF build plates)
B123D_PART_STYLES: dict[str, tuple[str, tuple[float, float, float]]] = {
    **{t.name: (t.hex_rgba, t.explode_xyz) for t in PART_TARGETS if t.is_printed},
    "OTS_5537T951_Pillars": ("#E2E8F0EE", (0.0, 0.0, 0.0)),
    "OTS_98023A114_DetentWashers": ("#EAB308FF", (0.0, 0.0, 28.0)),
    "OTS_47065T259_Yoke": ("#94A3B8FF", (0.0, 0.0, 32.0)),
    "OTS_3408A125_Plunger": ("#CBD5E1FF", (0.0, 0.0, 32.0)),
    "OTS_50785K92_Couplings": ("#D97706FF", (0.0, 0.0, 44.0)),
    "OTS_91259A617_SpringPins": ("#334155FF", (0.0, 0.0, 6.0)),
    "OTS_4830K138_Stick": ("#F1F5F9EE", (0.0, 0.0, 58.0)),
    "OTS_6338K453_Bearings": ("#C88A3BFF", (0.0, 0.0, 32.0)),
    "OTS_91259A591_PivotAxle": ("#334155FF", (0.0, 0.0, 0.0)),
    "OTS_7779K62_Switches": ("#18181BFF", (0.0, 0.0, 0.0)),
    "OTS_RaspberryPi_Pico_R3": ("#15803DFF", (0.0, 0.0, 0.0)),
    "OTS_5862K103_Magnets_Rear": ("#E2E8F0FF", (0.0, -34.0, 62.0)),
    "OTS_5862K103_Magnets_Front": ("#E2E8F0FF", (0.0, 34.0, 62.0)),
}

# 43 Articulated WebGL Motion Simulator mesh groups
SIM_MESH_SPECS: tuple[SimMeshSpec, ...] = (
    SimMeshSpec("simlab", "Sim-Lab 40x80 Slot-8 Arm", "ots_simlab", "#475569", 0.38, "rig", 0.16, (0.0, 0.0, -28.0)),
    SimMeshSpec("tnuts", "Free M8 Drop-In T-Nuts (6x)", "ots_tnuts", "#EAB308", 1.00, "tnuts", 0.85, (0.0, 0.0, -18.0)),
    SimMeshSpec("pillars", "5537T951 Anodized Cheeks (2x)", "ots_pillars", "#E2E8F0", 0.94, "pillars", 0.20, (0.0, 0.0, 0.0)),
    SimMeshSpec("base_core_rear", "Modular Base Core Rear (37g)", "base_core_rear", "#2563EB", 1.00, "fixed", 0.30, (0.0, -14.0, 0.0)),
    SimMeshSpec("base_core_ctr", "Modular Base Core Center (12g)", "base_core_center", "#7C3AED", 1.00, "fixed", 0.30, (0.0, 0.0, 0.0)),
    SimMeshSpec("base_core_front", "Modular Base Core Front (39g)", "base_core_front", "#0891B2", 1.00, "fixed", 0.30, (0.0, 14.0, 0.0)),
    SimMeshSpec("base_elec", "Front Electronics Tray (Hinge Lugs)", "base_electronics", "#0D9488", 1.00, "fixed", 0.30, (0.0, 28.0, 0.0)),
    SimMeshSpec("sw_cart_f", "Front Switch Cartridge", "switch_cartridge_front", "#D97706", 1.00, "fixed", 0.45, (0.0, 0.0, 18.0)),
    SimMeshSpec("sw_cart_r", "Rear Switch Cartridge", "switch_cartridge_rear", "#EA580C", 1.00, "fixed", 0.45, (0.0, 0.0, 18.0)),
    SimMeshSpec("detent_insert", "Top-Drop Bolt-In Detent Insert", "detent_insert", "#F97316", 1.00, "cassette", 0.78, (0.0, 0.0, 18.0)),
    SimMeshSpec("detent_washers", "3x #10 SAE Grade-8 Washers", "ots_detent_washers", "#FACC15", 1.00, "cassette_w", 1.00, (0.0, 0.0, 28.0)),
    SimMeshSpec("spring_pins", 'Hardened 3/8" Steel Spring Pins', "ots_spring_pins", "#334155", 1.00, "fixed", 1.00, (0.0, 0.0, 12.0)),
    SimMeshSpec("stop_bolts", '2x 1/4"-20 Steel Hard-Stop Bolts', "ots_stop_bolts", "#F59E0B", 1.00, "fixed", 1.00, (0.0, 0.0, 10.0)),
    SimMeshSpec("fixed_bolts", "Rig & Main Pivot M8/5/16\" Bolts", "ots_bolts", "#334155", 1.00, "fixed", 0.88, (-26.0, 0.0, 24.0)),
    SimMeshSpec("hinge_bolts", "4x M3x10 Clamshell Hinge Bolts", "ots_hinge_bolts", "#FBBF24", 1.00, "fixed", 1.00, (42.0, 0.0, 12.0)),
    SimMeshSpec("dovetail_bolts", "M3x8/M3x12 + Nuts (Elec Dovetail)", "ots_dovetail_bolts", "#F472B6", 1.00, "fixed", 1.00, (36.0, 42.0, 16.0)),
    SimMeshSpec("switch_bolts", "4x M3x18 + Nuts (Omron Switches)", "ots_switch_bolts", "#34D399", 1.00, "fixed", 1.00, (32.0, 0.0, 28.0)),
    SimMeshSpec("euro_bolts", "2x M3x20 + Nuts (Euro Strip)", "ots_euro_bolts", "#A78BFA", 1.00, "fixed", 1.00, (0.0, 56.0, 26.0)),
    SimMeshSpec("sw_base", "Omron V-15G5 Switch Bodies & Flags", "ots_switches", "#18181B", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("sw_roller_f", "Front Switch Hinged Roller Lever", "ots_sw_roller_f", "#CBD5E1", 1.00, "sw_roller_f", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("sw_roller_r", "Rear Switch Hinged Roller Lever", "ots_sw_roller_r", "#CBD5E1", 1.00, "sw_roller_r", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("raceway_wires", "22AWG Base Switch Leads", "ots_base_wires", "#38BDF8", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("wagos", "7618K614 6-Circuit Euro Strip", "ots_wagos", "#F1F5F9", 1.00, "fixed", 0.95, (0.0, 0.0, 0.0)),
    SimMeshSpec("pico_pigtails", "22AWG Top-Edge Pico Jumpers", "ots_pico_pigtails", "#FACC15", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("pico_screws", "2x M3x8 Horizontal Pico Keepers", "ots_pico_screws", "#334155", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("usb_cable", "Micro-USB Straight Cable", "ots_usb_cable", "#18181B", 1.00, "fixed", 1.00, (0.0, 18.0, 0.0)),
    SimMeshSpec("pico", "On-Edge Raspberry Pi Pico", "ots_pico", "#16A34A", 1.00, "fixed", 0.95, (0.0, 0.0, 0.0)),
    SimMeshSpec("lever_core", "Rocker Core (Pinch Collar + Cam)", "lever_core", "#06B6D4", 1.00, "lever", 0.44, (0.0, 0.0, 22.0)),
    SimMeshSpec("yoke_plates", "Anodized Aluminum Spine Bar", "ots_yoke", "#94A3B8", 0.95, "plate_lever", 0.34, (0.0, 0.0, 22.0)),
    SimMeshSpec("plunger_body", '5/8"-11 Steel/440C Ball Plunger', "ots_plunger_body", "#CBD5E1", 1.00, "lever", 1.00, (0.0, 0.0, 22.0)),
    SimMeshSpec("plunger_ball", 'Ø3/8" 440C Hardened Ball', "ots_plunger_ball", "#F8FAFC", 1.00, "ball", 1.00, (0.0, 0.0, 22.0)),
    SimMeshSpec("couplings", 'Brass 1/4" NPTF Hex Couplings', "ots_couplings", "#D97706", 1.00, "lever", 0.96, (0.0, 0.0, 34.0)),
    SimMeshSpec("stick", '1/4" NPTx6" 304SS Pipe Shaft', "ots_stick", "#E2E8F0", 1.00, "shaft", 0.30, (0.0, 0.0, 48.0)),
    SimMeshSpec("wire_harness", "20AWG Internal Stick Conduit Pair", "ots_wire_harness", "#EF4444", 1.00, "wires", 1.00, (0.0, 0.0, 48.0)),
    SimMeshSpec("bearings", "Flanged Bronze Bushings (2x)", "ots_bearings", "#C88A3B", 1.00, "lever", 0.95, (0.0, 0.0, 22.0)),
    SimMeshSpec("yoke_bolts", '1/4"-20 Spine Clamp Bolts', "ots_yoke_bolts", "#334155", 1.00, "lever", 0.90, (0.0, 0.0, 22.0)),
    SimMeshSpec("knob", 'Clean Barrel Knob (1/4" NPT)', "knob", "#EF4444", 1.00, "knob", 0.38, (0.0, 0.0, 150.0)),
    SimMeshSpec("btn_bezel", "19mm Flush Stainless Switch", "ots_btn_bezel", "#CBD5E1", 1.00, "btn_body", 0.92, (0.0, 0.0, 182.0)),
    SimMeshSpec("btn_cap", "Momentary Thumb Cap", "ots_btn_cap", "#38BDF8", 1.00, "btn_cap", 1.00, (0.0, 0.0, 186.0)),
    SimMeshSpec("case_rear", "Hinged Clamshell Rear Half", "case_rear", "#1E293B", 1.00, "case_rear", 0.22, (0.0, -34.0, 62.0)),
    SimMeshSpec("case_front", "Hinged Clamshell Front Fastback", "case_front", "#1E3A5F", 1.00, "case_front", 0.22, (0.0, 34.0, 62.0)),
    SimMeshSpec("case_magnets_rear", '4x 5862K103 Rear Seam Magnets', "ots_case_magnets_rear", "#E2E8F0", 1.00, "case_rear", 0.85, (0.0, -34.0, 62.0)),
    SimMeshSpec("case_magnets_front", '4x 5862K103 Front Seam Magnets', "ots_case_magnets_front", "#E2E8F0", 1.00, "case_front", 0.85, (0.0, 34.0, 62.0)),
)

SIM_EXPLODE_VECTORS: dict[str, list[float]] = {
    s.sim_id: [s.explode_xyz[0], s.explode_xyz[1], s.explode_xyz[2]] for s in SIM_MESH_SPECS
}
