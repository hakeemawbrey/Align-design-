// Render the Pantheon guardian print parts at 600 dpi, bleed included (2.75 x 3.75 in each):
//   cards/back.png                     the Pantheon back
//   cards/NN-sign-god.png              each front with no serial (numbers are stamped on in the PDF)
//   cards/serial/NN.png                the rarity code + serial "GR · № NN/50" on a transparent card, one per number
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const GODS = [['ares','aries'],['aphrodite','taurus'],['hermes','gemini'],['artemis','cancer'],['apollo','leo'],['demeter','virgo'],
  ['athena','libra'],['hades','scorpio'],['zeus','sagittarius'],['kronos','capricorn'],['hera','aquarius'],['poseidon','pisces']]
const T = 'file:///home/user/Align-design-/print/houston-cards/cards.html?view=card'
const out = '/home/user/Align-design-/print/guardian-print/cards'
const RUN = 50, RARITY = 'GR'
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
async function shot(q, file, transparent = false) {
  await p.goto(`${T}&${q}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
  const box = await p.locator('.card').boundingBox()   // clip by position: in serial-only renders the card itself is hidden
  await p.screenshot({ path: `${out}/${file}`, type: 'png', omitBackground: transparent, clip: box })
}
await shot('side=back&back=pantheon', 'back.png')
for (const [i, [g, sign]] of GODS.entries())
  await shot(`side=front&sign=${sign}&god=${g}&noserial=1&artimg=../guardian-print/art/${g}.jpg`, `${String(i + 1).padStart(2, '0')}-${sign}-${g}.png`)
for (let n = 1; n <= RUN; n++)
  await shot(`side=front&sign=aries&god=ares&rarity=${RARITY}&n=${n}&serialonly=1`, `serial/${String(n).padStart(2, '0')}.png`, true)
await b.close(); console.log('done')
