---
layout: home

hero:
  name: "Sequential Sim Shifter"
  text: "52 mm All-Metal Motorsport Build"
  tagline: "Tactile steel-on-steel ball detent, Chrome-Silicon die-spring centering, and an all-metal primary load path built from standard industrial hardware and 3D-printed housings."
  image:
    src: /renders/v8_enclosed_iso.png
    alt: Sequential Sim Shifter v8.0 Enclosed Isometric Render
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
    details: "A hollow 1/4\" NPT stainless pipe shaft threads into machined brass hex couplings, clamps in a slotted M3 pinch collar onto a 3/16\" anodized aluminum rocker bar, and pivots on oil-embedded bronze flanged bushings over a ground 5/16\" alloy-steel shoulder screw."
  - title: "Tactile Steel-on-Steel Detent"
    details: "A heavy 5/8\"-11 stainless ball-nose spring plunger (7–50 lbf) snaps across three CA-bonded hardened Grade-8 steel washers seated in a swappable top-drop bolt-in curved detent insert."
  - title: "Chrome-Silicon Die-Spring Centering"
    details: "Dual 3/4\" compression die springs (200 lbf/in medium GT3 or 320 lbf/in heavy Rally) ride over ground 3/8\" alloy-steel shoulder pins seated on solid flat-bed compression pads with optional 85A TPU isolator shims."
  - title: "Positive Hard Stops & Flat Switch Strikers"
    details: "Adjustable 1/4\"-20 steel stop bolts arrest heavy shifts metal-on-aluminum at ±13.4°, while coplanar flat lever striker pads actuate both drop-in Omron roller microswitches symmetrically without over-travel."
  - title: "Zero-Twist Thumb-Button Wiring"
    details: "Button leads pass straight down the hollow Ø9.25 mm stainless pipe; the barrel knob slides axially over an upper brass hex coupling and locks with a flush rear M3 SHCS into a captive hex nut."
  - title: "Press-Free Modular Assembly"
    details: "Every structural M3 socket-head cap screw clamps onto a solid shoulder into a captive M3 hex nut, bronze bushings draw in smoothly by hand or bolt, the modular base prints 100% flat with zero supports, and the 2-piece clamshell swings 90°+ open clear of the knob."
---

## Key Mechanical Specifications

<div class="stat-strip">
  <div class="stat-pill">
    <strong>52.0 mm</strong>
    <span>Slim Enclosed Case Width</span>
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
    <strong>13 + 2</strong>
    <span>Rigid CF-PLA + Optional TPU STLs</span>
  </div>
  <div class="stat-pill">
    <strong>90°+</strong>
    <span>Hinged Magnetic Clamshell</span>
  </div>
</div>

## Inside the 52 mm Enclosure

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/assembly_assets/gif_02_shift_action_xray.gif" alt="Animated X-Ray Shift Action" />
    <div class="showcase-card-body">
      <h3>Live X-Ray Shift Kinematics</h3>
      <p>Watch the stainless plunger ball snap into the curved R = 56 mm Grade-8 washer pockets while flat lever striker pads cleanly actuate both roller microswitches.</p>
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
