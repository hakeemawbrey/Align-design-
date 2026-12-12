// Render the Petit Beignets venue cards at 600 dpi with bleed. node render.mjs [name-prefix...]
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const D = new URL('.', import.meta.url).pathname
const ONLY = process.argv.slice(2)
const CARDS = []
for (const d of ['pop', 'ticket', 'move', 'duo', 'map', 'box']) for (const t of ['C', 'R', 'FA']) CARDS.push([`${d}-${t}`, `d=${d}&t=${t}&i=beignet`])
for (const i of ['matcha', 'boba', 'banhmi']) for (const t of ['C', 'R', 'FA']) CARDS.push([`set-${i}-${t}`, `d=pop&t=${t}&i=${i}`])
CARDS.push(['set-sugar-S', 'd=move&t=S&i=sugar'])
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 600 / 96 })
const errs = []; p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed ' + r.url()))
for (const [name, q] of CARDS) {
  if (ONLY.length && !ONLY.some(o => name.startsWith(o))) continue
  await p.goto(`file://${D}cards.html?${q}`); await p.evaluate(() => document.fonts.ready); await p.waitForLoadState('networkidle'); await p.waitForTimeout(120)
  const bad = await p.evaluate(() => { const out = []
    const R = s => { const e = document.querySelector('.card ' + s); return e && e.getBoundingClientRect() }
    const st = R('.stats'), ft = R('.foot')
    if (st && ft && st.bottom > ft.top - 1) out.push('stats>foot ' + (st.bottom - ft.top).toFixed(1))
    for (const s of ['.move', '.mv', '.mvx']) { const m = R(s); if (m && st && m.top < st.bottom - .5 && m.bottom > st.top) out.push('stats>' + s + ' ' + (st.bottom - m.top).toFixed(1)); if (m && ft && m.bottom > ft.top - .5 && !document.querySelector('.d-ticket:not(.t-FA)')) out.push(s + '>foot ' + (m.bottom - ft.top).toFixed(1)) }
    return out })
  if (bad.length) console.log(name, bad.join(', '))
  await p.locator('.card').screenshot({ path: `${D}out/${name}.png` })
}
await b.close(); console.log('done', errs)
