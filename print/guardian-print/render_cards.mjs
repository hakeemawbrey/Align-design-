// Render the 12 guardian fronts and the Pantheon back at 600 dpi, bleed included
// (2.75 x 3.75 in: the 2.5 x 3.5 in card plus 1/8 in on every side).
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const GODS = [['ares','aries'],['aphrodite','taurus'],['hermes','gemini'],['artemis','cancer'],['apollo','leo'],['demeter','virgo'],
  ['athena','libra'],['hades','scorpio'],['zeus','sagittarius'],['kronos','capricorn'],['hera','aquarius'],['poseidon','pisces']]
const T = 'file:///home/user/Align-design-/print/houston-cards/cards.html?view=card'
const out = '/home/user/Align-design-/print/guardian-print/cards'
const n = process.argv[2] || '1'
const b = await chromium.launch()
async function shot(q, file) {
  const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
  await p.goto(`${T}&${q}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
  await p.locator('.card').screenshot({ path: `${out}/${file}`, type: 'png' })
  await p.close()
}
await shot('side=back&back=pantheon', 'back.png')
for (const [i, [g, sign]] of GODS.entries())
  await shot(`side=front&sign=${sign}&god=${g}&rarity=GR&n=${n}&artimg=../guardian-print/art/${g}.jpg`, `${String(i + 1).padStart(2, '0')}-${sign}-${g}.png`)
await b.close(); console.log('done')
