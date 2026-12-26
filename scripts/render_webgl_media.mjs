import { chromium } from '@playwright/test'
import { mkdirSync, readdirSync, unlinkSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const REPO_ROOT = resolve('.')
const SIM_HTML = pathToFileURL(resolve(REPO_ROOT, 'cad/motion_simulator.html')).href
const GIF_TMP = resolve(process.env.SHIFTER_GIF_TMP || '/tmp/shifter_gif_frames')
const ASM_DIR = resolve(REPO_ROOT, 'docs/assembly_assets')
const BG = [0.043, 0.067, 0.125, 1.0] // #0b1120 dark slate studio backdrop

// 10-Step Lego-Style Progressive Build Visibility Lists (v8.6 2-Piece Modular Base + Slide-In Clamshell)
const S1_BASE = ['base_core', 'base_elec', 'dovetail_bolts']
const S2_STOPS = [...S1_BASE, 'spring_pins']
const S3_SWITCHES = [...S2_STOPS, 'sw_mount_f', 'sw_mount_r', 'sw_base', 'sw_roller_f', 'sw_roller_r', 'switch_bolts', 'raceway_wires']
const S4_RIG = [...S3_SWITCHES, 'simlab', 'tnuts', 'pillars', 'fixed_bolts']
const S5_LEVER_CORE = ['lever_core', 'sw_cam_r', 'sw_cam_f', 'switch_cam_bolts', 'bearings', 'plunger_body', 'plunger_ball']
const S6_LEVER_FULL = [...S5_LEVER_CORE, 'yoke_plates', 'yoke_bolts', 'couplings', 'stick', 'wire_harness']
const S7_DETENT = [...S4_RIG, 'detent_insert', 'detent_washers']
const S8_PIVOT = [...S7_DETENT, ...S6_LEVER_FULL]
const S9_ELEC_KNOB = [...S8_PIVOT, 'wagos', 'euro_bolts', 'pico', 'pico_keeper', 'pico_screws', 'pico_pigtails', 'knob', 'btn_bezel', 'btn_cap']

async function capture(page, outPath, opts) {
  mkdirSync(dirname(outPath), { recursive: true })
  const dataUrl = await page.evaluate((o) => {
    window.__SIM_API__.setState(o)
    return window.__SIM_API__.capturePngDataUrl()
  }, {
    angle: 0, btnMm: 0, xray: false, caseMode: 'solid', caseOpenDeg: 0,
    explodeFactor: 0, cassetteSlide: 0, visibleIds: null,
    showSprings: true, showFlexWires: true, showGrid: true, bgRgba: BG,
    ...opts
  })
  const b64 = dataUrl.replace(/^data:image\/png;base64,/, '')
  writeFileSync(outPath, Buffer.from(b64, 'base64'))
}

// Prune stale step_*.png files before writing the 10-step set
mkdirSync(ASM_DIR, { recursive: true })
for (const fname of readdirSync(ASM_DIR)) {
  if (/^step_\d+_.*\.png$/.test(fname)) {
    unlinkSync(resolve(ASM_DIR, fname))
  }
}

const browser = await chromium.launch({
  headless: !process.env.SHIFTER_HEADFUL,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
})
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 840 } })
  await page.goto(SIM_HTML, { waitUntil: 'load' })
  await page.waitForFunction(() => window.__SIM_API__ && window.__SIM_API__.ready, { timeout: 20000 })
  await page.addStyleTag({
    content: `
      body { margin: 0 !important; overflow: hidden !important; background: #0b1120 !important; }
      #glCanvas { position: fixed !important; inset: 0 !important; width: 960px !important; height: 640px !important; z-index: 9999 !important; }
    `
  })

  // 1. Hero & X-Ray renders (cad/renders/v8_*.png)
  await capture(page, resolve(REPO_ROOT, 'cad/renders/v8_enclosed_iso.png'), {
    camYaw: -0.68, camPitch: 0.30, camDist: 550, camTarget: [5, 20, 126],
    caseMode: 'solid', xray: false
  })
  await capture(page, resolve(REPO_ROOT, 'cad/renders/v8_xray_case.png'), {
    camYaw: -0.68, camPitch: 0.28, camDist: 530, camTarget: [5, 20, 122],
    caseMode: 'ghost', xray: true, angle: 12.5
  })

  // 2. 10-Step Lego-Style Assembly Manual PNGs (docs/assembly_assets/step_01..10.png)
  await capture(page, resolve(ASM_DIR, 'step_01_modular_base.png'), {
    camYaw: -0.62, camPitch: 0.48, camDist: 300, camTarget: [4, 24, 16],
    visibleIds: S1_BASE, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_02_stops_and_pins.png'), {
    camYaw: -0.58, camPitch: 0.44, camDist: 280, camTarget: [0, 8, 22],
    visibleIds: S2_STOPS, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_03_switch_cartridges.png'), {
    camYaw: -0.62, camPitch: 0.46, camDist: 305, camTarget: [4, 20, 22],
    visibleIds: S3_SWITCHES, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_04_rig_and_cheeks.png'), {
    camYaw: -0.68, camPitch: 0.38, camDist: 350, camTarget: [4, 20, 32],
    visibleIds: S4_RIG, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_05_lever_plunger_bushings.png'), {
    camYaw: -0.55, camPitch: 0.22, camDist: 175, camTarget: [0, 0, 42],
    visibleIds: S5_LEVER_CORE, xray: true, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_06_lever_spine_and_shaft.png'), {
    camYaw: -0.58, camPitch: 0.28, camDist: 255, camTarget: [0, 0, 76],
    visibleIds: S6_LEVER_FULL, xray: true, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_07_detent_insert_dropin.png'), {
    camYaw: -0.48, camPitch: 0.38, camDist: 235, camTarget: [0, 4, 24],
    visibleIds: S7_DETENT, xray: false, cassetteSlide: 14.0, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_08_springs_and_pivot.png'), {
    camYaw: -0.62, camPitch: 0.32, camDist: 340, camTarget: [4, 14, 62],
    visibleIds: S8_PIVOT, xray: false, showSprings: true, showFlexWires: false
  })
  await capture(page, resolve(ASM_DIR, 'step_09_electronics_and_knob.png'), {
    camYaw: -0.68, camPitch: 0.32, camDist: 440, camTarget: [6, 36, 98],
    visibleIds: S9_ELEC_KNOB, xray: false, showSprings: true, showFlexWires: true
  })
  await capture(page, resolve(ASM_DIR, 'step_10_magnets_and_clamshell.png'), {
    camYaw: -0.72, camPitch: 0.30, camDist: 460, camTarget: [5, 22, 102],
    caseMode: 'solid', caseOpenDeg: 45, xray: false
  })

  // 3. GIF 1: Lever Core 6-stage build sequence
  const leverStages = [
    ['lever_core'],
    ['lever_core', 'sw_cam_r', 'sw_cam_f', 'switch_cam_bolts', 'bearings'],
    ['lever_core', 'sw_cam_r', 'sw_cam_f', 'switch_cam_bolts', 'bearings', 'plunger_body', 'plunger_ball'],
    ['lever_core', 'sw_cam_r', 'sw_cam_f', 'switch_cam_bolts', 'bearings', 'plunger_body', 'plunger_ball', 'yoke_plates'],
    ['lever_core', 'sw_cam_r', 'sw_cam_f', 'switch_cam_bolts', 'bearings', 'plunger_body', 'plunger_ball', 'yoke_plates', 'yoke_bolts'],
    S6_LEVER_FULL
  ]
  for (let i = 0; i < leverStages.length; i++) {
    await capture(page, resolve(GIF_TMP, `gif01_${String(i).padStart(2, '0')}.png`), {
      camYaw: -0.62 + i * 0.06, camPitch: 0.30, camDist: 265, camTarget: [0, 0, 74],
      visibleIds: leverStages[i], xray: i >= 2, showSprings: false, showFlexWires: false
    })
  }

  // 4. GIF 2: Live X-Ray Shift Action (-13.4 -> 0 -> +13.4 -> 0)
  const shiftAngles = [0, -5, -10, -13.4, -13.4, -8, 0, 5, 10, 13.4, 13.4, 8]
  for (let i = 0; i < shiftAngles.length; i++) {
    await capture(page, resolve(GIF_TMP, `gif02_${String(i).padStart(2, '0')}.png`), {
      camYaw: -0.58, camPitch: 0.26, camDist: 365, camTarget: [4, 18, 72],
      angle: shiftAngles[i], caseMode: 'ghost', xray: true
    })
  }

  // 5. GIF 3: 2-Piece Slide-In Bolted Clamshell (0 -> 110 mm slide-out) & Boltless Detent Serviceability
  const serviceFrames = [
    [0, 0], [20, 0], [50, 0], [85, 0], [85, 14], [85, 22], [85, 22], [85, 12], [85, 0], [45, 0], [15, 0], [0, 0]
  ]
  for (let i = 0; i < serviceFrames.length; i++) {
    const [openDeg, slide] = serviceFrames[i]
    await capture(page, resolve(GIF_TMP, `gif03_${String(i).padStart(2, '0')}.png`), {
      camYaw: -0.78, camPitch: 0.34, camDist: 445, camTarget: [4, 24, 96],
      caseMode: 'solid', caseOpenDeg: openDeg, cassetteSlide: slide, xray: false
    })
  }

  console.log('Rendered all v8.6 WebGL stills (10 steps) and GIF frames.')
} finally {
  await browser.close()
}
