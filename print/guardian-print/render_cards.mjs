// Render the Pantheon guardian print parts at 600 dpi, bleed included (2.75 x 3.75 in each):
//   cards/back.png                     the Pantheon back
//   cards/NN-sign-god-R.png            each front in each finish R (C, MR, GR, UR, SR), no serial
//   cards/serial/NN.png                the rarity code + serial "SR · № 01/50" on a transparent card, one per number
// Rarity by number, the same for every god (20 / 12 / 10 / 6 / 2 of 50): rarest get the lowest numbers.
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const GODS = [['ares','aries'],['aphrodite','taurus'],['hermes','gemini'],['artemis','cancer'],['apollo','leo'],['demeter','virgo'],
  ['athena','libra'],['hades','scorpio'],['zeus','sagittarius'],['kronos','capricorn'],['hera','aquarius'],['poseidon','pisces']]
const T = 'file:///home/user/Align-design-/print/houston-cards/cards.html?view=card'
const out = '/home/user/Align-design-/print/guardian-print/cards'
const RUN = 50
export const rarityOf = (n) => n <= 2 ? 'SR' : n <= 8 ? 'UR' : n <= 18 ? 'GR' : n <= 30 ? 'MR' : 'C'
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
async function shot(q, file, transparent = false) {
  await p.goto(`${T}&${q}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
  const box = await p.locator('.card').boundingBox()   // clip by position: in serial-only renders the card itself is hidden
  await p.screenshot({ path: `${out}/${file}`, type: 'png', omitBackground: transparent, clip: box })
}
await shot('side=back&back=pantheon', 'back.png')
for (const [i, [g, sign]] of GODS.entries()) for (const r of ['C', 'MR', 'GR', 'UR', 'SR'])
  await shot(`side=front&sign=${sign}&god=${g}&noserial=1&artimg=../guardian-print/art/${g}-${r}.jpg`, `${String(i + 1).padStart(2, '0')}-${sign}-${g}-${r}.png`)
for (let n = 1; n <= RUN; n++)
  await shot(`side=front&sign=aries&god=ares&rarity=${rarityOf(n)}&n=${n}&serialonly=1`, `serial/${String(n).padStart(2, '0')}.png`, true)
await b.close(); console.log('done')
