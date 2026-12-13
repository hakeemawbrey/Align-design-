// Render the Petit Beignets venue cards at 600 dpi with bleed. node render.mjs [name-prefix...]
// house-*: the house frame (houston-cards/cards.html + ../venue.js); the rest: cards.html directions.
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const D = new URL('.', import.meta.url).pathname
const ONLY = process.argv.slice(2)
const HOUSE = `file://${D}../../houston-cards/cards.html?view=card&side=front&sign=leo&venue=petit-beignets&ground=css`
const W = (k) => `artimg=../venues/petit-beignets/win/${k}.png`
export const CARDS = [
  // the house ladder on the place card, and the menu set at common
  ['house-place-C', `${HOUSE}&item=place&rarity=C&n=41&${W('place-C')}`],
  ['house-place-MR', `${HOUSE}&item=place&rarity=MR&n=19&${W('place-MR')}`],
  ['house-place-GR', `${HOUSE}&item=place&rarity=GR&n=8&${W('place-GR')}`],
  ['house-place-UR', `${HOUSE}&item=place&rarity=UR&n=3&${W('place-UR')}`],
  ['house-place-SR', `${HOUSE}&item=place&rarity=SR&n=1&${W('place-SR')}`],
  ['house-beignet-C', `${HOUSE}&item=beignet&rarity=C&n=12&${W('beignet-C')}`],
  ['house-matcha-C', `${HOUSE}&item=matcha&rarity=C&n=27&${W('matcha-C')}`],
  ['house-tapioca-C', `${HOUSE}&item=tapioca&rarity=C&n=33&${W('tapioca-C')}`],
  ['house-coffee-C', `${HOUSE}&item=coffee&rarity=C&n=50&${W('coffee-C')}`],
  ['house-banhmi-C', `${HOUSE}&item=banhmi&rarity=C&n=6&${W('banhmi-C')}`],
  ['house-matcha-GR', `${HOUSE}&item=matcha&rarity=GR&n=4&${W('matcha-GR')}`],
  ['house-sugar-SR', `${HOUSE}&item=sugar&rarity=SR&n=1&${W('sugar-SR')}`],
]
const LW = (k) => `artimg=../venues/petit-beignets/win/logo-${k}.png`
for (const [t, n] of [['C', 41], ['MR', 19], ['GR', 8], ['UR', 3], ['SR', 1]]) CARDS.push([`logo-place-${t}`, `${HOUSE}&item=place&rarity=${t}&n=${n}&${LW(t)}`])
for (const [i, n] of [['beignet', 12], ['matcha', 27], ['tapioca', 33], ['coffee', 50], ['banhmi', 6], ['sugar', 2]]) CARDS.push([`logo-${i}-C`, `${HOUSE}&item=${i}&rarity=C&n=${n}&${LW(i)}`])
for (const [fx, t, n, w, i] of [['holo', 'HR', 14, 'C', 'place'], ['reverse', 'RH', 22, 'C', 'place'], ['etched', 'TX', 9, 'C', 'place'], ['extended', 'EX', 11, 'C', 'place'], ['fullart', 'FA', 5, 'C', 'place'], ['popout', 'AA', 3, 'C', 'place'], ['gold', 'GD', 2, 'SR', 'sugar'], ['serial', 'SN', 1, 'C', 'place'], ['promo', 'PR', 30, 'C', 'place']])
  CARDS.push([`tcg-${fx}`, `${HOUSE}&item=${i}&rarity=${t}&n=${n}&${LW(w)}&vfx=${fx}`])
for (const [i, fx, t, n, w] of [['place', 'popout', 'AA', 3, 'C'], ['sugar', 'gold', 'GD', 2, 'SR'], ['beignet', 'holo', 'HR', 14, 'beignet'], ['matcha', 'holo', 'HR', 15, 'matcha'], ['tapioca', 'reverse', 'RH', 22, 'tapioca'], ['coffee', 'etched', 'TX', 9, 'coffee'], ['banhmi', 'extended', 'EX', 11, 'C'], ['place', 'promo', 'PR', 30, 'C'], ['place', '', 'C', 41, 'C']])
  CARDS.push([`rules-${i}-${fx || 'plain'}`, `${HOUSE}&item=${i}&rarity=${t}&n=${n}&${LW(w)}${fx ? '&vfx=' + fx : ''}&rules`])
const EV = (q) => `file://${D}event.html?${q}`
for (const [s, c] of [['classic', 'table'], ['classic', 'special'], ['fusion', 'bite'], ['fusion', 'green'], ['fusion', 'straws'], ['fusion', 'drip'], ['full', 'rush'], ['full', 'sweet'], ['invite', 'table'], ['back', 'table']])
  CARDS.push([`ev-${s}-${c}`, EV(`s=${s}&c=${c}`)])
const HERO = (q) => `file://${D}hero.html?${q}`
const HDIRS = [['dust', 'sugar', 'p=sugar'], ['neon', 'place'], ['chrome', 'beignet'], ['glass', 'place'], ['patent', 'beignet'], ['royal', 'beignet'], ['ukiyo', 'matcha'], ['flash', 'sugar'], ['riso', 'banhmi']]
for (const [d, i, x] of HDIRS) for (const [t, n] of [['C', 41], ['GR', 8], ['SR', 1]]) CARDS.push([`hero-${d}-${t}`, HERO(`d=${d}&t=${t}&i=${i}&n=${n}&${x || ''}`)])
const ODIRS = [['pop', 'sugar'], ['poster', 'place'], ['crate', 'beignet'], ['sun', 'tapioca'], ['lino', 'coffee'], ['riso2', 'matcha']]
for (const [d, i] of ODIRS) for (const [t, n] of [['C', 41], ['GR', 8], ['SR', 1]]) CARDS.push([`or-${d}-${t}`, HERO(`d=${d}&t=${t}&i=${i}&n=${n}`)])
for (const i of ['beignet', 'tapioca', 'sugar', 'coffee']) CARDS.push([`or-riso2-${i}`, HERO(`d=riso2&t=C&i=${i}&n=23`)])
for (const [p, i] of [['matcha', 'matcha'], ['taro', 'tapioca'], ['cocoa', 'coffee'], ['thai', 'tapioca']]) CARDS.push([`hero-dust-${p}`, HERO(`d=dust&t=C&i=${i}&p=${p}&n=17`)])
if (import.meta.url === `file://${process.argv[1]}`) {
  const b = await chromium.launch()
  const p = await b.newPage({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 600 / 96 })
  const errs = []; p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message)); p.on('requestfailed', r => errs.push('failed ' + r.url()))
  for (const [name, url] of CARDS) {
    if (ONLY.length && !ONLY.some(o => name.startsWith(o))) continue
    await p.goto(url); await p.evaluate(() => document.fonts.ready); await p.waitForLoadState('networkidle'); await p.waitForTimeout(250)
    const bad = await p.evaluate(() => { const R = s => { const e = document.querySelector('.card ' + s); return e && e.getBoundingClientRect() }
      const r = R('.reads'), f = R('.foot'), q = R('.q'); const o = []
      if (r && f && r.bottom > f.top - 1) o.push('reads>foot ' + (r.bottom - f.top).toFixed(1))
      if (q && r && q.bottom > r.top - .5 && getComputedStyle(document.querySelector('.card .q')).display !== 'none') o.push('quote>reads ' + (q.bottom - r.top).toFixed(1))
      return o })
    if (bad.length) console.log(name, bad.join(', '))
    await p.locator('.card').screenshot({ path: `${D}out/${name}.png` })
  }
  await b.close(); console.log('done', errs)
}
