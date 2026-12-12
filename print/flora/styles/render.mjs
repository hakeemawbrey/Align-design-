// Render the six Flora directions at 600 dpi with bleed. node render.mjs [direction...]
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const D = new URL('.', import.meta.url).pathname
const ONLY = process.argv.slice(2)
const CARDS = []
for (const d of ['wild', 'fleurs', 'noir', 'paper', 'sun', 'field', 'cel', 'wood', 'brk', 'kal', 'crest', 'bloom', 'emp', 'glass', 'riso', 'guide', 'delft', 'stitch']) for (const t of ['C', 'R', 'FA']) CARDS.push([`${d}-${t}`, `d=${d}&t=${t}`])
CARDS.push(['sun-FA-indoors', 'd=sun&t=FA&lit=0'])
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 600 / 96 })
const errs = []; p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('requestfailed', r => errs.push('failed ' + r.url()))
for (const [name, q] of CARDS) {
  if (ONLY.length && !ONLY.some(o => name.startsWith(o))) continue
  await p.goto(`file://${D}cards.html?${q}`); await p.evaluate(() => document.fonts.ready); await p.waitForLoadState('networkidle'); await p.waitForTimeout(150)
  const bad = await p.evaluate(() => { const c = document.querySelector('.card').getBoundingClientRect(), out = []
    const R = s => { const e = document.querySelector(s); return e && e.getBoundingClientRect() }
    const st = R('.stats'), ft = R('.foot'), q = R('.q'), h = R('h1, h2')
    if (st && ft && st.bottom > ft.top - 1) out.push('stats>foot ' + (st.bottom - ft.top).toFixed(1))
    if (q && st && q.bottom > st.top - 1) out.push('quote>stats ' + (q.bottom - st.top).toFixed(1))
    if (h && h.right > c.right - 12) out.push('title wide')
    for (const s of ['.tag', '.label', '.arch', '.panel', '.glass']) { const b = R(s); if (b && st && st.bottom > b.bottom - 6) out.push('stats out of ' + s) }
    return out })
  if (bad.length) console.log(name, bad.join(', '))
  await p.locator('.card').screenshot({ path: `${D}out/${name}.png` })
}
await b.close(); console.log('done', errs)
