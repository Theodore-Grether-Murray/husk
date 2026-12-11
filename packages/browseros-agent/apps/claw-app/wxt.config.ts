import { REPORTER_EXTENSION_ID } from '@browseros/diagnostics/contract'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'wxt'

// `entrypoints/newtab/` is WXT's conventional new-tab entrypoint. WXT
// auto-wires manifest.chrome_url_overrides.newtab to point at the
// generated newtab.html, so no hand-rolled override needed.
//
// `browserOS` is BrowserOS Chromium's permission gate for the
// new-tab override and the cockpit-adjacent surfaces.
// Husk fork: VITE_HUSK=1 builds the Husk app extension: its own name, its own key (so its
// own extension ID, mpgccnbamihklmidnpgofjbaijlkmlgj) and Husk's update feed.
const IS_HUSK = process.env.VITE_HUSK === '1'
const HUSK_EXTENSION_KEY =
  'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAtzOFGS1BovQQAlbnXtbWKgI9Tv9P6Iyi2aFZwSGaaMKCE7Dgx6AmBWLoXN3V9xp2SN4MlajfJHwVL1tmLAlNv6Gw55+VwW5UzAfIvu4/08n/IoLKaN95EF7DcWvtP0KvqpKk7A6WuFzGSq9wWtdblsKE7d7bVj1cthH7UnV9i9/DQwySK+uUR5C0Y/BzRPStAwPBdArjIeo2utRwpXW+WimMQD1AFWrEedew/M1Y5L9IZWYIWDD/wuWgzivPxcfs+Dk2CHgwgMRgIP5WjHjNcUampmzoH5Cdyx7t5VcZB5gtiM2fzYvEcqkEw1qRllSX94X96bagwtvdcc2W4r4IUwIDAQAB'

export default defineConfig({
  outDir: 'dist',
  modules: ['@wxt-dev/module-react'],
  manifest: {
    name: IS_HUSK ? 'Husk' : 'BrowserOS neo',
    externally_connectable: { ids: [REPORTER_EXTENSION_ID] },
    description: IS_HUSK
      ? 'Husk — the browser that does the task for you.'
      : 'BrowserOS neo — the browser for AI agents.',
    key: IS_HUSK
      ? HUSK_EXTENSION_KEY
      : 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAyXbY2XVCs1/yJqGd53ei1rHdoUGIvZ8uq+x9YKmUc+jnb6NogIrq0USPeRNb6uzszio45GR8BW0O0pgbFKmhlhrCwgs9gEW8mufksE29E1g8Q2ug1sowzj38X6jmitO4I9cBbQMx7+gJZJS8pS5DZ+V7Bl8Uka2LWHMTP/Pf10YjbeNNCA0wj6kQkkTb8lg80r5Vm+gFqyo2xDFaxj8lN2kE73yFBjCt6B4ycntXvnnUTPX4IJqH+eQuwsFWPuqdYEwdvaaIOQ+lCxcYyZusX58zhxr0pkMxQjnEoJqAk6Av5O/JiNIOZYzbwUjm6aA+p9j9/6xzvmG+Lvp74Dk9pwIDAQAB',
    update_url: IS_HUSK
      ? 'https://cdn.huskbrowser.com/extensions/update-manifest.xml'
      : 'https://cdn.browseros.com/extensions/update-manifest.xml',
    // Keep shared permissions in sync with apps/app/wxt.config.ts; additions
    // re-prompt or disable existing installs on update.
    permissions: [
      'system.cpu',
      'system.memory',
      'topSites',
      'storage',
      'unlimitedStorage',
      'scripting',
      'tabs',
      'tabGroups',
      'sidePanel',
      'bookmarks',
      'history',
      'browserOS',
      'alarms',
      'webNavigation',
      // Older packaged servers still query this worker for download metadata. New servers
      // use CDP and work with the extension disabled; retain permission during that rollout.
      'downloads',
      'notifications',
      'favicon',
    ],
    // Recording is universal; the local server owns tab attribution.
    host_permissions: ['http://127.0.0.1/*', '<all_urls>'],
    action: {
      default_icon: {
        16: 'icon/16.png',
        32: 'icon/32.png',
        48: 'icon/48.png',
        128: 'icon/128.png',
      },
      default_title: 'BrowserOS neo',
    },
  },
  vite: () => ({
    plugins: [tailwindcss()],
    // Vite's default dependency scan crawls every .html under the root and
    // skips build.outDir, but WXT passes outDir as an absolute path, so the
    // skip never matches. A previous run's dist/chrome-mv3-dev/newtab.html is
    // then scanned while WXT deletes it, the scan fails with ENOENT, and dev
    // starts without pre-bundled dependencies. Scan only the source pages.
    optimizeDeps: { entries: ['entrypoints/**/*.html'] },
  }),
})
