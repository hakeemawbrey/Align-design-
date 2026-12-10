// Renders the invite ads from ad.html.
//   node render.js                 → all stills and videos
//   node render.js stills 333      → just the 333 still
//   node render.js videos 22 33    → just those videos
// Stills: out/still/invite-N.png (1080 × 1080). Videos: out/video/invite-N.mp4 (1080 × 1080, 30 fps, 8 s, H.264 + AAC).
// Videos use the soundtrack in out/sound.wav: run `python3 sound.py` first.
const { chromium } = require('playwright')
const { spawn } = require('child_process')
const fs = require('fs')
const path = require('path')

const NUMBERS = ['22', '33', '44', '55', '77', '111', '222', '333']
const FPS = 30
const here = __dirname
const LEN = process.env.LEN === '10' ? 10 : 8 // LEN=10 node render.js videos 333 → the 10 s cut
const SUFFIX = LEN === 10 ? '-10s' : ''
const page_url = n => 'file://' + path.join(here, 'ad.html') + `?n=${n}` + (LEN === 10 ? '&len=10' : '')

const [mode = 'all', ...picked] = process.argv.slice(2)
const nums = picked.length ? picked : NUMBERS

async function open(browser, url) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 })
  await p.goto(url)
  await p.evaluate(() => document.fonts.ready)
  await p.waitForTimeout(300)
  return p
}

async function still(browser, n) {
  fs.mkdirSync(path.join(here, 'out/still'), { recursive: true })
  const p = await open(browser, page_url(n) + '&still=1')
  await p.screenshot({ path: path.join(here, `out/still/invite-${n}.png`) })
  await p.close()
  console.log('still', n)
}

async function video(browser, n) {
  if (!fs.existsSync(path.join(here, `out/sound${SUFFIX}.wav`))) throw new Error('run python3 sound.py first (makes out/sound.wav)')
  fs.mkdirSync(path.join(here, 'out/video'), { recursive: true })
  const p = await open(browser, page_url(n))
  const dur = await p.evaluate(() => window.DURATION)
  const out = path.join(here, `out/video/invite-${n}${SUFFIX}.mp4`)
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', path.join(here, `out/sound${SUFFIX}.wav`), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] })
  const done = new Promise((res, rej) => ff.on('close', c => c ? rej(new Error('ffmpeg ' + c)) : res()))
  for (let f = 0; f < dur * FPS; f++) {
    await p.evaluate(t => window.setT(t), f / FPS)
    const buf = await p.screenshot({ type: 'jpeg', quality: 95 })
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r))
  }
  ff.stdin.end()
  await done
  await p.close()
  console.log('video', n)
}

;(async () => {
  const browser = await chromium.launch()
  if (mode === 'all' || mode === 'stills') await Promise.all(nums.map(n => still(browser, n)))
  if (mode === 'all' || mode === 'videos') {
    const queue = [...nums]
    await Promise.all([0, 1].map(async () => { while (queue.length) await video(browser, queue.shift()) }))
  }
  await browser.close()
})()
