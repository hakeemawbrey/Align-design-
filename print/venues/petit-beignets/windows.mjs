// Save each art window of window.html at 600 dpi into win/.
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const D = new URL('.', import.meta.url).pathname
const b = await chromium.launch()
const p0 = await b.newPage(); await p0.goto('file://' + D + 'window.html')
const w = (await p0.locator('.art').first().boundingBox()).width; await p0.close()
const p = await b.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 1267 / w })
await p.goto('file://' + D + 'window.html'); await p.waitForLoadState('networkidle'); await p.waitForTimeout(800)
for (const id of await p.$$eval('.card', (els) => els.map((e) => e.id)))
  await p.locator(`[id="${id}"] .art`).screenshot({ path: D + `win/${id}.png` })
await b.close(); console.log('done')
