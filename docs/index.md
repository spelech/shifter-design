---
layout: home

hero:
  name: "Sequential Sim Shifter"
  text: "57.6 mm All-Metal Motorsport Build"
  tagline: "Tactile steel-on-steel ball detent, Chrome-Silicon die-spring centering, and an all-metal primary load path built from standard industrial hardware and 3D-printed housings."
  image:
    src: /renders/v8_enclosed_iso.png
    alt: Sequential Sim Shifter v8.9 Enclosed Isometric Render
  actions:
    - theme: brand
      text: Launch 3D Motion Lab
      link: /simulator
    - theme: alt
      text: Step-by-Step Build Guide
      link: /assembly
    - theme: alt
      text: Bill of Materials
      link: /bom
    - theme: alt
      text: Download STLs & CAD
      link: /downloads

features:
  - title: "All-Metal Primary Load Path"
    details: "A hollow 1/4\" NPT stainless pipe shaft threads into captive machined brass 1/4\" NPSL hex locknuts inside lever_core and knob, clamps onto a 3/16\" anodized aluminum rocker bar, and pivots on oil-embedded bronze flanged bushings over a ground 5/16\" alloy-steel shoulder screw."
  - title: "Tactile Steel-on-Steel Detent"
    details: "A heavy 5/8\"-11 stainless ball-nose spring plunger (7–50 lbf) snaps across two horizontal 3×24 mm hardened 416 stainless steel dowel pins (98380A133) at ±6.5° seated inside a glue-free 25.4 mm boltless top-drop detent insert."
  - title: "Chrome-Silicon Die-Spring Centering"
    details: "Dual 3/4\" compression die springs (200 lbf/in medium GT3 or 320 lbf/in heavy Rally) ride over 6.5° coaxially canted 3/8\" alloy-steel shoulder pins seated in unbroken 360° circular pockets on solid flat-bed compression pads."
  - title: "Internal-Spring Hard Stops & Bolt-On YZ Dwell Cams"
    details: "Canted 3/8\"×5/8\" internal-spring steel shoulder pins arrest heavy shifts metal-on-aluminum at exact ±13.4°, while flat-printed bolt-on YZ rolling dwell cams actuate both Omron roller microswitches at ±9.5° with constant travel and zero E-clip or roller-arm rub."
  - title: "Clean Internal Thumb-Button Wiring"
    details: "Button leads pass straight down the hollow Ø9.25 mm stainless pipe through a Ø8.4→Ø13.8 mm funnel and Ø6.80 mm swept conduit inside lever_core to the front 7618K614 Euro terminal strip with zero M3 set screws."
  - title: "Press-Free Modular Assembly"
    details: "Every structural M3 socket-head cap screw clamps onto a solid shoulder into a captive M3 hex nut (100% captive nuts, zero self-tapping), bronze bushings draw in smoothly by hand or bolt, the 2-piece modular base prints 100% flat with zero supports, and the 2-piece clamshell slides straight off ±Y without removing the shift knob."
---

## Key Mechanical Specifications

<div class="stat-strip">
  <div class="stat-pill">
    <strong>57.6 mm</strong>
    <span>Symmetric Slide-In Case Width</span>
  </div>
  <div class="stat-pill">
    <strong>±13.4°</strong>
    <span>GT3 / Rally Shift Throw</span>
  </div>
  <div class="stat-pill">
    <strong>7–50 lbf</strong>
    <span>Adjustable Ball-Detent Snap</span>
  </div>
  <div class="stat-pill">
    <strong>13</strong>
    <span>Watertight Printable STLs</span>
  </div>
  <div class="stat-pill">
    <strong>Slide-In</strong>
    <span>Bolted Clamshell (0 Magnets)</span>
  </div>
</div>

## Inside the 57.6 mm Enclosure

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/assembly_assets/gif_02_shift_action_xray.gif" alt="Animated X-Ray Shift Action" />
    <div class="showcase-card-body">
      <h3>Live X-Ray Shift Kinematics</h3>
      <p>Watch the stainless plunger ball snap across the horizontal 3×24 mm hardened 416 stainless steel dowel pins while bolt-on YZ dwell cams cleanly actuate both roller microswitches.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/v8_xray_case.png" alt="X-Ray Cutaway Render" />
    <div class="showcase-card-body">
      <h3>Internal Packaging &amp; Wire Routing</h3>
      <p>Protected pivot-height wire loop feeds thumb-button and microswitch leads cleanly into the front <code>7618K614</code> Euro terminal strip and on-edge Raspberry Pi Pico tray.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/assembly_assets/gif_01_lever_core_build.gif" alt="Animated Lever Core Bench Assembly" />
    <div class="showcase-card-body">
      <h3>6-Step Bench Sub-Assembly</h3>
      <p>Every nut chute, wrench flat, and screw-head access well is swept-clearance verified in 3D CAD before printing.</p>
    </div>
  </div>
</div>

## Try the Interactive 3D Simulator Right Here

Drag to orbit, flick upshifts and downshifts with synthesized steel-on-steel clack audio, compare **Medium (`200 lbf/in`)** vs. **Heavy (`320 lbf/in`)** centering die springs, or click **Expand Theater Mode** for a full-viewport inspection:

<SimulatorFrame height="740px" />
