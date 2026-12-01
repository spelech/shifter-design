import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import SimulatorFrame from './components/SimulatorFrame.vue'
import McmasterQuickOrder from './components/McmasterQuickOrder.vue'
import DownloadCatalog from './components/DownloadCatalog.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('SimulatorFrame', SimulatorFrame)
    app.component('McmasterQuickOrder', McmasterQuickOrder)
    app.component('DownloadCatalog', DownloadCatalog)
  }
} satisfies Theme
