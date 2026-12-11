// Render the Flora · Aries thistle cards at 600 dpi with bleed (2.75 x 3.75 in), from houston-cards/cards.html.
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright')
const D = new URL('.', import.meta.url).pathname
const T = 'file://' + D + '../../houston-cards/cards.html?view=card'
const A = (k) => `artimg=../flora/cards/art/thistle-${k}.png`
const CARDS = [
  ['aries-C', `side=front&sign=aries&plant=thistle&rarity=C&n=31&${A('C')}`],
  ['aries-MR', `side=front&sign=aries&plant=thistle&rarity=MR&n=19&${A('MR')}`],
  ['aries-GR', `side=front&sign=aries&plant=thistle&rarity=GR&n=9&${A('GR')}`],
  ['aries-UR', `side=front&sign=aries&plant=thistle&rarity=UR&n=3&${A('UR')}`],
  ['aries-SR', `side=front&sign=aries&plant=thistle&rarity=SR&n=1&${A('SR')}`],
  ['aries-MR-holo', `side=front&sign=aries&plant=thistle&rarity=MR&n=12&${A('MRholo')}`],
  ['aries-night-day', `side=front&sign=aries&plant=thistle&rarity=UR&n=5&${A('DAY')}`],
  ['aries-night-glow', `side=front&sign=aries&plant=thistle&rarity=UR&n=5&${A('GLOW')}`],
  ['aries-pair-thistle', `side=front&sign=aries&plant=thistle&rarity=C&n=31&pair=l&${A('C')}`],
  ['aries-pair-ares', `side=front&sign=aries&god=ares&rarity=C&n=31&pair=r&artimg=../guardian-print/art/ares-C.jpg`],
  ['aries-clear', `side=front&sign=aries&plant=thistle&rarity=MR&n=7&clear=1&${A('MR')}`],
  ['event-magnolia', `side=front&sign=taurus&plant=magnolia&rarity=EV&n=1&${A('EVT')}`],
  ['event-magnolia-gold', `side=front&sign=taurus&plant=magnolia&rarity=EV&n=1&${A('EVTGOLD')}`],
  ['back-flora', `side=back&back=flora`],
  ['back-seed', `side=back&back=seed&plant=thistle`],
  ['back-herbarium', `side=back&back=herbarium&plant=thistle&n=31`],
]
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
for (const [name, q] of CARDS) {
  await p.goto(`${T}&${q}`); await p.waitForLoadState('networkidle'); await p.waitForTimeout(300)
  const box = await p.locator('.card').boundingBox()
  await p.screenshot({ path: `${D}out/${name}.png`, clip: box, omitBackground: q.includes('clear=1') })
}
await b.close(); console.log('rendered', CARDS.length)
