// Reverse set (10 of each god): the ink-print art mirrored left to right, rendered without a serial,
// plus the 15 "RH · № NN/15" serial overlays. add_holo.py then foils everything but the art window.
import { createRequire } from 'node:module'
const { chromium } = createRequire(import.meta.url)('playwright')
const GODS = [['ares','aries'],['aphrodite','taurus'],['hermes','gemini'],['artemis','cancer'],['apollo','leo'],['demeter','virgo'],
  ['athena','libra'],['hades','scorpio'],['zeus','sagittarius'],['kronos','capricorn'],['hera','aquarius'],['poseidon','pisces']]
const T = 'file:///home/user/Align-design-/print/houston-cards/cards.html?view=card'
const out = '/home/user/Align-design-/print/guardian-print/cards'
// RUN and HOLO come from the environment (default 10 and 3): numbers 01..HOLO are RH, the rest M
const RUN = Number(process.env.RUN || 10), HOLO = Number(process.env.HOLO || 3)
const SERDIR = RUN === 10 ? 'serial-rh' : `serial-rh${RUN}`
await (await import('node:fs/promises')).mkdir(`${out}/${SERDIR}`, { recursive: true })
const b = await chromium.launch()
const p = await b.newPage({ viewport: { width: 264, height: 360 }, deviceScaleFactor: 600 / 96 })
async function shot(q, file, transparent = false) {
  await p.goto(`${T}&${q}`); await p.waitForSelector('body[data-ready="1"]'); await p.waitForLoadState('networkidle')
  await p.screenshot({ path: `${out}/${file}`, type: 'png', omitBackground: transparent, clip: await p.locator('.card').boundingBox() })
}

// 01–03 are the reverse holo (RH); 04–10 are plain mirrored cards (M)
for (let n = 1; n <= RUN; n++)
  await shot(`side=front&sign=aries&god=ares&rarity=${n <= HOLO ? 'RH' : 'M'}&run=${RUN}&n=${n}&serialonly=1`, `${SERDIR}/${String(n).padStart(2, '0')}.png`, true)
await b.close(); console.log('done')
