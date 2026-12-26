"""Declarative Single Source of Truth manifest for all build123d parts, assemblies, collisions, and WebGL meshes."""
from __future__ import annotations

from dataclasses import dataclass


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
    # 13 Printable Rigid STLs (unified 181.8 mm base_core + base_electronics + switch cartridges + bolt-on switch cams + pico_keeper)
    PartTargetSpec("base_core", True, 0.0, "static", "Printed_Unified_Base_Core", "#2563EBFF", 0.05, 0.50, (0.0, 0.0, 0.0)),
    PartTargetSpec("base_electronics", True, 0.0, "static", "Printed_Modular_Base_Electronics", "#0D9488FF", 0.05, 0.50, (0.0, 34.0, 0.0)),
    PartTargetSpec("switch_mount_rear", True, 0.0, "static", "Printed_Switch_Mount_Rear", "#10B981FF", 0.05, 0.45, (0.0, -14.0, 26.0)),
    PartTargetSpec("switch_mount_front", True, 0.0, "static", "Printed_Switch_Mount_Front", "#10B981FF", 0.05, 0.45, (0.0, 14.0, 26.0)),
    PartTargetSpec("switch_cam_rear", True, 0.0, "moving", "Printed_BoltOn_Switch_Cam_Rear", "#F43F5EFF", 0.05, 0.45, (-16.0, -10.0, 32.0)),
    PartTargetSpec("switch_cam_front", True, 0.0, "moving", "Printed_BoltOn_Switch_Cam_Front", "#F43F5EFF", 0.05, 0.45, (-16.0, 10.0, 32.0)),
    PartTargetSpec("pico_keeper", True, 0.0, "static", "Printed_NonConductive_Pico_Keeper", "#F59E0BFF", 0.05, 0.45, (0.0, 34.0, 22.0)),
    PartTargetSpec("detent_insert", True, 0.0, "static", "Printed_TopDrop_Detent_Insert", "#F97316FF", 0.05, 0.45, (0.0, 0.0, 18.0)),
    PartTargetSpec("lever_core", True, 0.0, "moving", "Printed_Rocker_Bronze_Pinch_Collar", "#06B6D4FF", 0.05, 0.45, (0.0, 0.0, 32.0)),
    PartTargetSpec("case_rear", True, 0.0, "static", "Printed_Clamshell_Rear_Half", "#1E293BFF", 0.08, 0.42, (0.0, -34.0, 62.0)),
    PartTargetSpec("case_front", True, 0.0, "static", "Printed_Clamshell_Front_Fastback", "#1E3A5FFF", 0.08, 0.42, (0.0, 34.0, 62.0)),
    PartTargetSpec("knob", True, 0.0, "standalone", None, "#EF4444FF", 0.05, 0.40, (0.0, 0.0, 150.0)),
    PartTargetSpec("knob_24mm_arcade", True, 0.0, "moving", "Printed_Flat_24mm_Rally_Grip", "#EF4444FF", 0.05, 0.40, (0.0, 0.0, 150.0)),
    # 24 Assembly OTS Hardware & Wire Harness STLs (GLB + Collision + Sectioning)
    PartTargetSpec("ots_simlab", False, 0.0, "static", "OTS_SimLab_40x80_Slot8_Arm", "#33415566", 0.60, 0.40, (0.0, 0.0, -28.0)),
    PartTargetSpec("ots_tnuts", False, 0.0, "static", "OTS_Free_M8_DropIn_TNuts_6x", "#D4AF37FF", 0.85, 0.25, (0.0, 0.0, -18.0)),
    PartTargetSpec("ots_pillars", False, 0.0, "static", "OTS_McMaster_5537T951_Pillars_2x", "#E2E8F0EE", 0.90, 0.20, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_detent_washers", False, 0.0, "static", "OTS_98380A133_DowelPins_2x", "#EAB308FF", 0.90, 0.20, (0.0, 0.0, 28.0)),
    PartTargetSpec("ots_yoke", False, 0.0, "moving", "OTS_McMaster_47065T259_7in8x4_Spine", "#94A3B8FF", 0.90, 0.20, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_ball_plunger", False, 0.0, "moving", "OTS_McMaster_3408A87_5in8_Plunger", "#CBD5E1FF", 0.92, 0.18, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_couplings", False, 0.0, "moving", "OTS_McMaster_50785K142_Brass_Locknuts", "#D97706FF", 0.88, 0.22, (0.0, 0.0, 44.0)),
    PartTargetSpec("ots_spring_pins", False, 0.0, "static", "OTS_McMaster_91259A621_Stop_Pins", "#334155FF", 0.90, 0.25, (0.0, 0.0, 6.0)),
    PartTargetSpec("ots_stick", False, 0.0, "moving", "OTS_McMaster_4830K138_1in4_NPTx6_304", "#F1F5F9EE", 0.92, 0.16, (0.0, 0.0, 58.0)),
    PartTargetSpec("ots_top_button", False, 0.0, "moving", "OTS_24mm_Illuminated_Arcade_Button", "#E2E8F0FF", 0.90, 0.18, (0.0, 0.0, 182.0)),
    PartTargetSpec("ots_wire_harness", False, 0.0, "moving", "OTS_22AWG_Stick_Conduit_4x", "#EF4444FF", 0.10, 0.55, (0.0, 0.0, 58.0)),
    PartTargetSpec("ots_sloop_wires", False, 0.0, "static", "OTS_22AWG_Side_Corridor_Flex_Loop_4x", "#FB7185FF", 0.10, 0.55, (0.0, 0.0, 10.0)),
    PartTargetSpec("ots_base_wires", False, 0.0, "static", "OTS_22AWG_Raceway_Switch_Trunk_4x", "#38BDF8FF", 0.10, 0.55, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_bearings", False, 0.0, "moving", "OTS_McMaster_6338K453_Bronze_Bushings", "#C88A3BFF", 0.88, 0.24, (0.0, 0.0, 32.0)),
    PartTargetSpec("ots_return_springs", False, 0.0, "standalone", "OTS_Vertical_Die_Springs_2x", "#2563EBFF", 0.50, 0.35, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_yoke_bolts", False, 0.0, "moving", "OTS_M3x16_Outboard_Spine_Keepers_2x", "#334155FF", 0.85, 0.30, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_bolts", False, 0.0, "static", "OTS_Free_M8_Rig_And_Pivot_Bolts", "#334155FF", 0.85, 0.30, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_switches", False, 0.0, "static", "OTS_V156_Roller_Switches_2x", "#18181BFF", 0.10, 0.65, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_wagos", False, 0.0, "static", "OTS_McMaster_7618K614_Euro_Strip_6P", "#F1F5F9FF", 0.10, 0.45, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico", False, 0.0, "static", "OTS_Raspberry_Pi_Pico_OnEdge", "#15803DFF", 0.15, 0.50, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico_pigtails", False, 0.0, "static", "OTS_22AWG_Pico_Pigtails_6x", "#FACC15FF", 0.10, 0.55, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_pico_screws", False, 0.0, "static", "OTS_M3x10_Pico_Keeper_Bolt_And_Nut", "#334155FF", 0.85, 0.30, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_usb_cable", False, 0.0, "static", "OTS_Micro_USB_Straight_Cable", "#18181BFF", 0.10, 0.60, (0.0, 18.0, 0.0)),
    # 6 Articulated Sub-Meshes pre-exported into cad/ots_stl/ for sub-second WebGL simulator packing
    PartTargetSpec("ots_sw_roller_f", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.25, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_sw_roller_r", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.25, (0.0, 0.0, 0.0)),
    PartTargetSpec("ots_plunger_body", False, 0.0, "standalone", None, "#CBD5E1FF", 0.92, 0.18, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_plunger_ball", False, 0.0, "standalone", None, "#F8FAFCFF", 0.95, 0.10, (0.0, 0.0, 22.0)),
    PartTargetSpec("ots_btn_bezel", False, 0.0, "standalone", None, "#CBD5E1FF", 0.90, 0.18, (0.0, 0.0, 182.0)),
    PartTargetSpec("ots_btn_cap", False, 0.0, "standalone", None, "#38BDF8FF", 0.20, 0.35, (0.0, 0.0, 186.0)),
    # 5 Parametric Metric M3 Fastener Groups (collision_check.py verifies all 19 M3 bolts/nuts!)
    PartTargetSpec("ots_hinge_bolts", False, 0.0, "static", "OTS_M3x10_Clamshell_Locks_4x", "#FBBF24FF", 0.85, 0.25, (42.0, 0.0, 12.0)),
    PartTargetSpec("ots_dovetail_bolts", False, 0.0, "static", "OTS_M3x8_Lap_And_Switch_Locks_4x", "#F472B6FF", 0.85, 0.25, (36.0, 42.0, 16.0)),
    PartTargetSpec("ots_switch_bolts", False, 0.0, "static", "OTS_M3x14_Switch_Mount_Bolts_4x", "#34D399FF", 0.85, 0.25, (32.0, 0.0, 28.0)),
    PartTargetSpec("ots_switch_cam_bolts", False, 0.0, "moving", "OTS_M3x10_Switch_Cam_Bolts_4x", "#FB7185FF", 0.85, 0.25, (-28.0, 0.0, 32.0)),
    PartTargetSpec("ots_euro_bolts", False, 0.0, "static", "OTS_M3x22_Euro_Strip_Bolts_2x", "#A78BFAFF", 0.85, 0.25, (0.0, 56.0, 26.0)),
)

PART_TARGETS_BY_NAME: dict[str, PartTargetSpec] = {t.name: t for t in PART_TARGETS}

PRINTED_STL_NAMES: tuple[str, ...] = tuple(f"{t.name}.stl" for t in PART_TARGETS if t.is_printed)

# Native B-Rep assembly label styles used by cad/b123d/exporters.py (GLB & 3MF build plates)
B123D_PART_STYLES: dict[str, tuple[str, tuple[float, float, float]]] = {
    **{t.name: (t.hex_rgba, t.explode_xyz) for t in PART_TARGETS if t.is_printed},
    "OTS_5537T951_Pillars": ("#E2E8F0EE", (0.0, 0.0, 0.0)),
    "OTS_98380A133_DowelPins": ("#EAB308FF", (0.0, 0.0, 28.0)),
    "OTS_47065T259_Yoke": ("#94A3B8FF", (0.0, 0.0, 32.0)),
    "OTS_3408A125_Plunger": ("#CBD5E1FF", (0.0, 0.0, 32.0)),
    "OTS_50785K142_Locknuts": ("#D97706FF", (0.0, 0.0, 44.0)),
    "OTS_91259A621_StopPins": ("#334155FF", (0.0, 0.0, 6.0)),
    "OTS_4830K138_Stick": ("#F1F5F9EE", (0.0, 0.0, 58.0)),
    "OTS_6338K453_Bearings": ("#C88A3BFF", (0.0, 0.0, 32.0)),
    "OTS_91259A591_PivotAxle": ("#334155FF", (0.0, 0.0, 0.0)),
    "OTS_7779K62_Switches": ("#18181BFF", (0.0, 0.0, 0.0)),
    "OTS_RaspberryPi_Pico_R3": ("#15803DFF", (0.0, 0.0, 0.0)),
}

# 42 Articulated WebGL Motion Simulator mesh groups
SIM_MESH_SPECS: tuple[SimMeshSpec, ...] = (
    SimMeshSpec("simlab", "Sim-Lab 40x80 Slot-8 Arm", "ots_simlab", "#475569", 0.38, "rig", 0.16, (0.0, 0.0, -28.0)),
    SimMeshSpec("tnuts", "Free M8 Drop-In T-Nuts (6x)", "ots_tnuts", "#EAB308", 1.00, "tnuts", 0.85, (0.0, 0.0, -18.0)),
    SimMeshSpec("pillars", "5537T951 Anodized Cheeks (2x)", "ots_pillars", "#E2E8F0", 0.94, "pillars", 0.20, (0.0, 0.0, 0.0)),
    SimMeshSpec("base_core", "Unified Low-Profile Base Core (181.8 mm)", "base_core", "#2563EB", 1.00, "fixed", 0.30, (0.0, 0.0, 0.0)),
    SimMeshSpec("base_elec", "Transverse Electronics Tray (Side USB)", "base_electronics", "#0D9488", 1.00, "fixed", 0.30, (0.0, 28.0, 0.0)),
    SimMeshSpec("sw_mount_r", "Flat-Printed Rear Switch Cartridge", "switch_mount_rear", "#10B981", 1.00, "fixed", 0.45, (0.0, -14.0, 24.0)),
    SimMeshSpec("sw_mount_f", "Flat-Printed Front Switch Cartridge", "switch_mount_front", "#10B981", 1.00, "fixed", 0.45, (0.0, 14.0, 24.0)),
    SimMeshSpec("pico_keeper", "Non-Conductive Pico Keeper Bar (PLA/PETG)", "pico_keeper", "#F59E0B", 1.00, "fixed", 0.85, (0.0, 28.0, 20.0)),
    SimMeshSpec("detent_insert", "Boltless Top-Drop Detent Insert", "detent_insert", "#F97316", 1.00, "cassette", 0.78, (0.0, 0.0, 18.0)),
    SimMeshSpec("detent_washers", "2x 98380A133 3x24mm Stainless Dowel Pins", "ots_detent_washers", "#FACC15", 1.00, "cassette_w", 1.00, (0.0, 0.0, 28.0)),
    SimMeshSpec("spring_pins", 'Hardened 3/8"×5/8" Stop/Spring Pins', "ots_spring_pins", "#334155", 1.00, "fixed", 1.00, (0.0, 0.0, 12.0)),
    SimMeshSpec("fixed_bolts", "Rig & Main Pivot M8/5/16\" Bolts", "ots_bolts", "#334155", 1.00, "fixed", 0.88, (-26.0, 0.0, 24.0)),
    SimMeshSpec("hinge_bolts", "4x M3x10 Clamshell Slide-Rail Locks", "ots_hinge_bolts", "#FBBF24", 1.00, "fixed", 1.00, (42.0, 0.0, 12.0)),
    SimMeshSpec("dovetail_bolts", "4x M3x8 + Nuts (Elec & Switch Dovetails)", "ots_dovetail_bolts", "#F472B6", 1.00, "fixed", 1.00, (36.0, 42.0, 16.0)),
    SimMeshSpec("switch_bolts", "4x M3x14 + Nuts (Omron Switches)", "ots_switch_bolts", "#34D399", 1.00, "fixed", 1.00, (32.0, 0.0, 28.0)),
    SimMeshSpec("euro_bolts", "2x M3x22 + Nuts (Euro Strip)", "ots_euro_bolts", "#A78BFA", 1.00, "fixed", 1.00, (0.0, 56.0, 26.0)),
    SimMeshSpec("sw_base", "Omron V-15G5 Switch Bodies & Flags", "ots_switches", "#18181B", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("sw_roller_f", "Front Switch Hinged Roller Lever", "ots_sw_roller_f", "#CBD5E1", 1.00, "sw_roller_f", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("sw_roller_r", "Rear Switch Hinged Roller Lever", "ots_sw_roller_r", "#CBD5E1", 1.00, "sw_roller_r", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("raceway_wires", "22AWG Open +X Switch Leads", "ots_base_wires", "#38BDF8", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("wagos", "7618K614 6-Circuit Euro Strip", "ots_wagos", "#F1F5F9", 1.00, "fixed", 0.95, (0.0, 0.0, 0.0)),
    SimMeshSpec("pico_pigtails", "22AWG Top-Edge Pico Jumpers", "ots_pico_pigtails", "#FACC15", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("pico_screws", "1x M3x10 + Nut (Pico Keeper Bar)", "ots_pico_screws", "#334155", 1.00, "fixed", 1.00, (0.0, 0.0, 0.0)),
    SimMeshSpec("usb_cable", "Micro-USB Straight Cable", "ots_usb_cable", "#18181B", 1.00, "fixed", 1.00, (0.0, 18.0, 0.0)),
    SimMeshSpec("pico", "On-Edge Raspberry Pi Pico", "ots_pico", "#16A34A", 1.00, "fixed", 0.95, (0.0, 0.0, 0.0)),
    SimMeshSpec("lever_core", "Rocker Core (Pinch Collar)", "lever_core", "#06B6D4", 1.00, "lever", 0.44, (0.0, 0.0, 22.0)),
    SimMeshSpec("sw_cam_r", "Bolt-On Rear Switch Cam (2x M3)", "switch_cam_rear", "#F43F5E", 1.00, "lever", 0.88, (-16.0, -10.0, 22.0)),
    SimMeshSpec("sw_cam_f", "Bolt-On Front Switch Cam (2x M3)", "switch_cam_front", "#F43F5E", 1.00, "lever", 0.88, (-16.0, 10.0, 22.0)),
    SimMeshSpec("switch_cam_bolts", "4x M3x10 + Nuts (Bolt-On Switch Cams)", "ots_switch_cam_bolts", "#FB7185", 1.00, "lever", 1.00, (-28.0, 0.0, 22.0)),
    SimMeshSpec("yoke_plates", "Anodized Aluminum Spine Bar", "ots_yoke", "#94A3B8", 0.95, "plate_lever", 0.34, (0.0, 0.0, 22.0)),
    SimMeshSpec("plunger_body", '5/8"-11 Steel/440C Ball Plunger', "ots_plunger_body", "#CBD5E1", 1.00, "lever", 1.00, (0.0, 0.0, 22.0)),
    SimMeshSpec("plunger_ball", 'Ø3/8" 440C Hardened Ball', "ots_plunger_ball", "#F8FAFC", 1.00, "ball", 1.00, (0.0, 0.0, 22.0)),
    SimMeshSpec("couplings", 'Brass 1/4" NPTF Hex Couplings', "ots_couplings", "#D97706", 1.00, "lever", 0.96, (0.0, 0.0, 34.0)),
    SimMeshSpec("stick", '1/4" NPTx6" 304SS Pipe Shaft', "ots_stick", "#E2E8F0", 1.00, "shaft", 0.30, (0.0, 0.0, 48.0)),
    SimMeshSpec("wire_harness", "22AWG Internal Stick Conduit (4x)", "ots_wire_harness", "#EF4444", 1.00, "wires", 1.00, (0.0, 0.0, 48.0)),
    SimMeshSpec("bearings", "Flanged Bronze Bushings (2x)", "ots_bearings", "#C88A3B", 1.00, "lever", 0.95, (0.0, 0.0, 22.0)),
    SimMeshSpec("yoke_bolts", "2x M3x16 + Nuts (Outboard Spine Keepers)", "ots_yoke_bolts", "#334155", 1.00, "lever", 0.90, (0.0, 0.0, 22.0)),
    SimMeshSpec("knob", 'Flat-Printed 24mm Rally Grip (1/4" NPT)', "knob_24mm_arcade", "#EF4444", 1.00, "knob", 0.38, (0.0, 0.0, 150.0)),
    SimMeshSpec("btn_bezel", "24mm Illuminated Arcade Switch", "ots_btn_bezel", "#CBD5E1", 1.00, "btn_body", 0.92, (0.0, 0.0, 182.0)),
    SimMeshSpec("btn_cap", "24mm Illuminated Plunger Cap", "ots_btn_cap", "#38BDF8", 1.00, "btn_cap", 1.00, (0.0, 0.0, 186.0)),
    SimMeshSpec("case_rear", "Slide-In Bolted Clamshell Rear Half", "case_rear", "#1E293B", 1.00, "case_rear", 0.22, (0.0, -34.0, 62.0)),
    SimMeshSpec("case_front", "Slide-In Bolted Clamshell Front Fastback", "case_front", "#1E3A5F", 1.00, "case_front", 0.22, (0.0, 34.0, 62.0)),
)

SIM_EXPLODE_VECTORS: dict[str, list[float]] = {
    s.sim_id: [s.explode_xyz[0], s.explode_xyz[1], s.explode_xyz[2]] for s in SIM_MESH_SPECS
}
