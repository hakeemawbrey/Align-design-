import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 })
await p.goto('file:///home/user/Align-design-/print/promo/promo.html'); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
await p.screenshot({ path: '/home/user/Align-design-/print/promo/Align-Pantheon-promo.png' }); await b.close(); console.log('ok')
