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
    file: 'case_sleeve.stl',
    title: '1-Pc Motorsport Case Sleeve + Pico Roof, Wago Holster & Ceiling Wire Clips (M2 Screws)',
    material: 'CF-PLA / Matte PLA',
    orientation: 'Flip 180° on flat roof (0 supports)',
    settings: '4 walls · 35% gyroid',
    tris: '3,984 tris',
    href: '/downloads/stl/case_sleeve.stl'
  },
  {
    file: 'case_sleeve_snap.stl',
    title: '1-Pc Motorsport Case Sleeve (Screwless Snap-In Pico + Wago Holster & Ceiling Clips)',
    material: 'CF-PLA / Matte PLA / PETG',
    orientation: 'Flip 180° on flat roof (0 supports)',
    settings: '4 walls · 35% gyroid',
    tris: '3,888 tris',
    href: '/downloads/stl/case_sleeve_snap.stl'
  },
  {
    file: 'base_tray.stl',
    title: 'Flat-Bed Unified Base + Steel-Stop Pedestals (Zero Wire Tunnels)',
    material: 'CF-PLA / PETG',
    orientation: 'Flat on bed (0 supports)',
    settings: '4 walls · 40% gyroid',
    tris: '6,702 tris',
    href: '/downloads/stl/base_tray.stl'
  },
  {
    file: 'detent_insert.stl',
    title: 'Top-Drop Bolt-In Curved R=56 mm Detent Insert',
    material: 'CF-PLA / PA-CF',
    orientation: 'Upright (0.15 mm layers · CA-glue relief grooves)',
    settings: '5 walls · 80% gyroid',
    tris: '1,884 tris',
    href: '/downloads/stl/detent_insert.stl'
  },
  {
    file: 'lever_core.stl',
    title: 'Bronze Bushing Rocker + Flat Striker Pads & Slotted M3 Hex Pinch Collar',
    material: 'CF-PLA / PA-CF',
    orientation: 'Lay coplanar -X cheek flat on bed (--rotate-y -90 · organic supports)',
    settings: '5 walls · 50-80% cubic/gyroid',
    tris: '7,002 tris',
    href: '/downloads/stl/lever_core.stl'
  },
  {
    file: 'knob.stl',
    title: 'Zero-Wire-Twist Barrel Knob (19 mm M19x1.0 Button)',
    material: 'CF-PLA / Weighted PLA',
    orientation: 'Upright (0 supports · 45° cone)',
    settings: '5 walls · 50%+ gyroid',
    tris: '23,416 tris',
    href: '/downloads/stl/knob.stl'
  },
  {
    file: 'knob_24mm_arcade.stl',
    title: '24 mm Arcade Button Knob Variant (M24x2.0 · 26 mm Deep)',
    material: 'CF-PLA / Weighted PLA',
    orientation: 'Upright (0 supports · coarse M24x2.0)',
    settings: '5 walls · 50%+ gyroid',
    tris: '18,424 tris',
    href: '/downloads/stl/knob_24mm_arcade.stl'
  }
]

const tpuParts: PartItem[] = [
  {
    file: 'tpu_stop_caps_95a.stl',
    title: 'Damped Hard-Stop Cushion Caps (2x)',
    material: 'Black 95A TPU (Optional)',
    orientation: 'Flat on bed (0 supports)',
    settings: '100% concentric',
    tris: '1,518 tris',
    href: '/downloads/stl/tpu_stop_caps_95a.stl'
  },
  {
    file: 'tpu_spring_shims_85a.stl',
    title: 'Die-Spring Anti-Ring Isolators (2x)',
    material: 'Clear 85A NinjaFlex (Optional)',
    orientation: 'Flat on bed (0 supports)',
    settings: '100% concentric',
    tris: '868 tris',
    href: '/downloads/stl/tpu_spring_shims_85a.stl'
  }
]

const cadBundles = [
  {
    file: 'sequential_shifter_colored.glb',
    desc: 'Full color-coded 3D glTF 2.0 assembly (40 printed + genuine STEP-converted vendor nodes)',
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
  },
  {
    file: 'sequential_shifter.scad',
    desc: 'Parametric OpenSCAD master source (modular cad/scad/* + native build123d B-Rep in cad/b123d/)',
    href: '/downloads/cad/sequential_shifter.scad'
  },
  {
    file: 'tpu_addons.scad',
    desc: 'Parametric OpenSCAD source for optional 95A & 85A TPU upgrades',
    href: '/downloads/cad/tpu_addons.scad'
  },
  {
    file: 'all_plate.stl',
    desc: '4-in-1 Pre-Flight Fit Tickets (~18 g: Snap-Pico/Wago sleeve, lever_core hub, M24x2.0 arcade knob rings & switch/flag bay)',
    href: '/downloads/stl/fit_tickets/all_plate.stl'
  },
  {
    file: 'fit_tickets.scad',
    desc: 'Parametric OpenSCAD fit-ticket coupons inheriting live geometry from sequential_shifter.scad',
    href: '/downloads/cad/fit_tickets.scad'
  }
]
</script>

<template>
  <div>
    <h2>1. Core Printable Parts (7 Rigid CF-PLA STLs · Incl. Snap-Pico &amp; 24 mm Knob Variants)</h2>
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

    <h2>2. Optional TPU Acoustic Damping Pack (2 STLs)</h2>
    <div class="dl-grid">
      <div v-for="p in tpuParts" :key="p.file" class="dl-card dl-card-tpu">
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
        <a :href="withBase(p.href)" :download="p.file" class="dl-btn dl-btn-alt">
          Download {{ p.file }}
        </a>
      </div>
    </div>

    <h2>3. Full 3D Assemblies (.GLB) &amp; Parametric OpenSCAD Sources</h2>
    <div class="dl-grid">
      <div v-for="c in cadBundles" :key="c.file" class="dl-card">
        <code>{{ c.file }}</code>
        <p class="dl-desc">{{ c.desc }}</p>
        <a :href="withBase(c.href)" :download="c.file" class="dl-btn dl-btn-alt">
          Download {{ c.file }}
        </a>
      </div>
    </div>

    <h2>4. Raspberry Pi Pico 1000 Hz USB HID Firmware (.UF2)</h2>
    <div class="dl-grid">
      <div class="dl-card">
        <div class="dl-top">
          <code>shifter_pico.uf2</code>
          <span class="dl-badge">RP2040 TinyUSB · 1000 Hz HID</span>
        </div>
        <h3>Ready-to-Flash Pi Pico Gamepad Firmware</h3>
        <ul class="dl-specs">
          <li><strong>Inputs:</strong> GP2 (Up) · GP3 (Down) · GP4 (Top Button) → Common GND</li>
          <li><strong>Debounce:</strong> 3 ms press · 25 ms paddle release (zero snap-back bounce)</li>
          <li><strong>LED &amp; Flash:</strong> GP5 PWM ring LED + 5 s Up+Top chord triggers BOOTSEL</li>
        </ul>
        <a :href="withBase('/downloads/firmware/shifter_pico.uf2')" download="shifter_pico.uf2" class="dl-btn">
          Download shifter_pico.uf2
        </a>
      </div>
    </div>

    <h2>5. Prusa MK3.5S (0.4 mm Hardened) Slicer Profiles &amp; Filament Presets</h2>
    <div class="dl-grid">
      <div class="dl-card">
        <div class="dl-top">
          <code>shifter_mk35s_bundle.ini</code>
          <span class="dl-badge">PrusaSlicer Config Bundle</span>
        </div>
        <h3>Complete MK3.5S Print &amp; Filament Bundle</h3>
        <ul class="dl-specs">
          <li><strong>Print Presets:</strong> Base Tray (4W 30% Cubic) · Lever/Detent (5W 50% Cubic) · Case Sleeve (4W 35% Gyroid) · Knob (0.15 mm)</li>
          <li><strong>Filaments:</strong> CF-PLA (228°C / 55°C), Inland PETG+ (240°C / 80°C), Weighted Steel-PLA (230°C)</li>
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
          <span class="dl-badge">240°C · 80°C Bed</span>
        </div>
        <h3>Inland PETG+ &amp; Weighted Steel-PLA Presets</h3>
        <ul class="dl-specs">
          <li><strong>PETG+ (Case Sleeve):</strong> 240°C nozzle · 80°C textured/satin sheet</li>
          <li><strong>Steel-PLA (Knob):</strong> 230°C nozzle · 55°C bed for weighted feel</li>
        </ul>
        <a :href="withBase('/downloads/slicer/mk35s/filament/Shifter Inland PETG+ (240C) @MK3.5.ini')" download="Shifter Inland PETG+ (240C) @MK3.5.ini" class="dl-btn dl-btn-alt">
          Download PETG+ Preset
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
