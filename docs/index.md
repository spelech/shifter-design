---
layout: home

hero:
  name: "Sequential Sim Shifter"
  text: "52 mm All-Metal Motorsport Build (v6.4)"
  tagline: "Crisp 440C ball-plunger clack, Chrome-Silicon die springs, brass 1/4\" NPTF couplings, and STEP-verified McMaster-Carr industrial hardware ($84.88 core kit MSRP)."
  image:
    src: /renders/v6_enclosed_iso.png
    alt: Sequential Sim Shifter v6.4 Enclosed Isometric Render
  actions:
    - theme: brand
      text: Launch 3D Motion Lab
      link: /simulator
    - theme: alt
      text: Step-by-Step Build Guide
      link: /assembly
    - theme: alt
      text: MSRP BOM & Quick-Order
      link: /bom
    - theme: alt
      text: Download STLs & CAD
      link: /downloads

features:
  - title: "100% Metal Primary Load Path"
    details: "304SS 1/4\" NPT pipe stick threaded into machined 50785K92 brass hex couplings, clamped to a 3/16\" anodized T-slot spine on 608-2RS bearings and a Grade-8 1/4\"-20 axle."
  - title: "Adjustable 7–50 lbf Detent Clack"
    details: "A 5/8\"-11 440C stainless ball plunger (3408A87) snaps across three hardened #10 SAE Grade-8 steel washers set in a 15-second front pull-out curved R = 56 mm cassette."
  - title: "GT3 & Rally Die-Spring Centering"
    details: "Dual 3/4\" Chrome-Silicon die springs (Blue 200 lbf/in or Red 320 lbf/in) ride on hardened 91259A617 3/8\" alloy steel shoulder pins with optional 85A NinjaFlex anti-ring shims."
  - title: "Uncrushable Switch Cams & Steel Stops"
    details: "Dual 1/4\"-20 steel flanged button-head hard stops arrest 50 lbf panic slams metal-on-aluminum at ±13.4°, while R = 61.65 mm pivot-concentric cams protect both Omron roller switches."
  - title: "Zero-Wire-Twist Top Thumb Button"
    details: "Button wires pass straight down the hollow Ø9.25 mm stainless pipe; the barrel knob slides axially onto an upper brass hex coupling and locks with a single rear M3 set screw."
  - title: "Multi-Lot Crush-Rib Fit Verified"
    details: "All 8 STLs have 0 non-manifold edges and 6-flat sacrifice crush ribs engineered to fit both 5/8\" (15.88 mm) catalog and 16.51 mm STEP brass hex stock without filing."
---

## At a Glance — Engineering & Build Specs

<div class="stat-strip">
  <div class="stat-pill">
    <strong>$84.88</strong>
    <span>Core McMaster Kit (MSRP)</span>
  </div>
  <div class="stat-pill">
    <strong>52.0 mm</strong>
    <span>Slim Enclosed Case Width</span>
  </div>
  <div class="stat-pill">
    <strong>±13.3°</strong>
    <span>GT3 / Rally Shift Throw</span>
  </div>
  <div class="stat-pill">
    <strong>6 + 2</strong>
    <span>Rigid CF-PLA + Optional TPU STLs</span>
  </div>
  <div class="stat-pill">
    <strong>6.9x – 25.7x</strong>
    <span>Shaft &amp; Coupling Safety Factor</span>
  </div>
</div>

## Inside the 52 mm Motorsport Enclosure

<div class="showcase-grid">
  <div class="showcase-card">
    <img src="/assembly_assets/gif_02_shift_action_xray.gif" alt="Animated X-Ray Shift Action" />
    <div class="showcase-card-body">
      <h3>Live X-Ray Shift Kinematics</h3>
      <p>Watch the 440C plunger ball snap into the curved R = 56 mm Grade-8 washer pockets while the R = 61.65 mm cams hold constant switch dwell.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/renders/v6_xray_case.png" alt="X-Ray Cutaway Render" />
    <div class="showcase-card-body">
      <h3>Internal Packaging &amp; Wire Corridor</h3>
      <p>Protected +X wire loop at pivot height feeds into the integrated rear Raspberry Pi Pico USB-C / Micro-USB cradle.</p>
    </div>
  </div>
  <div class="showcase-card">
    <img src="/assembly_assets/gif_01_lever_core_build.gif" alt="Animated Lever Core Bench Assembly" />
    <div class="showcase-card-body">
      <h3>6-Step Bench Sub-Assembly</h3>
      <p>Every nut chute, wrench flat, and screw-head access well is swept-clearance verified in 3D CSG before printing.</p>
    </div>
  </div>
</div>

## Try the Interactive 3D Simulator Right Here

Drag to orbit, flick upshifts and downshifts with synthesized steel-on-steel clack audio, swap between **Blue (`200 lbf/in`)** and **Red (`320 lbf/in`)** die springs, or click **Expand Theater Mode** for a full-viewport inspection:

<SimulatorFrame height="740px" />
