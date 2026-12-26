<script setup lang="ts">
import { withBase } from 'vitepress'

interface PartItem {
  file: string
  title: string
  material: string
  orientation: string
  settings: string
  tris: string
  href: string
}

const rigidParts: PartItem[] = [
  {
    file: 'base_core.stl',
    title: 'Unified Mechanical Base Core (Internal Rear M8 · 6.5° Canted Spring Cups · Flat-Roofed +X Wire Tunnel)',
    material: 'CF-PLA / PETG',
    orientation: 'Flat on bed (0 supports)',
    settings: '4 walls · 30% cubic',
    tris: '8,232 tris',
    href: '/downloads/stl/base_core.stl'
  },
  {
    file: 'base_electronics.stl',
    title: 'Symmetric Transverse Electronics Tray (Side-USB Pi Pico + Transverse Euro Strip + Slide Rail)',
    material: 'CF-PLA / PETG',
    orientation: 'Flat on bed (0 supports)',
    settings: '4 walls · 30% cubic',
    tris: '3,838 tris',
    href: '/downloads/stl/base_electronics.stl'
  },
  {
    file: 'switch_mount_rear.stl',
    title: 'Flat-Printed Rear YZ Switch Cartridge (17 mm Vertical Dovetail · SW_Z_CTR=45 mm · 0 Supports)',
    material: 'CF-PLA / PETG',
    orientation: '+X Face Flat on Bed (--rotate-y +90 · 0 supports)',
    settings: '4 walls · 30% cubic',
    tris: '1,432 tris',
    href: '/downloads/stl/switch_mount_rear.stl'
  },
  {
    file: 'switch_mount_front.stl',
    title: 'Flat-Printed Front YZ Switch Cartridge (17 mm Vertical Dovetail · SW_Z_CTR=45 mm · 0 Supports)',
    material: 'CF-PLA / PETG',
    orientation: '+X Face Flat on Bed (--rotate-y +90 · 0 supports)',
    settings: '4 walls · 30% cubic',
    tris: '1,432 tris',
    href: '/downloads/stl/switch_mount_front.stl'
  },
  {
    file: 'switch_cam_rear.stl',
    title: 'Flat-Printed Bolt-On Rear YZ Dwell Switch Cam (2× M3×10 Flat Counterbores · 0 Supports)',
    material: 'CF-PLA / PA-CF',
    orientation: '-X Face Flat on Bed (--rotate-y -90 · 0 supports)',
    settings: '5 walls · 50% cubic',
    tris: '1,640 tris',
    href: '/downloads/stl/switch_cam_rear.stl'
  },
  {
    file: 'switch_cam_front.stl',
    title: 'Flat-Printed Bolt-On Front YZ Dwell Switch Cam (2× M3×10 Flat Counterbores · 0 Supports)',
    material: 'CF-PLA / PA-CF',
    orientation: '-X Face Flat on Bed (--rotate-y -90 · 0 supports)',
    settings: '5 walls · 50% cubic',
    tris: '1,640 tris',
    href: '/downloads/stl/switch_cam_front.stl'
  },
  {
    file: 'pico_keeper.stl',
    title: 'Non-Conductive Pi Pico Vertical Bar (Center Floor Slot + Horizontal M3×10 into Back Tab Nut)',
    material: 'Neat PLA / PETG (Non-Conductive)',
    orientation: '-X Face Flat on Bed (--rotate-y -90 · 0 supports)',
    settings: '4 walls · 30% cubic',
    tris: '1,204 tris',
    href: '/downloads/stl/pico_keeper.stl'
  },
  {
    file: 'detent_insert.stl',
    title: 'Boltless Top-Drop 25.4 mm Detent Insert (2× Horizontal M3×22 Steel Speed-Bump Pins · 0 Glue)',
    material: 'CF-PLA / PA-CF',
    orientation: 'Upright on Z=0 (0 supports · 0 brim)',
    settings: '0.15 mm · 5 walls · 50% cubic',
    tris: '1,284 tris',
    href: '/downloads/stl/detent_insert.stl'
  },
  {
    file: 'lever_core.stl',
    title: 'Bronze Bushing Rocker + 45° Stepped Switch-Cam Ears, Hard Pipe-Stop Shelf & Support-Free Collar',
    material: 'CF-PLA / PA-CF',
    orientation: 'Lay -X cheek flat on bed (--rotate-y -90 · 0 supports)',
    settings: '5 walls · 50% cubic',
    tris: '14,216 tris',
    href: '/downloads/stl/lever_core.stl'
  },
  {
    file: 'case_rear.stl',
    title: '2-Pc Symmetric 57.6 mm Slide-In Clamshell — Solid Closed Nose (0 Cutouts · 0 Hinges · 0 Magnets)',
    material: 'CF-PLA / Matte PLA',
    orientation: 'Flip 180° on flat roof (0 supports)',
    settings: '4 walls · 35% gyroid',
    tris: '5,188 tris',
    href: '/downloads/stl/case_rear.stl'
  },
  {
    file: 'case_front.stl',
    title: '2-Pc Symmetric 57.6 mm Slide-In Clamshell — Upshift Fastback Half (Side Micro-USB Window)',
    material: 'CF-PLA / Matte PLA',
    orientation: 'Flip 180° on flat roof (0 supports)',
    settings: '4 walls · 35% gyroid',
    tris: '5,556 tris',
    href: '/downloads/stl/case_front.stl'
  },
  {
    file: 'knob.stl',
    title: 'Zero-Wire-Twist Barrel Knob (19 mm M19x1.0 Button)',
    material: 'CF-PLA / Weighted PLA',
    orientation: 'Upright (0 supports · 5 mm outer brim)',
    settings: '0.15 mm · 5 walls · 50% cubic',
    tris: '11,764 tris',
    href: '/downloads/stl/knob.stl'
  },
  {
    file: 'knob_24mm_arcade.stl',
    title: 'Flat-Printed 24 mm Illuminated Arcade Rally Grip (2× M3×8 Clamps · 0 Supports · 0 Brim)',
    material: 'CF-PLA / Weighted PLA',
    orientation: '+X Flat Cheek on Bed (--rotate-y +90 · 0 supports · 0 brim)',
    settings: '0.15 mm · 5 walls · 50% cubic',
    tris: '4,618 tris',
    href: '/downloads/stl/knob_24mm_arcade.stl'
  }
]

const cadBundles = [
  {
    file: 'sequential_shifter_colored.glb',
    desc: 'Full color-coded 3D glTF 2.0 assembly (38 build123d printed + genuine STEP vendor nodes)',
    href: '/downloads/cad/sequential_shifter_colored.glb'
  },
  {
    file: 'sequential_shifter_colored_exploded.glb',
    desc: 'Exploded 3D glTF 2.0 assembly for inspection & viewers',
    href: '/downloads/cad/sequential_shifter_colored_exploded.glb'
  },
  {
    file: 'lever_core_sheet.svg',
    desc: '4-view OpenCASCADE HLR orthographic + isometric vector drawing of lever_core (visible + dashed hidden lines)',
    href: '/engineering_assets/lever_core_sheet.svg'
  },
  {
    file: 'detent_insert_sheet.svg',
    desc: '4-view OpenCASCADE HLR orthographic + isometric vector drawing of detent_insert (visible + dashed hidden lines)',
    href: '/engineering_assets/detent_insert_sheet.svg'
  }
]
</script>

<template>
  <div>
    <h2>1. Core Printable Parts ({{ rigidParts.length }} Rigid STLs · 2-Pc Modular Base, Clamshell &amp; 19/24 mm Knobs)</h2>
    <div class="dl-grid">
      <div v-for="p in rigidParts" :key="p.file" class="dl-card">
        <div class="dl-top">
          <code>{{ p.file }}</code>
          <span class="dl-badge">Manifold ✓ · {{ p.tris }}</span>
        </div>
        <h3>{{ p.title }}</h3>
        <ul class="dl-specs">
          <li><strong>Material:</strong> {{ p.material }}</li>
          <li><strong>Orientation:</strong> {{ p.orientation }}</li>
          <li><strong>Slicer:</strong> {{ p.settings }}</li>
        </ul>
        <a :href="withBase(p.href)" :download="p.file" class="dl-btn">
          Download {{ p.file }}
        </a>
      </div>
    </div>

    <h2>2. Full 3D Assemblies (.GLB) &amp; OpenCASCADE HLR Drawings (.SVG)</h2>
    <div class="dl-grid">
      <div v-for="c in cadBundles" :key="c.file" class="dl-card">
        <code>{{ c.file }}</code>
        <p class="dl-desc">{{ c.desc }}</p>
        <a :href="withBase(c.href)" :download="c.file" class="dl-btn dl-btn-alt">
          Download {{ c.file }}
        </a>
      </div>
    </div>

    <h2>3. Raspberry Pi Pico 1000 Hz USB HID Firmware (.UF2)</h2>
    <div class="dl-grid">
      <div class="dl-card">
        <div class="dl-top">
          <code>shifter_pico.uf2</code>
          <span class="dl-badge">RP2040 TinyUSB · 1000 Hz HID</span>
        </div>
        <h3>Ready-to-Flash 4-Button Pi Pico Gamepad Firmware</h3>
        <ul class="dl-specs">
          <li><strong>4 HID Buttons:</strong> Btn 1 Up (GP21 / Pin 27) · Btn 2 Down (GP28 / Pin 34) · Btn 3 Neutral Tap (GP18 / Pin 24) · Btn 4 Reverse Chord (GP18+GP28, 0 spurious Btn 2/3 pulse!)</li>
          <li><strong>Debounce:</strong> 3 ms press · 25 ms paddle release (zero snap-back bounce)</li>
          <li><strong>LED &amp; Flash:</strong> GP16 (Pin 21) PWM ring LED (or Pin 40 VBUS 5 V always-on) + 5 s Up+Top chord triggers BOOTSEL</li>
        </ul>
        <a :href="withBase('/downloads/firmware/shifter_pico.uf2')" download="shifter_pico.uf2" class="dl-btn">
          Download shifter_pico.uf2
        </a>
      </div>
    </div>

    <h2>4. Prusa MK3.5S (0.4 mm Hardened) Slicer Profiles &amp; Filament Presets</h2>
    <div class="dl-grid">
      <div class="dl-card">
        <div class="dl-top">
          <code>shifter_mk35s_bundle.ini</code>
          <span class="dl-badge">PrusaSlicer Config Bundle</span>
        </div>
        <h3>Complete MK3.5S Print &amp; Filament Bundle</h3>
        <ul class="dl-specs">
          <li><strong>Print Presets:</strong> Modular Base (4W 30% Cubic) · Lever/Detent (5W 50% Cubic) · Slide-In Clamshell (4W 35% Gyroid) · Knob (0.15 mm)</li>
          <li><strong>Filaments:</strong> CF-PLA (228°C / 55°C), Inland PETG+ (240°C / 85°C), Weighted Steel-PLA (230°C / 55°C)</li>
        </ul>
        <a :href="withBase('/downloads/slicer/mk35s/shifter_mk35s_bundle.ini')" download="shifter_mk35s_bundle.ini" class="dl-btn">
          Download shifter_mk35s_bundle.ini
        </a>
      </div>
      <div class="dl-card">
        <div class="dl-top">
          <code>Shifter CF-PLA @MK3.5.ini</code>
          <span class="dl-badge">228°C · 55°C Bed</span>
        </div>
        <h3>CF-PLA Hardened Nozzle Filament Preset</h3>
        <ul class="dl-specs">
          <li><strong>Flow &amp; Cooling:</strong> 12 mm³/s MVS · 100% fan · 0.4 mm hardened nozzle</li>
          <li><strong>Compatible:</strong> Polymaker PLA-CF, Proto-pasta CF-HTPLA</li>
        </ul>
        <a :href="withBase('/downloads/slicer/mk35s/filament/Shifter CF-PLA (228C 55C Bed) @MK3.5.ini')" download="Shifter CF-PLA (228C 55C Bed) @MK3.5.ini" class="dl-btn dl-btn-alt">
          Download CF-PLA Preset
        </a>
      </div>
      <div class="dl-card">
        <div class="dl-top">
          <code>Shifter Inland PETG+ @MK3.5.ini</code>
          <span class="dl-badge">240°C · 85°C Bed</span>
        </div>
        <h3>Inland PETG+ &amp; Weighted Steel-PLA Presets</h3>
        <ul class="dl-specs">
          <li><strong>PETG+ (Clamshell / Pico Keeper):</strong> 240°C nozzle · 90°C/85°C textured/satin sheet</li>
          <li><strong>Steel-PLA (Knob):</strong> 230°C nozzle · 55°C bed for weighted feel</li>
        </ul>
        <a :href="withBase('/downloads/slicer/mk35s/filament/Shifter Inland PETG+ (240C) @MK3.5.ini')" download="Shifter Inland PETG+ (240C) @MK3.5.ini" class="dl-btn dl-btn-alt">
          Download PETG+ Preset
        </a>
        <a :href="withBase('/downloads/slicer/mk35s/filament/Shifter Steel-PLA Weighted (230C) @MK3.5.ini')" download="Shifter Steel-PLA Weighted (230C) @MK3.5.ini" class="dl-btn dl-btn-alt" style="margin-top: 8px;">
          Download Weighted Steel-PLA Preset
        </a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dl-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
  margin: 16px 0 28px;
}

.dl-card {
  background: var(--vp-c-bg-soft);
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.dl-card-tpu {
  border-color: rgba(249, 115, 22, 0.35);
}

.dl-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.dl-badge {
  font-size: 0.74rem;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  font-weight: 600;
}

.dl-card h3 {
  margin: 4px 0 8px;
  font-size: 1rem;
}

.dl-specs {
  margin: 0 0 14px;
  padding-left: 18px;
  font-size: 0.85rem;
  color: var(--vp-c-text-2);
}

.dl-desc {
  font-size: 0.86rem;
  color: var(--vp-c-text-2);
  margin: 8px 0 14px;
}

.dl-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 36px;
  padding: 7px 14px;
  border-radius: 8px;
  background: #2563eb;
  color: #ffffff !important;
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: none !important;
}

.dl-btn:hover {
  background: #1d4ed8;
}

.dl-btn-alt {
  background: rgba(59, 130, 246, 0.16);
  border: 1px solid rgba(59, 130, 246, 0.45);
  color: #93c5fd !important;
}
</style>
