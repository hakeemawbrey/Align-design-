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
fs.mkdirSync(path.join(out, 'frames'), { recursive: true })

// stumbles: cut these ranges out of the source first. Every time in the plan stays in source
// time and is moved onto the edited timeline here. Put a cut under a B-roll so the jump doesn't show.
const cuts = (plan.cuts || []).slice().sort((a, b) => a[0] - b[0])
const at = (t) => cuts.reduce((x, [a, b]) => x - (t >= b ? b - a : t > a ? t - a : 0), t)
for (const b of plan.broll) { b.from = +at(b.from).toFixed(3); b.to = +at(b.to).toFixed(3) }
plan.bleep = plan.bleep.map(([a, b]) => [at(a), at(b)])
plan.duration = at(plan.duration)

let source = src
if (cuts.length) {
  const keep = []; let from = 0
  for (const [a, b] of cuts) { keep.push([from, a]); from = b }
  keep.push([from, null])
  const XF = 0.012 // tiny audio fades so the joins don't click
  let f = ''
  keep.forEach(([a, b], i) => {
    const end = b == null ? '' : `:end=${b}`
    f += `[0:v]trim=start=${a}${end},setpts=PTS-STARTPTS[v${i}];`
    f += `[0:a]atrim=start=${a}${end},asetpts=PTS-STARTPTS` +
      (i > 0 ? `,afade=t=in:d=${XF}` : '') + (b != null ? `,areverse,afade=t=in:d=${XF},areverse` : '') + `[a${i}];`
  })
  f += keep.map((_, i) => `[v${i}][a${i}]`).join('') + `concat=n=${keep.length}:v=1:a=1[v][a]`
  source = path.join(out, 'frames', `${plan.id}-cut.mkv`)
  execSync(`ffmpeg -v error -y -i "${src}" -filter_complex "${f}" -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 12 -pix_fmt yuv420p -c:a flac -max_muxing_queue_size 9999 "${source}"`)
  console.log(`cut ${cuts.length} stumble(s): ${cuts.reduce((s, [a, b]) => s + b - a, 0).toFixed(2)} s out`)
}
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
const audio = `[0:a]asetnsamples=n=64:p=0,volume='if(${bleeps},0,1)':eval=frame[v0];` +
  `sine=f=1000:r=44100:d=${plan.duration}:samples_per_frame=64,volume='if(${bleeps},0.32,0)':eval=frame[bp];` +
  `[v0][bp]amix=inputs=2:duration=first:normalize=0,apad=whole_dur=${plan.duration}[aout]`

// video: hard cuts to each B-roll segment, then back to the talking head
const inputs = segs.map((s) => `-itsoffset ${s.from} -i "${s.mp4}"`).join(' ')
let chain = '[0:v]scale=1080:1920,setsar=1,format=yuv420p[base0];'
segs.forEach((s, i) => {
  chain += `[base${i}][${i + 1}:v]overlay=0:0:enable='between(t,${s.from},${s.to - 0.001})':eof_action=pass[base${i + 1}];`
})
chain += `[base${segs.length}]null[vout];` + audio

const file = path.join(out, `${plan.id}.mp4`)
execSync(`ffmpeg -v error -y -i "${source}" ${inputs} -filter_complex "${chain}" -map "[vout]" -map "[aout]" ` +
  `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r ${FPS} -c:a aac -b:a 192k -movflags +faststart "${file}"`, { stdio: 'inherit' })
console.log('→', path.relative(root, file))
