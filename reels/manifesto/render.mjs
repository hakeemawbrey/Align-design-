// Render Align manifesto reels: script JSON → frames (engine.js in Chromium) → score (score.py) → MP4.
//
//   node reels/manifesto/render.mjs                 # every script
//   node reels/manifesto/render.mjs dead souls      # by id (substring)
//   node reels/manifesto/render.mjs --stills dead   # contact sheet of each shot, seconds
//   node reels/manifesto/render.mjs --seed 2 dead   # same words, other pictures from the library
//   node reels/manifesto/render.mjs --jobs 2
//
// Pictures are named in scripts as library refs: "@pool", "@pool#tag", "@pool#tag1+tag2", "@pool/<id>",
// "@clip#tag" (motion clips). The same ref string is the same picture everywhere in a reel; add "~2" to get
// a different one from the same query. Output: reels/manifesto/out/<id>.mp4, .web.mp4, .cover.jpg, .credits.txt

import { spawn, execFileSync } from 'node:child_process'
import { existsSync, readdirSync, readFileSync, mkdirSync, writeFileSync, rmSync } from 'node:fs'
import { createRequire } from 'node:module'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const require = createRequire(import.meta.url)
let chromium
try { ({ chromium } = require('playwright')) } catch { ({ chromium } = createRequire(path.join(HERE, '../../carousel/package.json'))('playwright')) }

const args = process.argv.slice(2)
const flag = (n) => args.includes(n)
const opt = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d }
const stills = flag('--stills')
const jobs = Number(opt('--jobs', 1))
const seed = Number(opt('--seed', 0))
const only = opt('--only') // render only up to N seconds (preview)
const outDir = path.resolve(opt('--out', path.join(HERE, 'out')))
const picks = args.filter((a, i) => !a.startsWith('--') && !['--jobs', '--out', '--seed', '--only'].includes(args[i - 1]))

const scriptsDir = path.join(HERE, 'scripts')
let files = readdirSync(scriptsDir).filter((f) => f.endsWith('.json')).sort()
if (picks.length) files = files.filter((f) => picks.some((p) => f.includes(p)))
mkdirSync(outDir, { recursive: true })

// ---------- library ----------
const LIB = path.join(HERE, 'library')
const pools = {}
for (const f of existsSync(path.join(LIB, 'pools')) ? readdirSync(path.join(LIB, 'pools')) : []) {
  if (!f.endsWith('.json')) continue
  const p = JSON.parse(readFileSync(path.join(LIB, 'pools', f), 'utf8'))
  const name = f.replace(/\.json$/, '')
  pools[name] = (p.images || p.clips || []).map((im) => ({ ...im, pool: name }))
}

function rng(s) { let x = s >>> 0 || 1; return () => ((x = Math.imul(x ^ (x >>> 15), 2246822507) ^ Math.imul(x ^ (x >>> 13), 3266489909)) >>> 0) / 4294967296 }
function strHash(s) { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) } return h >>> 0 }

function resolver(scriptId) {
  const used = new Set()
  const cache = {}
  return (ref) => {
    if (cache[ref]) return cache[ref]
    const m = ref.match(/^@([\w-]+)(?:\/([^#~]+))?(?:#([^~]+))?(?:~(\d+))?$/)
    if (!m) throw new Error(`bad ref ${ref}`)
    const [, poolName, id, tags] = m
    const name = poolName === 'clip' ? 'motion' : poolName
    let cands = pools[name] || []
    if (id) cands = cands.filter((c) => c.id === id)
    else if (!(tags || '').includes('nude')) cands = cands.filter((c) => !(c.tags || []).includes('nude'))
    if (tags) {
      const want = tags.split('+')
      const all = cands.filter((c) => want.every((t) => (c.tags || []).includes(t)))
      const some = cands.filter((c) => want.some((t) => (c.tags || []).includes(t)))
      cands = all.length ? all : some.length ? some : cands
    }
    if (poolName !== 'clip') cands = cands.filter((c) => existsSync(path.join(LIB, 'img', c.pool, c.file)))
    else cands = cands.filter((c) => existsSync(path.join(LIB, 'clips', c.file)))
    if (!cands.length && poolName !== 'clip') {
      console.warn(`  ! ${ref}: nothing in the library yet, using any picture`)
      cands = Object.values(pools).flat().filter((c) => c.file && existsSync(path.join(LIB, 'img', c.pool, c.file)))
    }
    if (!cands.length) { cache[ref] = null; return null }
    const r = rng(strHash(scriptId + ref) + seed * 7919)
    const fresh = cands.filter((c) => !used.has(c.pool + c.id))
    const list = fresh.length ? fresh : cands
    const pick = list[Math.floor(r() * list.length)]
    used.add(pick.pool + pick.id)
    cache[ref] = pick
    return pick
  }
}

function collectRefs(o, out = new Set()) {
  if (typeof o === 'string') { if (o.startsWith('@')) out.add(o) } else if (Array.isArray(o)) o.forEach((x) => collectRefs(x, out))
  else if (o && typeof o === 'object') Object.values(o).forEach((x) => collectRefs(x, out))
  return out
}

// ---------- serving ----------
const HOST = 'http://manifesto.local/'
const FONTS = [
  ['Inter', 'fonts/Inter.ttf', 'normal', '100 900'],
  ['Anton', 'fonts/Anton-Regular.ttf', 'normal', '400'],
  ['Big Shoulders Display', 'fonts/BigShouldersDisplay.ttf', 'normal', '100 900'],
  ['Bebas Neue', 'fonts/BebasNeue-Regular.ttf', 'normal', '400'],
  ['Six Caps', 'fonts/SixCaps.ttf', 'normal', '400'],
  ['EB Garamond', 'fonts/EBGaramond-Italic.ttf', 'italic', '400 800'],
  ['EB Garamond', 'fonts/EBGaramond.ttf', 'normal', '400 800'],
  ['UnifrakturMaguntia', 'fonts/UnifrakturMaguntia-Book.ttf', 'normal', '400'],
  ['Pinyon Script', 'fonts/PinyonScript-Regular.ttf', 'normal', '400'],
  ['Playfair Display', 'fonts/PlayfairDisplay-Italic.ttf', 'italic', '400 900'],
  ['Cinzel', 'fonts/Cinzel.ttf', 'normal', '400 900'],
  ['Space Mono', 'fonts/SpaceMono-Regular.ttf', 'normal', '400'],
  ['Monoton', 'fonts/Monoton-Regular.ttf', 'normal', '400'],
].map(([f, p, s, w]) => [f, HOST + p, s, w])
const INDEX = `<!doctype html><html><body style="margin:0;background:#000"><canvas id="c"></canvas><script src="${HOST}engine.js"></script></body></html>`
const TYPES = { '.js': 'text/javascript', '.ttf': 'font/ttf', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png' }
function serve(url, tmp) {
  const p = decodeURIComponent(url.slice(HOST.length).split('?')[0])
  if (p === 'index.html') return INDEX
  if (p === 'engine.js') return path.join(HERE, 'engine.js')
  if (p.startsWith('fonts/')) return path.join(HERE, p)
  if (p.startsWith('img/')) return path.join(LIB, p)
  if (p.startsWith('clipframes/')) return path.join(tmp, p)
  return null
}

async function launch() {
  try { return await chromium.launch() } catch (e) {
    if (existsSync('/opt/pw-browsers/chromium')) return chromium.launch({ executablePath: '/opt/pw-browsers/chromium' })
    throw e
  }
}
const ff = (a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a])

async function renderOne(browser, file) {
  const script = JSON.parse(readFileSync(path.join(scriptsDir, file), 'utf8'))
  const id = script.id + (seed ? `-s${seed}` : '')
  const tmp = path.join(outDir, `.tmp-${id}`)
  rmSync(tmp, { recursive: true, force: true }); mkdirSync(tmp, { recursive: true })
  const resolve = resolver(script.id)
  const images = {}, clips = {}, focus = {}, credits = []
  for (const ref of collectRefs(script)) {
    const c = resolve(ref)
    if (!c) { console.warn(`  ! ${ref}: unresolved`); continue }
    focus[ref] = c.focus || [0.5, 0.5]
    credits.push(c)
    if (ref.startsWith('@clip')) {
      const dir = path.join(tmp, 'clipframes', c.id.replace(/[^\w-]/g, '_'))
      mkdirSync(dir, { recursive: true })
      ff(['-i', path.join(LIB, 'clips', c.file), '-t', '12', '-vf', 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920', '-q:v', '4', path.join(dir, '%04d.jpg')])
      clips[ref] = { dir: `${HOST}clipframes/${path.basename(dir)}`, n: readdirSync(dir).length }
    } else {
      images[ref] = `${HOST}img/${c.pool}/${encodeURIComponent(c.file)}`
    }
  }

  const page = await browser.newPage({ viewport: { width: 540, height: 960 } })
  page.on('pageerror', (e) => console.error(`[${id}]`, e.message))
  page.on('console', (m) => { if (m.type() === 'error') console.error(`[${id}]`, m.text()) })
  await page.route(`${HOST}**`, (route) => {
    const hit = serve(route.request().url(), tmp)
    if (hit === INDEX) return route.fulfill({ body: INDEX, contentType: 'text/html' })
    if (!hit || !existsSync(hit)) return route.fulfill({ status: 404, body: '' })
    return route.fulfill({ body: readFileSync(hit), contentType: TYPES[path.extname(hit).toLowerCase()] || 'application/octet-stream' })
  })
  await page.goto(`${HOST}index.html`)
  await page.waitForFunction(() => typeof window.setup === 'function')
  const info = await page.evaluate(([s, a]) => window.setup(s, a), [script, { fonts: FONTS, images, clips, focus }])
  const grab = async (t) => Buffer.from((await page.evaluate((t) => window.frame(t), t)).split(',')[1], 'base64')

  if (stills) {
    const dir = path.join(outDir, 'stills', id)
    rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true })
    for (const [i, t] of info.stills.entries()) writeFileSync(path.join(dir, `${String(i).padStart(2, '0')}.jpg`), await grab(t))
    const cols = Math.min(10, info.stills.length)
    ff(['-pattern_type', 'glob', '-i', path.join(dir, '*.jpg'), '-vf', `scale=216:-1,tile=${cols}x${Math.ceil(info.stills.length / cols)}:padding=4:color=0x222222`, '-frames:v', '1', path.join(outDir, 'stills', `${id}.jpg`)])
    await page.close(); rmSync(tmp, { recursive: true, force: true })
    console.log(`stills ${id} (${info.total.toFixed(1)} s) → ${path.relative(process.cwd(), path.join(outDir, 'stills', id + '.jpg'))}`)
    return
  }

  // sound
  const cues = path.join(tmp, 'cues.json')
  writeFileSync(cues, JSON.stringify(info.audio))
  const wav = path.join(tmp, 'score.wav')
  execFileSync('python3', ['-I', path.join(HERE, 'score.py'), cues, wav], { stdio: 'inherit' })

  // frames → ffmpeg
  const fps = info.fps
  const dur = only ? Math.min(Number(only), info.total) : info.total
  const n = Math.round(dur * fps)
  const mp4 = path.join(outDir, `${id}.mp4`)
  const enc = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-', '-i', wav,
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', String(dur),
    '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] })
  const t0 = Date.now()
  for (let f = 0; f < n; f++) {
    const buf = await grab(f / fps)
    if (f === Math.round((script.cover ?? 0) * fps)) writeFileSync(path.join(outDir, `${id}.cover.jpg`), buf)
    if (!enc.stdin.write(buf)) await new Promise((r) => enc.stdin.once('drain', r))
    if (f % 150 === 0) process.stdout.write(`  ${id} ${f}/${n}\r`)
  }
  enc.stdin.end()
  await new Promise((r) => enc.on('close', r))
  ff(['-i', mp4, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '25', '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', path.join(outDir, `${id}.web.mp4`)])
  const uniq = [...new Map(credits.map((c) => [c.pool + c.id, c])).values()]
  writeFileSync(path.join(outDir, `${id}.credits.txt`), `${script.title}\n\n${script.caption || ''}\n\nPictures:\n` +
    uniq.map((c) => `- ${c.title} — ${c.creator || 'unknown'} (${c.license}) ${c.landing}`).join('\n') + '\n')
  writeFileSync(path.join(outDir, `${id}.json`), JSON.stringify({ id, title: script.title, option: script.option, seconds: +info.total.toFixed(2), credits: uniq.map((c) => ({ pool: c.pool, id: c.id })) }, null, 1))
  await page.close(); rmSync(tmp, { recursive: true, force: true })
  console.log(`${id}: ${info.total.toFixed(1)} s in ${((Date.now() - t0) / 1000).toFixed(0)} s → ${path.relative(process.cwd(), mp4)}`)
}

const browser = await launch()
const queue = [...files]
await Promise.all(Array.from({ length: Math.max(1, jobs) }, async () => {
  while (queue.length) {
    const f = queue.shift()
    try { await renderOne(browser, f) } catch (e) { console.error(`✗ ${f}:`, e.stack || e.message) }
  }
}))
await browser.close()
