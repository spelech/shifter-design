import { chromium } from '@playwright/test'
import { spawn } from 'node:child_process'
import { mkdirSync } from 'node:fs'
import { resolve } from 'node:path'

const OUT_DIR = resolve('docs/public/screenshots')
mkdirSync(OUT_DIR, { recursive: true })

async function waitForServer(url, timeoutMs = 20000) {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(url)
      if (res.ok) return
    } catch {
      // retry
    }
    await new Promise((r) => setTimeout(r, 300))
  }
  throw new Error(`Timed out waiting for ${url}`)
}

const srv = spawn('npx', ['vitepress', 'preview', 'docs', '--host', '127.0.0.1', '--port', '4174'], {
  stdio: 'ignore'
})

try {
  await waitForServer('http://127.0.0.1:4174/')
  const browser = await chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist']
  })

  const desktop = await browser.newPage({ viewport: { width: 1440, height: 960 } })
  const shots = [
    ['/', '01_home_hero.png', 700],
    ['/simulator', '02_simulator_3d.png', 1800],
    ['/bom', '03_bom_quick_order.png', 500],
    ['/assembly', '04_assembly_manual.png', 600],
    ['/downloads', '05_downloads_catalog.png', 500]
  ]
  for (const [route, file, waitMs] of shots) {
    await desktop.goto(`http://127.0.0.1:4174${route}`, { waitUntil: 'networkidle' })
    await desktop.waitForTimeout(waitMs)
    await desktop.screenshot({ path: resolve(OUT_DIR, file), fullPage: false })
    console.log(`Captured ${file}`)
  }

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 } })
  await mobile.goto('http://127.0.0.1:4174/', { waitUntil: 'networkidle' })
  await mobile.waitForTimeout(500)
  await mobile.screenshot({ path: resolve(OUT_DIR, '06_mobile_responsive.png'), fullPage: false })
  console.log('Captured 06_mobile_responsive.png')

  await browser.close()
} finally {
  srv.kill()
}
