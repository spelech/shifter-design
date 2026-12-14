#!/usr/bin/env python3
"""
Generate step-by-step PNG illustrations and loopable animated GIFs directly
from the verified OpenSCAD CAD model for Sequential Sim Shifter v6.3 (Assembly-Verified).
"""
from __future__ import annotations

import concurrent.futures
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from cad.openscad_cli import openscad_cmd

REPO = Path(__file__).resolve().parent.parent
CAD_DIR = REPO / "cad"
SCAD_FILE = CAD_DIR / "sequential_shifter.scad"
TPU_SCAD = CAD_DIR / "tpu_addons.scad"
ASSETS_DIR = REPO / "docs" / "assembly_assets"


def render_scad_snippet(scad_body: str, out_png: Path, camera: str, size: tuple[int, int] = (1200, 850), fn: int = 36) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "scene.scad"
        sp.write_text(
            f'include <{SCAD_FILE}>\ninclude <{TPU_SCAD}>\npart_select="none";\naddon_select="none";\n$fn={fn};\n{scad_body}\n',
            encoding="utf-8",
        )
        subprocess.run(
            openscad_cmd(
                f"--imgsize={size[0]},{size[1]}",
                "--colorscheme=Tomorrow Night",
                f"--camera={camera.replace(' ', '')}",
                "--projection=p",
                "-o", str(out_png),
                str(sp),
            ),
            check=True,
            capture_output=True,
            text=True,
        )


def stamp_banner(img_path: Path, step_badge: str, subtitle: str) -> None:
    im = Image.open(img_path).convert("RGBA")
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = im.size
    bar_h = max(56, int(h * 0.105))
    draw.rectangle([(0, 0), (w, bar_h)], fill=(15, 23, 42, 226))
    draw.rectangle([(0, bar_h - 2), (w, bar_h)], fill=(56, 189, 248, 235))
    try:
        font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(13, int(bar_h * 0.30)))
        font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(10, int(bar_h * 0.21)))
    except Exception:
        font_b = ImageFont.load_default()
        font_s = ImageFont.load_default()

    draw.text((16, int(bar_h * 0.12)), step_badge, fill=(56, 189, 248, 255), font=font_b)
    draw.text((16, int(bar_h * 0.56)), subtitle, fill=(226, 232, 240, 255), font=font_s)
    out = Image.alpha_composite(im, overlay).convert("RGB")
    out.save(img_path, format="PNG", optimize=True)


def save_gif(frame_paths: list[Path], durations_ms: list[int], out_gif: Path) -> None:
    frames_rgb = [Image.open(p).convert("RGB") for p in frame_paths]
    master = frames_rgb[0].quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal_frames = [master] + [
        im.quantize(palette=master, dither=Image.Dither.NONE) for im in frames_rgb[1:]
    ]
    pal_frames[0].save(
        out_gif,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations_ms,
        loop=0,
        optimize=True,
    )


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------------------------------
    # 1. Six Crisp High-Res Static Step Illustrations (1200x850)
    # -------------------------------------------------------------------------
    static_jobs = [
        (
            "step_01_base_and_stops.png",
            "0,-8,30,62,0,36,470",
            "STEP 1 · BASE TRAY, 3/8\" STEEL PINS & HARD STOPS",
            "Drop 2x 91259A617 3/8\" steel pins + 85A shims @ Y=±29mm; 2x 1/4\"-20 nylocs + stop screws + 95A caps @ Y=±46.2mm",
            """
            color([0.15, 0.39, 0.92]) part_base_tray();
            ots_spring_pins();
            installed_tpu_addons_v62();
            ots_stop_bolts();
            for (sy = [-1, 1]) {
                yc = sy * sw_y;
                color([0.12, 0.12, 0.14]) translate([sw_x_off - sw_len/2, yc - sw_w/2, sw_z_bot]) cube([sw_len, sw_w, sw_h]);
                color([0.75, 0.78, 0.82]) translate([sw_roller_x, yc, sw_roller_z]) rotate([90, 0, 0]) cylinder(d=sw_roller_d, h=4.4, center=true);
            }
            translate([0, 0, 26]) ots_return_springs(0);
            """,
        ),
        (
            "step_02_rig_and_cheeks.png",
            "0, -6, 26, 63, 0, 36, 560",
            "STEP 2 · 40x80 RIG T-NUTS & 5537T951 CHEEKS",
            "Slide 6x free M8 T-nuts into Sim-Lab 40x80 slots; bolt base_tray (rear M8) & 2x 5537T951 anodized cheeks",
            """
            ots_simlab();
            ots_tnuts();
            color([0.15, 0.39, 0.92]) part_base_tray();
            installed_tpu_addons_v62();
            ots_stop_bolts();
            for (sx=[-1,1]) translate([sx*22, 0, 0]) ots_pillars_single(sx);
            module ots_pillars_single(sx) {
                intersection() { ots_pillars(); translate([sx>0?0:-50, -60, -90]) cube([50, 120, 200]); }
            }
            """,
        ),
        (
            "step_03_lever_core_cutaway.png",
            "0,0,58,66,0,34,440",
            "STEP 3 · LEVER CORE, BRONZE BUSHINGS & PINCH COLLAR",
            "Seat 2x 6338K453 bronze bushings (±X), drop brass hex into slotted M3 pinch collar, lock 4\" spine + plunger",
            """
            color([0.02, 0.71, 0.83, 0.50]) part_lever_core();
            ots_bearings();
            ots_ball_plunger(0);
            ots_yoke();
            ots_yoke_bolts();
            intersection() { union() { ots_couplings(); ots_stick(); } translate([-20, -20, 65]) cube([40, 40, 75]); }
            intersection() { ots_wire_harness(); translate([-25, -30, 50]) cube([50, 60, 90]); }
            """,
        ),
        (
            "step_04_pivot_bolt_stackup.png",
            "0, 0, 52, 65, 0, 32, 480",
            "STEP 4 · PRECISION 5/16\" SHOULDER-SCREW PIVOT",
            "Lower rocker onto die springs; slide 91259A591 5/16\" x 2\" ground shoulder screw through bronze bushings + 1/4\"-20 nyloc",
            """
            color([0.15, 0.39, 0.92, 0.45]) part_base_tray();
            ots_return_springs(0);
            ots_stop_bolts();
            color([0.02, 0.71, 0.83, 0.65]) part_lever_core();
            ots_yoke();
            ots_bearings();
            color([0.85, 0.88, 0.92, 0.38]) ots_pillars();
            translate([-36, 0, pivot_z]) rotate([0,90,0]) color([0.92, 0.72, 0.18]) cylinder(d=7.94, h=50.8);
            """,
        ),
        (
            "step_05_cassette_and_preload.png",
            "0, 8, 22, 63, 0, 40, 490",
            "STEP 5 · TOP-DROP BOLT-IN DETENT INSERT & TUNE",
            "CA-glue 3x #10 Grade-8 washers into detent_insert, drop into base_tray, bolt 2x flush M3x8 SHCS + tune plunger",
            """
            ots_simlab();
            color([0.15, 0.39, 0.92, 0.55]) part_base_tray();
            translate([0, 0, 18]) {
                color([0.98, 0.45, 0.09]) part_detent_insert();
                ots_detent_washers();
            }
            color([0.02, 0.71, 0.83, 0.55]) part_lever_core();
            ots_ball_plunger(0);
            """,
        ),
        (
            "step_06_case_and_knob.png",
            "0, 0, 108, 64, 0, 38, 760",
            "STEP 6 · CASE SLEEVE, KNOB & TOP BUTTON",
            "Slide case_sleeve down over stick (4x flush M3x10 SHCS @ Y=±29mm); slide knob onto upper hex & lock M3 SHCS",
            """
            full_assembly(0, 0, true);
            """,
        ),
    ]

    # -------------------------------------------------------------------------
    # 2. Animated GIF 1: `lever_core` Step-by-Step Build Sequence (18 Frames)
    # -------------------------------------------------------------------------
    gif1_frames = []
    gif1_durs = []
    # Normalized timeline t in [0..17]
    for i in range(18):
        # Stage progression:
        # 0..3:  6338K453 bronze bushings slide in from ±20 mm -> 0
        # 4..6:  5/8"-11 captive nut slides in from X=+28 -> 0
        # 7..9:  3408A87 plunger + jam nut thread up from Z=-22 -> 0
        # 10..12: 47065T259 4" bar slides in from Y=+85 -> 0
        # 13..15: 1/4"-20 nylocs (-X) + screws (from below) seat
        # 16..17: 4830K138 stick + wire harness seat (hold final frame)
        brg_dx = max(0.0, (3 - i) / 3.0) * 18.0 if i <= 3 else 0.0
        nut_dx = max(0.0, (6 - i) / 3.0) * 26.0 if 4 <= i <= 6 else (40.0 if i < 4 else 0.0)
        pl_dz  = -max(0.0, (9 - i) / 3.0) * 22.0 if 7 <= i <= 9 else (-40.0 if i < 7 else 0.0)
        bar_dy = max(0.0, (12 - i) / 3.0) * 85.0 if 10 <= i <= 12 else (999.0 if i < 10 else 0.0)
        blt_t  = max(0.0, (15 - i) / 3.0) if 13 <= i <= 15 else (999.0 if i < 13 else 0.0)
        stk_dz = max(0.0, (17 - i) / 2.0) * 28.0 if i >= 16 else 999.0

        badge = (
            "1/6 · SEAT 2x BRONZE BUSHINGS (±X)" if i <= 3 else
            "2/6 · SLIDE 5/8\"-11 NUT INTO +X POCKET" if i <= 6 else
            "3/6 · THREAD BALL PLUNGER + JAM NUT" if i <= 9 else
            "4/6 · SLIDE 4\" ALUMINUM SPINE THROUGH SLOT" if i <= 12 else
            "5/6 · LOCK 2x 1/4\"-20 SCREWS & NYLOCS" if i <= 15 else
            "6/6 · CLAMP BRASS HEX COLLAR + FEED WIRE"
        )

        parts_scad = ['color([0.02, 0.71, 0.83, 0.56]) part_lever_core();']
        parts_scad.append(f"""
            color([0.78, 0.56, 0.24])
            for (sx=[-1,1]) translate([sx*{brg_dx:.2f}, 0, 0])
                intersection() {{ ots_bearings(); translate([sx>0?0:-40, -20, 40]) cube([40, 40, 40]); }}
        """)
        if i >= 4:
            parts_scad.append(f'color([0.85, 0.68, 0.22]) translate([{nut_dx:.2f}, 0, 21.5]) cylinder(d=27.2, h=9.53, $fn=6);')
        if i >= 7:
            parts_scad.append(f"""
                translate([0, 0, {pl_dz:.2f}]) {{
                    color([0.28, 0.30, 0.35]) translate([0,0,4.85]) cylinder(d=15.88, h=25.0);
                    color([0.85, 0.68, 0.22]) translate([0,0,9.5]) cylinder(d=27.2, h=6.8, $fn=6);
                    color([0.96, 0.98, 1.00]) translate([0,0,7.86]) sphere(d=ball_d);
                }}
            """)
        if i >= 10:
            parts_scad.append(f'translate([0, {bar_dy:.2f}, 0]) ots_yoke();')
        if i >= 13:
            parts_scad.append(f"""
                for (sy=[-1,1]) {{
                    yc = sy * 12.70;
                    color([0.22, 0.25, 0.30]) translate([0, yc, -{blt_t*18.0:.2f}]) {{
                        translate([0,0,48.4]) cylinder(d=6.35, h=12.7);
                        translate([0,0,45.2]) cylinder(d=13.5, h=3.2);
                    }}
                    color([0.92, 0.68, 0.16]) translate([{-blt_t*15.0:.2f}, yc + sy*{blt_t*10.5:.2f}, 54.05])
                        cylinder(d=12.7, h=7.95, $fn=6);
                }}
            """)
        if i >= 16:
            parts_scad.append(f'translate([0, 0, {stk_dz:.2f}]) intersection() {{ union() {{ ots_couplings(); ots_stick(); ots_wire_harness(); }} translate([-25,-30,50]) cube([50,60,90]); }}')

        gif1_frames.append((f"gif1_f{i:02d}.png", "0,0,56,65,0,34,440", badge, "lever_core + 50785K92 Brass Hex Build", "\n".join(parts_scad)))
        gif1_durs.append(900 if i in (3, 6, 9, 12, 15, 17) else 180)

    # -------------------------------------------------------------------------
    # 3. Animated GIF 2: X-Ray Shift Cycle (-13.4° <-> 0° <-> +13.4°) (16 Frames)
    # -------------------------------------------------------------------------
    gif2_frames = []
    gif2_durs = []
    angles = [0.0, 4.5, 9.0, 11.5, 12.94, 13.40, 11.5, 6.0, 0.0, -4.5, -9.0, -11.5, -12.94, -13.40, -11.5, -6.0]
    for i, ang in enumerate(angles):
        state_lbl = (
            f"HARD STOP ({ang:+.1f}°) · Spine on Steel Bolt + 95A Cap" if abs(ang) >= 13.3 else
            f"DETENT CLACK ({ang:+.2f}°) · #10 Washer + 7779K62 ON" if abs(ang) >= 12.8 else
            f"OP CLICK ({ang:+.1f}°) · Flat Horizontal Striker Pad" if abs(ang) >= 11.4 else
            "CENTER LOCKED (0.0°) · Zero Switch Contact" if abs(ang) < 0.2 else
            f"CURVED R=56mm BRIDGE ({ang:+.1f}°)"
        )
        scad_c = f"""
            color([0.15, 0.39, 0.92, 0.38]) part_base_tray();
            color([0.98, 0.45, 0.09, 0.78]) part_detent_insert();
            ots_detent_washers();
            ots_spring_pins();
            installed_tpu_addons_v62();
            ots_stop_bolts();
            ots_switches();
            ots_return_springs({ang});
            ots_sloop_wires({ang});
            ots_pico();
            translate([0,0,pivot_z]) rotate([{-ang},0,0]) translate([0,0,-pivot_z]) {{
                color([0.02, 0.71, 0.83, 0.52]) part_lever_core();
                ots_yoke();
                ots_ball_plunger({ang});
                ots_couplings();
                ots_stick();
                ots_wire_harness();
                ots_bearings();
                ots_yoke_bolts();
            }}
            color([0.18, 0.21, 0.26, 0.16]) part_case_sleeve();
        """
        gif2_frames.append((f"gif2_f{i:02d}.png", "0, -4, 48, 70, 0, 28, 460", f"LIVE KINEMATICS · {ang:+.1f}°", state_lbl, scad_c))
        gif2_durs.append(750 if abs(ang) in (0.0, 12.94, 13.40) else 140)

    # -------------------------------------------------------------------------
    # 4. Animated GIF 3: Cassette Pull-Out & Case Sleeve Drop-On (14 Frames)
    # -------------------------------------------------------------------------
    gif3_frames = []
    gif3_durs = []
    for i in range(14):
        # 0..6: detent insert drops in from Z=+28 -> 0; case at +115
        # 7..13: case drops from +115 -> 0
        cas_dz = max(0.0, (6 - i) / 6.0) * 28.0 if i <= 6 else 0.0
        slv_dz = max(0.0, (13 - i) / 6.0) * 115.0 if i >= 7 else 115.0
        lbl = "DROP CURVED 3-WASHER DETENT INSERT & BOLT 2x M3x8" if i <= 6 else "DROP 1-PC CASE SLEEVE OVER STICK & LOCK 4x M3x10"
        scad_c = f"""
            ots_simlab();
            color([0.15, 0.39, 0.92]) part_base_tray();
            ots_pillars();
            ots_switches();
            ots_stop_bolts();
            ots_return_springs(0);
            moving_lever_group(0, 0, true);
            translate([0, 0, {cas_dz:.2f}]) {{
                color([0.98, 0.45, 0.09]) part_detent_insert();
                ots_detent_washers();
            }}
            translate([0, 0, {slv_dz:.2f}])
                color([0.16, 0.19, 0.24, 0.88]) part_case_sleeve();
        """
        gif3_frames.append((f"gif3_f{i:02d}.png", "0, 8, 95, 64, 0, 38, 720", "STEP 5-6 · SERVICE & ENCLOSURE", lbl, scad_c))
        gif3_durs.append(850 if i in (6, 13) else 150)

    with tempfile.TemporaryDirectory() as tmp_frames:
        tf = Path(tmp_frames)
        all_jobs = []
        for fname, cam, bdg, sub, code in static_jobs:
            all_jobs.append((ASSETS_DIR / fname, cam, bdg, sub, code, (1200, 850), 42))
        for fname, cam, bdg, sub, code in gif1_frames + gif2_frames + gif3_frames:
            all_jobs.append((tf / fname, cam, bdg, sub, code, (680, 500), 28))

        def worker(job):
            outp, cam, bdg, sub, code, sz, fn_v = job
            render_scad_snippet(code, outp, cam, size=sz, fn=fn_v)
            stamp_banner(outp, bdg, sub)
            return outp.name

        print(f"Rendering {len(all_jobs)} PNG/GIF frames across 8 workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for done_name in ex.map(worker, all_jobs):
                pass

        save_gif([tf / f[0] for f in gif1_frames], gif1_durs, ASSETS_DIR / "gif_01_lever_core_build.gif")
        save_gif([tf / f[0] for f in gif2_frames], gif2_durs, ASSETS_DIR / "gif_02_shift_action_xray.gif")
        save_gif([tf / f[0] for f in gif3_frames], gif3_durs, ASSETS_DIR / "gif_03_case_and_cassette.gif")

    for p in sorted(ASSETS_DIR.iterdir()):
        print(f"Asset ready: {p.name:34s} ({p.stat().st_size // 1024:4d} KB)")


if __name__ == "__main__":
    main()
