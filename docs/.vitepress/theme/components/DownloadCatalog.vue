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
    title: '1-Pc Motorsport Case Sleeve',
    material: 'CF-PLA / Matte PLA',
    orientation: 'Flip 180° on flat roof (0 supports)',
    settings: '4 walls · 35% gyroid',
    tris: '2,660 tris',
    href: '/downloads/stl/case_sleeve.stl'
  },
  {
    file: 'base_tray.stl',
    title: 'Unified Base + Stop Pedestals + Pico Cradle',
    material: 'CF-PLA / PETG',
    orientation: 'Upright (tunnel support only)',
    settings: '4 walls · 40% gyroid',
    tris: '7,546 tris',
    href: '/downloads/stl/base_tray.stl'
  },
  {
    file: 'lever_core.stl',
    title: 'Crush-Rib Brass Hex Turret + Dwell Cams',
    material: 'CF-PLA / PA-CF',
    orientation: 'Upright (build-plate support)',
    settings: '5 walls · 80% gyroid',
    tris: '7,124 tris',
    href: '/downloads/stl/lever_core.stl'
  },
  {
    file: 'detent_cassette.stl',
    title: 'Curved R=56 mm 3-Pocket Washer Cassette',
    material: 'CF-PLA / PA-CF',
    orientation: 'Upright (Slot-8 key support)',
    settings: '5 walls · 80% gyroid',
    tris: '1,652 tris',
    href: '/downloads/stl/detent_cassette.stl'
  },
  {
    file: 'bearing_sleeve.stl',
    title: 'Stepped 608-to-1/4"-20 Pivot Sleeves (2x)',
    material: 'CF-PLA / PETG',
    orientation: 'Collar flat on bed (0 supports)',
    settings: '100% concentric',
    tris: '2,304 tris',
    href: '/downloads/stl/bearing_sleeve.stl'
  },
  {
    file: 'knob.stl',
    title: 'Zero-Wire-Twist Barrel Knob (M3 Lock)',
    material: 'CF-PLA / Weighted PLA',
    orientation: 'Upright (0 supports · 45° cone)',
    settings: '5 walls · 50%+ gyroid',
    tris: '23,608 tris',
    href: '/downloads/stl/knob.stl'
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
    desc: 'Full color-coded 3D glTF 2.0 assembly (24 printed + OTS nodes, 4.8 MB)',
    href: '/downloads/cad/sequential_shifter_colored.glb'
  },
  {
    file: 'sequential_shifter_colored_exploded.glb',
    desc: 'Exploded 3D glTF 2.0 assembly for inspection & viewers (4.8 MB)',
    href: '/downloads/cad/sequential_shifter_colored_exploded.glb'
  },
  {
    file: 'sequential_shifter.scad',
    desc: 'Parametric OpenSCAD master source (all 6 rigid housings + OTS reference assembly)',
    href: '/downloads/cad/sequential_shifter.scad'
  },
  {
    file: 'tpu_addons.scad',
    desc: 'Parametric OpenSCAD source for optional 95A & 85A TPU upgrades',
    href: '/downloads/cad/tpu_addons.scad'
  }
]
</script>

<template>
  <div>
    <h2>1. Core Printable Parts (6 Rigid CF-PLA STLs · 0 Non-Manifold Edges)</h2>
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
