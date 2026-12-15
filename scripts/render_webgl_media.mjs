import { chromium } from '@playwright/test'
import { mkdirSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const REPO_ROOT = resolve('.')
const SIM_HTML = pathToFileURL(resolve(REPO_ROOT, 'cad/motion_simulator.html')).href
const GIF_TMP = resolve(process.env.SHIFTER_GIF_TMP || '/tmp/shifter_gif_frames')
const BG = [0.043, 0.067, 0.125, 1.0] // #0b1120 dark slate studio backdrop

const STEP1_BASE = [
  'base_core_rear', 'base_core_ctr', 'base_core_front', 'base_elec',
  'sw_cart_f', 'sw_cart_r', 'spring_pins', 'stop_bolts',
  'sw_base', 'sw_roller_f', 'sw_roller_r', 'raceway_wires',
  'wagos', 'pico', 'pico_pigtails', 'pico_screws', 'usb_cable'
]
const STEP2_RIG = [...STEP1_BASE, 'simlab', 'tnuts', 'pillars', 'fixed_bolts']
const STEP3_LEVER = [
  'lever_core', 'yoke_plates', 'yoke_bolts', 'bearings',
  'plunger_body', 'plunger_ball', 'couplings', 'stick', 'wire_harness'
]
const STEP4_PIVOT = [...STEP2_RIG, ...STEP3_LEVER]
const STEP5_DETENT = [...STEP4_PIVOT, 'detent_insert', 'detent_washers']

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

const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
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

  // 2. 6-step Assembly Manual PNGs (docs/assembly_assets/step_01..06.png)
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_01_base_and_stops.png'), {
    camYaw: -0.62, camPitch: 0.48, camDist: 310, camTarget: [4, 24, 20],
    visibleIds: STEP1_BASE, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_02_rig_and_cheeks.png'), {
    camYaw: -0.68, camPitch: 0.38, camDist: 350, camTarget: [4, 20, 32],
    visibleIds: STEP2_RIG, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_03_lever_core_cutaway.png'), {
    camYaw: -0.58, camPitch: 0.28, camDist: 250, camTarget: [0, 0, 72],
    visibleIds: STEP3_LEVER, xray: true, showSprings: false, showFlexWires: false
  })
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_04_pivot_bolt_stackup.png'), {
    camYaw: -0.62, camPitch: 0.34, camDist: 340, camTarget: [4, 16, 62],
    visibleIds: STEP4_PIVOT, xray: false, showSprings: true, showFlexWires: true
  })
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_05_cassette_and_preload.png'), {
    camYaw: -0.45, camPitch: 0.22, camDist: 245, camTarget: [0, 8, 34],
    visibleIds: STEP5_DETENT, xray: true, cassetteSlide: 12.0, showSprings: true, showFlexWires: false
  })
  await capture(page, resolve(REPO_ROOT, 'docs/assembly_assets/step_06_case_and_knob.png'), {
    camYaw: -0.74, camPitch: 0.30, camDist: 550, camTarget: [5, 20, 126],
    caseMode: 'solid', xray: false
  })

  // 3. GIF 1: Lever Core 6-step build sequence
  const leverStages = [
    ['lever_core'],
    ['lever_core', 'yoke_plates'],
    ['lever_core', 'yoke_plates', 'yoke_bolts'],
    ['lever_core', 'yoke_plates', 'yoke_bolts', 'bearings'],
    ['lever_core', 'yoke_plates', 'yoke_bolts', 'bearings', 'plunger_body', 'plunger_ball'],
    STEP3_LEVER
  ]
  for (let i = 0; i < leverStages.length; i++) {
    await capture(page, resolve(GIF_TMP, `gif01_${String(i).padStart(2, '0')}.png`), {
      camYaw: -0.62 + i * 0.06, camPitch: 0.30, camDist: 270, camTarget: [0, 0, 78],
      visibleIds: leverStages[i], xray: i >= 4, showSprings: false, showFlexWires: false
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

  // 5. GIF 3: 2-Piece Hinged Clamshell (0 -> 85 deg) & Top-Drop Detent Serviceability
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

  console.log('Rendered all v8.0 WebGL stills and GIF frames.')
} finally {
  await browser.close()
}
