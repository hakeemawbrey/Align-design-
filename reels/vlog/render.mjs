// Cuts full-screen B-roll into a talking-head vlog and bleeps the swears.
//
//   node reels/vlog/render.mjs "<source.mov>" [plan.json]
//
// Needs the app clips recorded first (record.cjs → reels/out/vlog/clips/<name>/0000.jpg …).
// Writes reels/out/vlog/<plan id>.mp4.
import { createRequire } from 'node:module'
import { execSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(here, '../..')
const require = createRequire(import.meta.url)
let chromium
try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require(execSync('npm root -g').toString().trim() + '/playwright')) }

const src = process.argv[2]
const plan = JSON.parse(fs.readFileSync(process.argv[3] || path.join(here, 'day2.json'), 'utf8'))
if (!src || !fs.existsSync(src)) { console.error('usage: node reels/vlog/render.mjs <source video> [plan.json]'); process.exit(1) }

const out = path.join(root, 'reels/out/vlog')
const clips = path.join(out, 'clips')
const FPS = 30

const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } })
await page.goto(pathToFileURL(path.join(here, 'broll.html')).href)
await page.evaluate(() => document.fonts.ready)
await page.waitForTimeout(500)

const segs = []
for (const [i, b] of plan.broll.entries()) {
  const dir = path.join(out, 'frames', `${String(i).padStart(2, '0')}-${b.id}`)
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true })
  const n = Math.round((b.to - b.from) * FPS)
  let clipCount = 0
  if (b.clip) clipCount = fs.readdirSync(path.join(clips, b.clip)).length
  for (let f = 0; f < n; f++) {
    const t = f / FPS
    const opts = { ...b.opts, seed: i + 1 }
    if (b.clip) {
      const k = Math.min(clipCount - 1, Math.floor((b.clipStart || 0) + f * (b.clipSpeed || 1)))
      opts.frame = pathToFileURL(path.join(clips, b.clip, `${String(k).padStart(4, '0')}.jpg`)).href
    }
    await page.evaluate(([s, t, o]) => new Promise((res) => {
      window.draw(s, t, o)
      const img = document.querySelector('#phone .screen img')
      if (o.frame && !(img.complete && img.src === o.frame)) img.onload = () => res(); else res()
    }), [b.scene, t, opts])
    await page.screenshot({ path: path.join(dir, `${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 94 })
  }
  const mp4 = path.join(out, 'frames', `${String(i).padStart(2, '0')}-${b.id}.mp4`)
  execSync(`ffmpeg -v error -y -framerate ${FPS} -i "${dir}/%04d.jpg" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p "${mp4}"`)
  segs.push({ ...b, mp4 })
  console.log(`b-roll ${b.id}: ${n} frames`)
}
await browser.close()

// audio: the original voice with each swear replaced by a bleep
const bleeps = plan.bleep.map(([a, b]) => `between(t,${a},${b})`).join('+')
const audio = `[0:a]volume='if(${bleeps},0,1)':eval=frame[v0];` +
  `sine=f=1000:r=44100:d=${plan.duration},volume='if(${bleeps},0.32,0)':eval=frame[bp];` +
  `[v0][bp]amix=inputs=2:duration=first:normalize=0[aout]`

// video: hard cuts to each B-roll segment, then back to the talking head
const inputs = segs.map((s) => `-itsoffset ${s.from} -i "${s.mp4}"`).join(' ')
let chain = '[0:v]scale=1080:1920,setsar=1,format=yuv420p[base0];'
segs.forEach((s, i) => {
  chain += `[base${i}][${i + 1}:v]overlay=0:0:enable='between(t,${s.from},${s.to - 0.001})':eof_action=pass[base${i + 1}];`
})
chain += `[base${segs.length}]null[vout];` + audio

const file = path.join(out, `${plan.id}.mp4`)
execSync(`ffmpeg -v error -y -i "${src}" ${inputs} -filter_complex "${chain}" -map "[vout]" -map "[aout]" ` +
  `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r ${FPS} -c:a aac -b:a 192k -movflags +faststart "${file}"`, { stdio: 'inherit' })
console.log('→', path.relative(root, file))
