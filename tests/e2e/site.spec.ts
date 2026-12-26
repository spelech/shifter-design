import { readdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { test, expect, type Page } from '@playwright/test'

const ROUTES = ['/', '/simulator', '/bom', '/assembly', '/engineering', '/downloads']
const PRINTED_STL_FILES = readdirSync(resolve(process.cwd(), 'cad/stl')).filter((f) => f.endsWith('.stl')).sort()

async function assertZeroHorizontalOverflow(page: Page, route: string) {
  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth
  }))
  expect(
    metrics.scrollWidth,
    `Horizontal overflow detected on ${route}: scrollWidth=${metrics.scrollWidth} > innerWidth=${metrics.innerWidth}`
  ).toBeLessThanOrEqual(metrics.innerWidth + 1)
}

test.describe('VitePress Showcase E2E & Layout Stability Audit', () => {
  for (const route of ROUTES) {
    test(`renders ${route} cleanly with zero horizontal overflow`, async ({ page }) => {
      const response = await page.goto(route, { waitUntil: 'networkidle' })
      expect(response?.ok()).toBeTruthy()
      await assertZeroHorizontalOverflow(page, route)
    })
  }

  test('interactive 3D simulator iframe loads articulated WebGL scene', async ({ page }) => {
    await page.goto('/simulator', { waitUntil: 'networkidle' })
    const iframeEl = page.locator('iframe.sim-iframe')
    await expect(iframeEl).toBeVisible()
    const frame = page.frameLocator('iframe.sim-iframe')
    await expect(frame.locator('#glCanvas')).toBeVisible()
    await expect(frame.locator('#btnFlickUp')).toBeVisible()
    await expect(frame.locator('#partsCountLabel')).toContainText('visible', { timeout: 15000 })
    await frame.locator('button[data-pose="12.94,0"]').click()
    await expect(frame.locator('#gearBadge')).toContainText('USB BTN 1: UPSHIFT (+12.9°', { timeout: 15000 })
    await frame.locator('button[data-pose="-12.94,2.0"]').click()
    await expect(frame.locator('#gearBadge')).toContainText('USB BTN 4: REVERSE (-12.9°', { timeout: 15000 })
  })

  test('BOM McMaster quick-order widget switches modes cleanly', async ({ page }) => {
    await page.goto('/bom', { waitUntil: 'networkidle' })
    await expect(page.locator('.qo-pre')).toContainText('5537T951 2')
    await expect(page.locator('.qo-pre')).not.toContainText('7618K614 1')
    await page.getByRole('button', { name: /1-Box All Bulk Packs/i }).click()
    await expect(page.locator('.qo-pre')).toContainText('7618K614 1')
    await expect(page.locator('.qo-pre')).toContainText('91259A621 2')
  })

  test('Assembly manual loads step renders and animated GIFs without broken images', async ({ page }) => {
    await page.goto('/assembly', { waitUntil: 'networkidle' })
    const brokenImages = await page.evaluate(() => {
      const imgs = Array.from(document.querySelectorAll('.vp-doc img')) as HTMLImageElement[]
      return imgs.filter((img) => !img.complete || img.naturalWidth === 0).map((img) => img.src)
    })
    expect(brokenImages, `Broken assembly images: ${brokenImages.join(', ')}`).toEqual([])
  })

  test('Downloads catalog exposes all printable STLs, HLR drawings, and GLB bundles', async ({ page }) => {
    await page.goto('/downloads', { waitUntil: 'networkidle' })
    const stlLinks = page.locator('a[download$=".stl"]')
    await expect(stlLinks).toHaveCount(PRINTED_STL_FILES.length)
    for (const stl of ['base_core.stl', 'base_electronics.stl', 'switch_mount_rear.stl', 'switch_mount_front.stl', 'switch_cam_rear.stl', 'switch_cam_front.stl', 'pico_keeper.stl', 'case_rear.stl', 'case_front.stl', 'knob_24mm_arcade.stl']) {
      await expect(page.locator(`a[download="${stl}"]`)).toBeVisible()
    }
    await expect(page.locator('a[download="sequential_shifter_colored.glb"]')).toBeVisible()
    await expect(page.locator('a[download="lever_core_sheet.svg"]')).toBeVisible()
  })
})
