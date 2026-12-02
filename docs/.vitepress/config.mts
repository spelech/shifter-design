import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

const base =
  process.env.VITEPRESS_BASE ||
  (process.env.DEPLOY_PAGES === 'true' ? '/shifter-design/' : '/')

export default withMermaid(
  defineConfig({
    title: 'Sequential Sim Shifter',
    description:
      'Open-source 52 mm enclosed all-metal sequential sim racing shifter built from standard industrial hardware and 3D-printed housings.',
    base,
    appearance: 'dark',
    srcExclude: ['assembly_hub/**', 'superpowers/**', 'v4-*.md', 'v5-*.md', 'v6-*.md'],
    ignoreDeadLinks: [
      /\/downloads\//,
      /\.\.\/cad\//
    ],
    head: [
      ['link', { rel: 'icon', type: 'image/svg+xml', href: `${base}icon.svg` }]
    ],
    themeConfig: {
      logo: '/icon.svg',
      siteTitle: 'Sequential Sim Shifter',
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
        { text: 'Bill of Materials', link: '/bom' },
        { text: 'Mechanical Design', link: '/engineering' },
        { text: 'Downloads', link: '/downloads' }
      ],
      sidebar: [
        {
          text: 'Interactive Showcase',
          collapsed: false,
          items: [
            { text: 'Overview', link: '/' },
            { text: '3D Motion & Force Lab', link: '/simulator' },
            { text: 'STLs & CAD Downloads', link: '/downloads' }
          ]
        },
        {
          text: 'Build & Hardware',
          collapsed: false,
          items: [
            { text: 'Bill of Materials', link: '/bom' },
            { text: 'Illustrated Assembly Manual', link: '/assembly' }
          ]
        },
        {
          text: 'Engineering',
          collapsed: false,
          items: [
            { text: 'Mechanical Design & Verification', link: '/engineering' },
            { text: 'Design Changelog', link: '/changelog' }
          ]
        }
      ],
      socialLinks: [
        { icon: 'github', link: 'https://github.com/spelech/shifter-design' }
      ],
      footer: {
        message: 'Open-Source Parametric CAD · All-Metal Primary Load Path · Zero Printed Load Threads',
        copyright: 'MIT License · Steven T. Pelech'
      }
    },
    mermaid: {
      theme: 'dark',
      htmlLabels: false,
      flowchart: {
        htmlLabels: false,
        padding: 20,
        nodeSpacing: 44,
        rankSpacing: 52,
        useMaxWidth: true
      },
      themeVariables: {
        fontSize: '13px',
        fontFamily: 'ui-sans-serif, system-ui, -apple-system, sans-serif'
      }
    }
  })
)
