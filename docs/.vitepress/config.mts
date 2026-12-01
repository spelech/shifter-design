import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

const base =
  process.env.VITEPRESS_BASE ||
  (process.env.DEPLOY_PAGES === 'true' ? '/shifter-design/' : '/')

export default withMermaid(
  defineConfig({
    title: 'Sequential Sim Shifter v6.4',
    description:
      'Open-source 52 mm enclosed all-metal sequential sim racing shifter built around STEP-verified McMaster-Carr industrial hardware ($84.88 core kit MSRP).',
    base,
    appearance: 'dark',
    srcExclude: ['assembly_hub/**', 'superpowers/**'],
    ignoreDeadLinks: [
      /\/downloads\//,
      /\.\.\/cad\//
    ],
    head: [
      ['link', { rel: 'icon', type: 'image/svg+xml', href: `${base}icon.svg` }]
    ],
    themeConfig: {
      logo: '/icon.svg',
      siteTitle: 'Sequential Shifter v6.4',
      outline: {
        level: [2, 3],
        label: 'On this page'
      },
      search: {
        provider: 'local'
      },
      nav: [
        { text: 'Home', link: '/' },
        { text: '3D Simulator', link: '/simulator' },
        { text: 'Build Guide', link: '/assembly' },
        { text: 'BOM (MSRP)', link: '/bom' },
        { text: 'Engineering', link: '/engineering' },
        { text: 'Downloads', link: '/downloads' }
      ],
      sidebar: [
        {
          text: 'Interactive Showcase',
          collapsed: false,
          items: [
            { text: 'Overview', link: '/' },
            { text: '3D Motion & Stress Lab', link: '/simulator' },
            { text: 'STLs & CAD Downloads', link: '/downloads' }
          ]
        },
        {
          text: 'Build & Hardware',
          collapsed: false,
          items: [
            { text: 'Priced Bill of Materials', link: '/bom' },
            { text: 'Illustrated Assembly Manual', link: '/assembly' }
          ]
        },
        {
          text: 'Engineering & Evolution',
          collapsed: false,
          items: [
            { text: 'v6.4 Load Path & Verification', link: '/engineering' },
            { text: 'v6 Enclosed Case Design', link: '/v6-enclosed-case-sleeve-design' },
            { text: 'v5 Curved 3-Pocket Cassette', link: '/v5-symmetric-3pocket-plunger-design' },
            { text: 'v4 Vertical Die-Spring Core', link: '/v4-vertical-spring-design' },
            { text: 'Release Changelog', link: '/changelog' }
          ]
        }
      ],
      socialLinks: [
        { icon: 'github', link: 'https://github.com/spelech/shifter-design' }
      ],
      footer: {
        message: 'Open-Source Parametric CAD · STEP-Verified McMaster-Carr Hardware · Zero Printed Load Threads',
        copyright: 'MIT License · Steven T. Pelech'
      }
    },
    mermaid: {
      theme: 'dark'
    }
  })
)
