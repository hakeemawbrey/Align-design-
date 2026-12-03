// Reverse set (15 of each god): the ink-print art mirrored left to right, rendered without a serial,
// plus the 15 "RH · № NN/15" serial overlays. add_holo.py then foils everything but the art window.
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const GODS = [['ares','aries'],['aphrodite','taurus'],['hermes','gemini'],['artemis','cancer'],['apollo','leo'],['demeter','virgo'],
  ['athena','libra'],['hades','scorpio'],['zeus','sagittarius'],['kronos','capricorn'],['hera','aquarius'],['poseidon','pisces']]
const T = 'file:///home/user/Align-design-/print/houston-cards/cards.html?view=card'
const out = '/home/user/Align-design-/print/guardian-print/cards'
const RUN = 15
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
async function shot(q, file, transparent = false) {
  await p.goto(`${T}&${q}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
  await p.screenshot({ path: `${out}/${file}`, type: 'png', omitBackground: transparent, clip: await p.locator('.card').boundingBox() })
}

// 01–05 are the reverse holo (RH); 06–15 are plain mirrored cards (M)
for (let n = 1; n <= RUN; n++)
  await shot(`side=front&sign=aries&god=ares&rarity=${n <= 5 ? 'RH' : 'M'}&run=${RUN}&n=${n}&serialonly=1`, `serial-rh/${String(n).padStart(2, '0')}.png`, true)
await b.close(); console.log('done')
