import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const [W, H, src, out] = process.argv.slice(2).length ? process.argv.slice(2) : [1080, 1350, 'promo.html', 'Align-Pantheon-promo.png']
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 2 })
await p.goto(`file:///home/user/Align-design-/print/promo/${src}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
await p.screenshot({ path: `/home/user/Align-design-/print/promo/${out}` }); await b.close(); console.log('ok')
