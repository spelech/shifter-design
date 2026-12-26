import { defineConfig, devices } from '@playwright/test'

const headlessEnv: Record<string, string> = {}
for (const [key, value] of Object.entries(process.env)) {
  if (value !== undefined && key !== 'DISPLAY' && key !== 'WAYLAND_DISPLAY') {
    headlessEnv[key] = value
  }
}

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:4173',
    trace: 'on-first-retry',
    launchOptions: {
      env: headlessEnv,
      args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-webgl', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
    }
  },
  projects: [
    {
      name: 'desktop-chromium',
      use: { ...devices['Desktop Chrome'], viewport: { width: 1440, height: 900 } }
    },
    {
      name: 'mobile-chromium',
      use: { ...devices['Pixel 7'], viewport: { width: 390, height: 844 } }
    }
  ],
  webServer: {
    command: 'npx vitepress preview docs --host 127.0.0.1 --port 4173',
    url: 'http://127.0.0.1:4173/',
    env: { VITEPRESS_BASE: '/' },
    reuseExistingServer: !process.env.CI,
    timeout: 60000
  }
})
