import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const b = await chromium.launch()
const p0 = await b.newPage(); await p0.goto('file:///home/user/Align-design-/print/guardian-print/window.html')
const w = (await p0.locator('.art').first().boundingBox()).width; await p0.close()
const p = await b.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1267 / w })
await p.goto('file:///home/user/Align-design-/print/guardian-print/window.html'); await p.waitForLoadState('networkidle'); await p.waitForTimeout(500)
const ids = await p.$$eval('.card', (els) => els.map((e) => e.id))
for (const id of ids) {
  const god = id.split('-')[2], code = id.split('-').pop()
  await p.locator(`[id="${id}"] .art`).screenshot({ path: `art/${god}-${code}.png` })
}
await b.close(); console.log('art width css', w, 'windows', ids.length)
