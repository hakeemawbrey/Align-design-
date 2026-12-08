// Align manifesto reels: the frame engine. Runs in Chromium (render.mjs drives it).
//
// window.setup(script, assets) loads fonts and pictures and lays out the timeline;
// window.frame(t) paints the frame at t seconds and returns it as a JPEG data URL.
// Every shot kind is documented in SPEC.md.

const W = 1080, H = 1920
const cv = document.getElementById('c')
cv.width = W; cv.height = H
let ctx = cv.getContext('2d')
const mainCtx = ctx

// ---------- fonts ----------
const FONT = {
  inter: (s, w = 700) => `${w} ${s}px Inter`,
  anton: (s) => `${s}px Anton`,
  shoulders: (s, w = 900) => `${w} ${s}px "Big Shoulders Display"`,
  bebas: (s) => `${s}px "Bebas Neue"`,
  sixcaps: (s) => `${s}px "Six Caps"`,
  garamond: (s, w = 500) => `italic ${w} ${s}px "EB Garamond"`,
  garamondUp: (s, w = 500) => `${w} ${s}px "EB Garamond"`,
  fraktur: (s) => `${s}px "UnifrakturMaguntia"`,
  script: (s) => `${s}px "Pinyon Script"`,
  playfair: (s, w = 700) => `italic ${w} ${s}px "Playfair Display"`,
  cinzel: (s, w = 700) => `${w} ${s}px Cinzel`,
  mono: (s) => `${s}px "Space Mono"`,
  monoton: (s) => `${s}px Monoton`,
}
const font = (name, s, w) => (FONT[name] || FONT.inter)(s, w)

// ---------- colour ----------
const NAMED = {
  pink: '#ff4fb8', hot: '#ff3fa4', spark: '#ff6ad5', red: '#e8231f', blood: '#a3100c', black: '#050307',
  ink: '#0b0710', bone: '#efe6d6', white: '#f7f2ea', gold: '#f2c75c', goldl: '#fff4cf', violet: '#9a7be0',
  indigo: '#150b35', void: '#0b0620', lilac: '#e9a8ff', cream: '#efe9e1', blue: '#4a72ff', teal: '#2fd0e6',
}
const col = (c) => (c && NAMED[c]) || c || '#000'
const CHAKRAS = ['#ff2d3a', '#ff7a2e', '#ffd23f', '#5fdc54', '#2fd0e6', '#4a72ff', '#b45cff']

// ---------- deterministic random ----------
function hash(...n) {
  let h = 2166136261
  for (const x of n) { h ^= Math.floor(x * 1000) + 0x9e3779b9; h = Math.imul(h, 16777619); h ^= h >>> 13 }
  return ((h >>> 0) % 100000) / 100000
}
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
const ease = {
  out: (x) => 1 - Math.pow(1 - clamp(x), 3),
  in: (x) => Math.pow(clamp(x), 3),
  inOut: (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2 },
  back: (x) => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2) },
}

// ---------- state ----------
let S = null // script
let A = null // assets: { images: {ref: url}, clips: {ref: {dir, n}} }
const IMG = new Map()
let shots = []
let beat = 0.476
let total = 0
const grain = []
let vignette = null

function loadImage(url) {
  if (IMG.has(url)) return IMG.get(url)
  const p = new Promise((res) => {
    const im = new Image()
    im.onload = () => res(im)
    im.onerror = () => { console.error('image failed ' + url); res(null) }
    im.src = url
  })
  IMG.set(url, p)
  return p
}

window.setup = async (script, assets) => {
  S = script; A = assets
  for (const [fam, url, style, weight] of assets.fonts) {
    const ff = new FontFace(fam, `url(${url})`, { style, weight })
    await ff.load(); document.fonts.add(ff)
  }
  beat = 60 / (S.bpm || 126)
  // timeline
  let t = 0
  shots = S.shots.map((s, i) => {
    const dur = s.s != null ? s.s : (s.b ?? 4) * beat
    const o = { ...s, i, t0: t, dur }
    t += dur
    return o
  })
  total = t
  // still images
  await Promise.all(Object.values(assets.images).map(loadImage))
  // grain: a few noise tiles at half size, drawn scaled up for a filmic size
  for (let g = 0; g < 8; g++) {
    const c = document.createElement('canvas'); c.width = 540; c.height = 960
    const x = c.getContext('2d'); const d = x.createImageData(540, 960)
    for (let p = 0; p < d.data.length; p += 4) {
      const v = 128 + (Math.random() - 0.5) * 255 * (Math.random() < 0.5 ? 0.6 : 1)
      d.data[p] = d.data[p + 1] = d.data[p + 2] = v; d.data[p + 3] = 255
    }
    x.putImageData(d, 0, 0); grain.push(c)
  }
  vignette = document.createElement('canvas'); vignette.width = W; vignette.height = H
  const vx = vignette.getContext('2d')
  const vg = vx.createRadialGradient(W / 2, H / 2, H * 0.28, W / 2, H / 2, H * 0.72)
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)')
  vx.fillStyle = vg; vx.fillRect(0, 0, W, H)
  return { total, fps: S.fps || 30, beat, audio: audioCues(), stills: stillTimes() }
}

function stillTimes() {
  // one frame late in each shot, for contact sheets
  return shots.map((s) => s.t0 + Math.min(s.dur * 0.8, s.dur - 0.05))
}

// ---------- audio cues: score.py turns these into the soundtrack ----------
function audioCues() {
  const cues = []
  const sections = []
  for (const s of shots) {
    if (s.m) sections.push({ t: s.t0, m: s.m })
    const sfx = s.sfx ?? defaultSfx(s)
    for (const x of [].concat(sfx || [])) {
      if (typeof x === 'string') cues.push({ t: s.t0, k: x })
      else cues.push({ t: s.t0 + (x.b != null ? x.b * beat : x.at || 0), k: x.k, v: x.v })
    }
    // a tick per word for word shots
    if ((s.k === 'words' || s.k === 'paper') && s.ticks !== false) {
      wordTimes(s).forEach((b, j) => { if (j || s.k === 'paper') cues.push({ t: s.t0 + b * beat, k: 'tick', v: 0.5 }) })
    }
  }
  return { bpm: S.bpm || 126, total, sections, cues, music: S.music || {} }
}
function defaultSfx(s) {
  return { giant: 'hit', wall: 'hit', stack: null, montage: null, mark: 'glitch', flash: 'glitch', cta: 'chime' }[s.k] || null
}

// ---------- picture helpers ----------
function drawCover(img, o = {}) {
  if (!img) return
  const { focus = [0.5, 0.5], zoom = 1, dx = 0, dy = 0, x = 0, y = 0, w = W, h = H } = o
  const s = Math.max(w / img.width, h / img.height) * zoom
  const iw = img.width * s, ih = img.height * s
  let ox = x + w / 2 - focus[0] * iw, oy = y + h / 2 - focus[1] * ih
  ox = Math.min(x, Math.max(x + w - iw, ox)) + dx
  oy = Math.min(y, Math.max(y + h - ih, oy)) + dy
  ctx.drawImage(img, ox, oy, iw, ih)
}

function grade(g, a = 1) {
  if (!g || g === 'none') return
  ctx.save()
  const fill = (c, mode, alpha) => { ctx.globalCompositeOperation = mode; ctx.globalAlpha = alpha * a; ctx.fillStyle = c; ctx.fillRect(0, 0, W, H) }
  if (g === 'red') { fill('#ff2a1a', 'color', 0.55); fill('#3a0505', 'screen', 0.35); fill('#ff3b2f', 'multiply', 0.25) }
  else if (g === 'pink') { fill('#ff4fb8', 'color', 0.5); fill('#2a0620', 'screen', 0.3) }
  else if (g === 'violet') { fill('#7a3cff', 'color', 0.45); fill('#150b35', 'screen', 0.35) }
  else if (g === 'gold') { fill('#f2a83c', 'color', 0.45); fill('#1a0d05', 'screen', 0.25) }
  else if (g === 'blue') { fill('#2a4cff', 'color', 0.5); fill('#050a2a', 'screen', 0.3) }
  else if (g === 'mono') { fill('#808080', 'saturation', 1) }
  else if (g === 'warm') { fill('#ff8a3c', 'soft-light', 0.35) }
  else if (g === 'dark') { fill('#000', 'source-over', 0.45) }
  ctx.restore()
}

function picture(ref) {
  const url = A.images[ref]
  if (!url) return null
  return IMG.get(url) // resolved promise objects are replaced in frame()
}

// clip frames load lazily
async function clipFrame(ref, u) {
  const c = A.clips[ref]
  if (!c) return null
  const i = Math.floor(u * 30) % c.n
  return loadImage(`${c.dir}/${String(i + 1).padStart(4, '0')}.jpg`)
}

// ---------- type helpers ----------
function measure(text, f) {
  ctx.font = f
  const m = ctx.measureText(text)
  return { w: m.width, asc: m.actualBoundingBoxAscent, desc: m.actualBoundingBoxDescent, l: m.actualBoundingBoxLeft, r: m.actualBoundingBoxRight }
}

// text stretched to fill the box exactly (ink box, not em box)
function stretched(text, f, x, y, w, h, color, o = {}) {
  const m = measure(text, f)
  const iw = m.l + m.r, ih = m.asc + m.desc
  ctx.save()
  ctx.translate(x, y)
  ctx.scale(w / iw, h / ih)
  ctx.font = f
  ctx.textBaseline = 'alphabetic'
  ctx.textAlign = 'left'
  if (o.glow) { ctx.shadowColor = o.glow; ctx.shadowBlur = o.blur || 30 }
  ctx.fillStyle = color
  ctx.fillText(text, m.l, m.asc)
  if (o.stroke) { ctx.lineWidth = o.stroke / Math.min(w / iw, h / ih); ctx.strokeStyle = o.strokeColor || color; ctx.strokeText(text, m.l, m.asc) }
  ctx.restore()
}

function glowText(text, f, x, y, color, glow, o = {}) {
  ctx.save()
  ctx.font = f
  ctx.textAlign = o.align || 'center'
  ctx.textBaseline = 'middle'
  if (o.ls) ctx.letterSpacing = o.ls + 'px'
  if (glow) {
    ctx.shadowColor = glow
    for (const b of o.blurs || [60, 24]) { ctx.shadowBlur = b; ctx.fillStyle = color; ctx.fillText(text, x, y) }
  }
  ctx.shadowBlur = 0
  ctx.fillStyle = o.core || color
  ctx.fillText(text, x, y)
  ctx.restore()
}

// the Align sparkle: the four-point star from the app icon
function sparkle(x, y, r, color = '#f2c75c', rot = 0, glow = true) {
  ctx.save()
  ctx.translate(x, y); ctx.rotate(rot)
  if (glow) { ctx.shadowColor = color; ctx.shadowBlur = r * 0.9 }
  const g = ctx.createLinearGradient(0, -r, 0, r)
  g.addColorStop(0, '#fff4cf'); g.addColorStop(1, color)
  ctx.fillStyle = g
  const k = 0.18
  ctx.beginPath()
  ctx.moveTo(0, -r)
  ctx.quadraticCurveTo(r * k, -r * k, r, 0)
  ctx.quadraticCurveTo(r * k, r * k, 0, r)
  ctx.quadraticCurveTo(-r * k, r * k, -r, 0)
  ctx.quadraticCurveTo(-r * k, -r * k, 0, -r)
  ctx.fill()
  ctx.restore()
}

// the Align mark: seed-of-life circles and the seven-chakra column
function alignMark(cx, cy, size, p = 1, o = {}) {
  const s = size / 88
  ctx.save()
  ctx.translate(cx, cy); ctx.scale(s, s)
  const R = 20
  const petals = [[0, 0], ...Array.from({ length: 6 }, (_, k) => { const a = (-90 + k * 60) * Math.PI / 180; return [Math.cos(a) * R, Math.sin(a) * R] })]
  const circles = [...petals.map(([x, y]) => [x, y, R]), [0, 0, R * 2]]
  ctx.lineWidth = (o.stroke || 0.7)
  ctx.strokeStyle = o.line || 'rgba(217,205,240,0.75)'
  if (o.lineGlow) { ctx.shadowColor = o.lineGlow; ctx.shadowBlur = 6 }
  circles.forEach(([x, y, r], i) => {
    const q = clamp((p * 1.6 - i * 0.04) / 0.85)
    if (q <= 0) return
    const a0 = (-90 + i * 51) * Math.PI / 180
    ctx.beginPath(); ctx.arc(x, y, r, a0, a0 + q * Math.PI * 2); ctx.stroke()
  })
  ctx.shadowBlur = 0
  for (let i = 0; i < (o.noChakra ? 0 : 7); i++) {
    const q = clamp((p - 0.5 - i * 0.06) / 0.12)
    if (q <= 0) continue
    const y = 3 * 10.6 - i * 10.6
    const c = CHAKRAS[i]
    const g = ctx.createRadialGradient(0, y, 0, 0, y, 11 * q)
    g.addColorStop(0, c + 'ee'); g.addColorStop(0.45, c + '5a'); g.addColorStop(1, c + '00')
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, y, 11 * q, 0, Math.PI * 2); ctx.fill()
    const g2 = ctx.createRadialGradient(-1, y - 1.2, 0, 0, y, 3.7)
    g2.addColorStop(0, '#fff'); g2.addColorStop(0.35, c); g2.addColorStop(1, c)
    ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(0, y, 3.7 * Math.min(1.4, q * 1.4 - (q > 0.7 ? (q - 0.7) * 1.3 : 0)), 0, Math.PI * 2); ctx.fill()
  }
  ctx.restore()
}

function wordTimes(s) {
  const n = (s.words || s.text?.split(' ') || []).length
  if (s.at) return s.at
  const step = s.step ?? 1
  const start = s.start ?? 0
  return Array.from({ length: n }, (_, i) => start + i * step)
}

function bg(c) { ctx.fillStyle = col(c); ctx.fillRect(0, 0, W, H) }

// ---------- shot kinds ----------
const KIND = {}

// small words, one at a time ('swap') or building a line ('build'), optionally over a picture
KIND.words = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  if (s.img) await layerImage(s, u, ub)
  const words = s.words || s.text.split(' ')
  const times = wordTimes(s)
  const shown = times.filter((b) => ub >= b).length
  if (!shown) return
  const size = s.size || 54
  const f = font(s.font || 'inter', size, s.weight || 700)
  const color = col(s.color || 'pink')
  const glow = s.glow === false ? null : col(s.glow || s.color || 'pink')
  const y = (s.y ?? 0.5) * H
  const lines = s.lines // optional explicit line groups: [[0,1],[2]]
  const recol = s.recolor && ub >= s.recolor.at ? col(s.recolor.color) : null
  if (s.pos) {
    for (let j = 0; j < shown; j++) {
      const c = recol || (s.colors?.[j] ? col(s.colors[j]) : color)
      glowText(words[j], s.fonts?.[j] ? font(s.fonts[j], s.sizes?.[j] || size) : f, s.pos[j][0] * W, s.pos[j][1] * H, c, glow ? (recol || c) : null, { blurs: glow ? [40, 14] : [] })
    }
    return
  }
  if ((s.mode || 'swap') === 'swap') {
    const w = words[shown - 1]
    const sc = recol || (s.colors?.[shown - 1] ? col(s.colors[shown - 1]) : color)
    const f2 = s.fonts?.[shown - 1] ? font(s.fonts[shown - 1], s.sizes?.[shown - 1] || size) : (s.sizes?.[shown - 1] ? font(s.font || 'inter', s.sizes[shown - 1], s.weight || 700) : f)
    glowText(w, f2, W / 2 + (s.xs?.[shown - 1] || 0) * W, y + (s.ys?.[shown - 1] || 0) * H, sc, glow ? (s.colors ? sc : glow) : null, { blurs: glow ? (s.blurs || [40, 14]) : [] })
  } else if (lines) {
    const lh = s.lh || size * 1.25
    lines.forEach((grp, li) => {
      const vis = grp.filter((j) => j < shown)
      if (!vis.length) return
      const txt = vis.map((j) => words[j]).join(' ')
      const fj = s.fonts?.[li] ? font(s.fonts[li], s.sizes?.[li] || size) : f
      glowText(txt, fj, W / 2, y + (s.lineAnchor === 'top' ? li : li - (lines.length - 1) / 2) * lh, recol || (s.colors?.[li] ? col(s.colors[li]) : color), glow, { blurs: glow ? [40, 14] : [] })
    })
  } else {
    glowText(words.slice(0, shown).join(' '), f, W / 2, y, color, glow, { blurs: glow ? [40, 14] : [] })
  }
}

// a picture full-bleed, slow push, optional grade, overlay clip and a word on top
async function layerImage(s, u, ub) {
  const p = clamp(u / s.dur)
  const z0 = s.z0 ?? 1.08, z1 = s.z1 ?? 1.0
  const zoom = z0 + (z1 - z0) * ease.out(p)
  const ref = s.img
  const im = ref.startsWith('@clip') ? await clipFrame(ref, u + (s.clipStart || 0)) : (s.paint ? painted(ref, s.paintR || 3) : picture(ref))
  ctx.save()
  if (s.tilt) ctx.translate(0, s.tilt * H * (1 - ease.out(p)))
  const fx = s.focus || A.focus?.[ref] || [0.5, 0.5]
  ctx.save()
  if (s.filter) ctx.filter = s.filter
  // gate weave: film never sits still
  const wf = Math.floor(u * 30)
  drawCover(im, { focus: fx, zoom: zoom * 1.01, dx: (s.pan || 0) * p * W + (hash(wf, 41) - 0.5) * 5, dy: (hash(wf, 42) - 0.5) * 4 })
  ctx.restore()
  grade(s.grade, s.gradeA ?? 1)
  if (s.over) {
    const oim = s.over.startsWith('@clip') ? await clipFrame(s.over, u + (s.overClipStart || 0)) : picture(s.over)
    const a = clamp((ub - (s.overAt || 0)) / (s.overIn || 1))
    if (a > 0 && s.overKey) {
      // luminance key: the clip's black background drops out, so a rose shot on black stands on this sky
      if (!keyCv) { keyCv = document.createElement('canvas'); keyCv.width = W; keyCv.height = H; keyX = keyCv.getContext('2d', { willReadFrequently: true }) }
      keyX.clearRect(0, 0, W, H)
      const z = s.overZoom || 1
      const sx = Math.max(W / oim.width, H / oim.height) * z
      keyX.filter = s.overFilter || 'none'
      const rw = oim.width * sx, rh = oim.height * sx, rx = W / 2 - rw / 2, ry = H * (s.overY ?? 0.5) - rh / 2
      keyX.drawImage(oim, rx, ry, rw, rh)
      const d = keyX.getImageData(0, 0, W, H), px = d.data
      const lo = s.keyLo ?? 18, hi = s.keyHi ?? 60
      const fe = (s.feather ?? 0.18) * rw
      for (let q = 0, p = 0; q < px.length; q += 4, p++) {
        const m = Math.max(px[q], px[q + 1], px[q + 2])
        let al = m <= lo ? 0 : m >= hi ? 1 : (m - lo) / (hi - lo)
        if (al > 0 && fe > 0) {
          const x = p % W, y = (p / W) | 0
          const ed = Math.min(x - rx, rx + rw - x, y - ry, ry + rh - y)
          if (ed < fe) al *= Math.max(0, ed / fe)
        }
        px[q + 3] = al * 255
      }
      keyX.putImageData(d, 0, 0)
      ctx.save(); ctx.globalAlpha = a; ctx.drawImage(keyCv, 0, 0); ctx.restore()
    } else if (a > 0) {
      ctx.save(); ctx.globalCompositeOperation = s.overBlend || 'screen'; ctx.globalAlpha = a
      drawCover(oim, { focus: [0.5, 0.6], zoom: 1.0 }); ctx.restore()
    }
  }
  ctx.restore()
}

KIND.image = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  await layerImage(s, u, ub)
  if (s.burn) burn(s, u, ub)
  if (s.word || s.words) await KIND.words({ ...s, img: null, bg: 'transparent' }, u, ub, fr)
  if (s.big) bigWord(s.big, ub, s)
}

// procedural burn: the picture chars from the bottom with an ember edge
function burn(s, u, ub) {
  const p = clamp((ub - (s.burnAt ?? 0)) / (s.burnB ?? 2))
  if (p <= 0) return
  const edge = H * (1.05 - p * 1.25)
  ctx.save()
  // char below the edge
  for (let x = 0; x < W; x += 6) {
    const n = Math.sin(x * 0.013 + u * 3) * 40 + Math.sin(x * 0.041 - u * 5) * 18 + (hash(x, Math.floor(u * 12)) - 0.5) * 22
    const yy = edge + n
    const g = ctx.createLinearGradient(0, yy - 40, 0, yy + 120)
    g.addColorStop(0, 'rgba(255,200,80,0)'); g.addColorStop(0.25, 'rgba(255,170,40,0.95)'); g.addColorStop(0.42, 'rgba(255,60,10,0.9)'); g.addColorStop(0.6, 'rgba(20,4,2,0.97)'); g.addColorStop(1, 'rgba(5,2,2,1)')
    ctx.fillStyle = g; ctx.fillRect(x, yy - 40, 6, H - yy + 40)
  }
  // glow and flicker
  ctx.globalCompositeOperation = 'screen'
  const fl = 0.6 + 0.4 * hash(Math.floor(u * 24), 3)
  const rg = ctx.createRadialGradient(W / 2, edge, 10, W / 2, edge, W * 0.9)
  rg.addColorStop(0, `rgba(255,120,30,${0.55 * fl})`); rg.addColorStop(1, 'rgba(255,60,0,0)')
  ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H)
  // embers
  for (let i = 0; i < 70; i++) {
    const sx = hash(i, 1) * W, sp = 200 + hash(i, 2) * 500
    const yy = edge - ((u * sp + hash(i, 3) * 900) % 900)
    const xx = sx + Math.sin(u * 2 + i) * 30
    ctx.fillStyle = `rgba(255,${150 + hash(i, 4) * 90 | 0},60,${0.5 + hash(i, 5) * 0.5})`
    ctx.fillRect(xx, yy, 3 + hash(i, 6) * 4, 3 + hash(i, 6) * 4)
  }
  ctx.restore()
}

// a big condensed word over a picture (e.g. CONSUME over the rose)
function bigWord(b, ub, s) {
  const t = typeof b === 'string' ? { text: b } : b
  if (ub < (t.at || 0)) return
  const mw = W * (t.w || 0.9), h = H * (t.h || 0.11)
  stretched(t.text, font(t.font || 'anton', 300), (W - mw) / 2, H * (t.y ?? 0.5) - h / 2, mw, h, col(t.color || 'pink'), { glow: t.glow ? col(t.glow) : null })
}

// paper: off-white sheet, a sentence typed word by word, then words recoloured
KIND.paper = async (s, u, ub) => {
  bg(s.bg || 'cream')
  ctx.save()
  const g = ctx.createLinearGradient(0, 0, 0, H)
  g.addColorStop(0, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(180,170,160,0.25)')
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H)
  ctx.restore()
  const words = s.words || s.text.split(' ')
  const times = wordTimes(s)
  const shown = times.filter((b) => ub >= b).length
  const f = font(s.font || 'inter', s.size || 44, 600)
  ctx.font = f
  const all = words.join(' ')
  const totalW = ctx.measureText(all).width
  let x = W / 2 - totalW / 2
  const y = (s.y ?? 0.5) * H
  ctx.textBaseline = 'middle'; ctx.textAlign = 'left'
  const hi = ub >= (s.hiAt ?? 1e9)
  if (s.solo && ub >= s.solo.at) {
    const j = s.hi.findIndex((c) => c)
    ctx.font = font(s.font || 'inter', s.size || 44, 600)
    ctx.font = font(s.font || 'inter', (s.size || 44) * (s.solo.scale || 1.4), 700); ctx.textAlign = 'center'; ctx.fillStyle = col(s.solo.color || 'gold'); ctx.fillText(words[j], W / 2, y)
    return
  }
  for (let i = 0; i < shown; i++) {
    const w = words[i]
    ctx.fillStyle = hi && s.hi?.[i] ? col(s.hi[i]) : hi && s.dim ? col(s.dim) : col(s.color || '#1a1414')
    ctx.fillText(w, x, y)
    x += ctx.measureText(w + ' ').width
  }
}

// giant: one word, letters land one by one as full-height columns
KIND.giant = async (s, u, ub) => {
  const stages = s.stages || [{ b: 0, bg: 'red', fg: 'black' }]
  const st = [...stages].reverse().find((x) => ub >= x.b) || stages[0]
  bg(st.bg)
  if (st.img) { await layerImage({ ...s, img: st.img }, u, ub) }
  const letters = [...s.text]
  const times = s.at || letters.map((_, i) => i * (s.step ?? 0.5))
  const n = letters.length
  const m = s.margin ?? 0
  const gap = s.gap ?? 14
  const cw = (W - 2 * m - gap * (n - 1)) / n
  const top = s.top ?? -40, hh = H - top * 2
  letters.forEach((L, i) => {
    if (ub < times[i]) return
    const pop = ease.back((ub - times[i]) / 0.35)
    const h = hh * (0.9 + 0.1 * pop)
    stretched(L, font(s.font || 'anton', 400), m + i * (cw + gap), top + (hh - h) / 2, cw, h, col(st.fg), { glow: st.glow ? col(st.glow) : null, blur: 50 })
  })
}

// wall: a word repeated in stacked rows, typed in, colours flipping on the beat
KIND.wall = async (s, u, ub) => {
  const schemes = s.schemes || [['red', 'black'], ['red', 'pink']]
  const every = s.every ?? 1
  const k = Math.floor(ub / every)
  const [bgc, fgc] = s.flip === false ? schemes[0] : schemes[Math.min(k, schemes.length - 1)]
  bg(bgc)
  if (s.under) await layerImage({ ...s, img: s.under, grade: s.underGrade }, u, ub)
  const rows = s.rows || 5
  const word = s.text
  const typed = s.type === false ? word.length : Math.min(word.length, Math.floor(ub / (s.typeB ?? 0.25) * word.length) + 1)
  const gap = s.gap ?? 10
  const rh = (H + (s.bleed ?? 80) * 2 - gap * (rows - 1)) / rows
  const y0 = -(s.bleed ?? 80) + (s.drift ? -((u * s.drift) % (rh + gap)) : 0)
  const reveal = s.rowB ?? 0.08
  for (let r = 0; r < rows + (s.drift ? 1 : 0); r++) {
    if (ub < r * reveal) continue
    const txt = word.slice(0, typed)
    const fullW = W - 2 * (s.margin ?? 12)
    // partially typed rows keep the final letter width
    const per = fullW / word.length
    stretched(txt, font(s.font || 'anton', 300), s.margin ?? 12, y0 + r * (rh + gap), per * txt.length, rh, col(fgc))
  }
  if (s.strips && ub >= (s.strips.at || 0)) {
    // collage eye strips pasted in the gaps between rows
    const st = s.strips, sh = st.h || 120
    for (let r = 0; r < rows - 1; r++) {
      const ref = st.imgs[r % st.imgs.length], im = picture(ref)
      if (!im) continue
      const yy = y0 + (r + 1) * (rh + gap) - gap / 2 - sh / 2 + (st.dy || 0)
      const ww = W * (st.w || 0.62), xx = (W - ww) / 2 + (hash(r, 61) - 0.5) * W * 0.12
      ctx.save(); ctx.translate(xx + ww / 2, yy + sh / 2); ctx.rotate((hash(r, 62) - 0.5) * 0.06); ctx.translate(-(xx + ww / 2), -(yy + sh / 2))
      ctx.beginPath(); ctx.ellipse(xx + ww / 2, yy + sh / 2, ww / 2, sh / 2, 0, 0, Math.PI * 2); ctx.clip()
      drawCover(st.paint ? painted(ref, 3, 640) : im, { x: xx, y: yy, w: ww, h: sh, focus: A.focus?.[ref] || [0.5, 0.5], zoom: st.zoom || 1.4 })
      ctx.restore()
    }
  }
  if (s.cut) await cutout(s, u, ub)
}

// a collage cut-out (an eye, a rose) pasted over the middle with a paper edge
async function cutout(s, u, ub) {
  const c = s.cut
  if (ub < (c.at || 0)) return
  const im = picture(c.img)
  if (!im) return
  const w = W * (c.w || 0.8), h = w * (c.ratio || 0.42)
  const x = (W - w) / 2, y = H * (c.y ?? 0.5) - h / 2
  const pop = ease.back((ub - (c.at || 0)) / 0.3)
  ctx.save()
  ctx.translate(W / 2, y + h / 2); ctx.rotate((c.rot || -2) * Math.PI / 180); ctx.scale(pop, pop); ctx.translate(-W / 2, -(y + h / 2))
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 30
  ctx.fillStyle = col(c.edge || 'white')
  ctx.beginPath(); ctx.ellipse(W / 2, y + h / 2, w / 2 + 12, h / 2 + 12, 0, 0, Math.PI * 2); ctx.fill()
  ctx.shadowBlur = 0
  ctx.beginPath(); ctx.ellipse(W / 2, y + h / 2, w / 2, h / 2, 0, 0, Math.PI * 2); ctx.clip()
  drawCover(im, { x, y, w, h, focus: c.focus || A.focus?.[c.img] || [0.5, 0.5], zoom: 1.05 + 0.05 * Math.sin(u * 2) })
  ctx.restore()
}

// fontcycle: small word above, a big word flickering through typefaces, small word below
KIND.fontcycle = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  const color = col(s.color || 'pink'), glow = col(s.glow || s.color || 'pink')
  const yc = (s.y ?? 0.5) * H
  if (s.pre && ub >= (s.preAt ?? 0)) glowText(s.pre, font('inter', 46, 700), W / 2, yc - (s.size || 150) * 0.85, color, glow, { blurs: [30, 10] })
  if (ub >= (s.wordAt ?? 0.5)) {
    const fonts = s.fonts || ['script', 'garamondUp', 'fraktur', 'playfair', 'cinzel', 'fraktur']
    const settle = s.settle ?? 2
    const i = ub >= settle ? fonts.length - 1 : Math.floor(fr / (s.every || 3)) % fonts.length
    const fname = fonts[i]
    const size = (s.size || 150) * ({ script: 1.25, cinzel: 0.8, garamondUp: 1.05 }[fname] || 1)
    glowText(s.word, font(fname, size), W / 2, yc, color, glow, { blurs: [70, 30, 10], core: s.core ? col(s.core) : '#ffd6f2' })
  }
  if (s.post && ub >= (s.postAt ?? 2)) glowText(s.post, font('inter', 46, 700), W / 2, yc + (s.size || 150) * 0.85, color, glow, { blurs: [30, 10] })
}

// montage: pictures cut on the beat, with a neon word and sparkles on top
KIND.montage = async (s, u, ub, fr) => {
  bg('black')
  const imgs = s.imgs
  const every = s.every ?? 0.5
  let i = Math.min(imgs.length - 1, Math.floor(ub / every)), i0 = i * every
  if (s.durs) { let acc = 0; i = imgs.length - 1; for (let j = 0; j < imgs.length; j++) { if (ub < acc + s.durs[j]) { i = j; break } acc += s.durs[j] } i0 = s.durs.slice(0, i).reduce((a, b) => a + b, 0) }
  const lu = ub - i0
  const ref = imgs[i]
  if (typeof ref === 'object') await collage(ref.layers, lu * beat, lu, i + 1)
  else {
    const im = ref.startsWith('@clip') ? await clipFrame(ref, u) : (s.paint ? painted(ref) : picture(ref))
    const z = 1.12 - 0.08 * ease.out(lu / every)
    drawCover(im, { focus: A.focus?.[ref] || [0.5, 0.5], zoom: z })
  }
  grade(s.grade, s.gradeA ?? 1)
  if (s.word && ub >= (s.wordAt ?? 0)) {
    if (ub < (s.wordB ?? 1e9)) {
      const f = font(s.font || 'inter', s.size || 110, 900)
      glowText(s.word, f, W / 2, (s.y ?? 0.5) * H, '#ffe3f6', col(s.glow || 'pink'), { blurs: [80, 34, 12] })
    }
  }
  if (s.stickers && ub < (s.stickersB ?? 1e9)) await collage([{ t: 'stickers', ...s.stickers }], u, ub, 3)
  if (s.sparkles !== false && !s.stickers) {
    const n = s.sparkles || 7
    for (let k = 0; k < n; k++) {
      const seed = i * 13 + k
      const x = hash(seed, 1) * W, y = hash(seed, 2) * H
      const r = 22 + hash(seed, 3) * 60
      const tw = 0.7 + 0.3 * Math.sin(u * 8 + k)
      sparkle(x, y, r * tw, col(s.sparkleColor || 'gold'), hash(seed, 4) * 0.6 - 0.3)
    }
  }
}

// stack: huge condensed lines stacking on a flat colour, one per beat, on pages
KIND.stack = async (s, u, ub, fr) => {
  if (s.grad) { const g = ctx.createLinearGradient(0, 0, 0, H); s.grad.forEach((c, i) => g.addColorStop(i / (s.grad.length - 1), col(c))); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H) } else bg(s.bg || 'pink')
  if (s.under) { await layerImage({ ...s, img: s.under }, u, ub) }
  const pages = s.pages
  const step = s.step ?? 0.5
  // which page: pages are laid end to end, each lasting its lines × step + hold
  let b0 = 0, page = pages[0], pb = 0
  for (const p of pages) {
    const len = (p.lines.length * (p.step ?? step)) + (p.hold ?? 1)
    if (ub < b0 + len) { page = p; pb = ub - b0; break }
    b0 += len; page = p; pb = ub - b0 + len
  }
  const st = page.step ?? step
  const lines = page.lines
  const shown = Math.min(lines.length, Math.floor(pb / st) + 1)
  const colW = W * (page.w ?? s.w ?? 0.74)
  const v = page.v ?? s.v ?? 1.18 // vertical stretch
  const top = H * (page.top ?? s.top ?? 0.06)
  const avail = H * (page.avail ?? s.avail ?? 0.82)
  const gap = page.gap ?? 16
  const f = font(page.font || s.font || 'anton', 300)
  // natural heights at colW
  const hs = lines.map((L) => { const m = measure(L, f); return (m.asc + m.desc) * (colW / (m.l + m.r)) * v })
  const maxH = page.maxLine ? H * page.maxLine : H * 0.3
  let heights = hs.map((h) => Math.min(h, maxH))
  const sum = heights.reduce((a, b) => a + b, 0) + gap * (lines.length - 1)
  if (sum > avail) heights = heights.map((h) => h * (avail - gap * (lines.length - 1)) / (sum - gap * (lines.length - 1)))
  let y = top
  for (let i = 0; i < shown; i++) {
    const L = lines[i]
    const m = measure(L, f)
    const h = heights[i]
    const w = Math.min(colW, (m.l + m.r) * h / ((m.asc + m.desc) * v))
    const pop = s.pop === false ? 1 : ease.back((pb - i * st) / 0.22)
    const hh = h * (0.75 + 0.25 * pop)
    const fg = page.colors?.[i] ? col(page.colors[i]) : col(page.fg || s.fg || 'black')
    stretched(L, f, (W - w) / 2, y + (h - hh) / 2, w, hh, fg, { glow: page.glow ? col(page.glow) : null })
    y += h + gap
  }
  if (s.foot) {
    ctx.save(); ctx.globalAlpha = 0.85
    glowText(s.foot, font('inter', 30, 600), W / 2, H * 0.94, col(s.footColor || 'black'), null)
    ctx.restore()
  }
}

// mark: the Align mark draws in, chakra lights rise, with an RGB glitch
KIND.mark = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  const p = clamp(u / (s.drawS || 1.6))
  const size = s.markSize || 480
  const cx = W / 2, cy = (s.y ?? 0.42) * H
  const glitch = (s.glitch ?? true) && !s.mono && (hash(fr, 7) < 0.22 || u < 0.15)
  if (glitch) {
    const off = 6 + hash(fr, 8) * 14
    ctx.save(); ctx.globalCompositeOperation = 'screen'
    ctx.globalAlpha = 0.8; alignMark(cx - off, cy, size, p, { line: 'rgba(255,40,80,0.9)' })
    alignMark(cx + off, cy, size, p, { line: 'rgba(40,200,255,0.9)' })
    ctx.restore()
  }
  // soft halo
  const hg = ctx.createRadialGradient(cx, cy, 10, cx, cy, size * 0.9)
  hg.addColorStop(0, s.mono ? `rgba(200,225,255,${0.18 * clamp(u / 0.25)})` : `rgba(154,123,224,${0.25 * p})`); hg.addColorStop(1, 'rgba(91,47,184,0)')
  ctx.fillStyle = hg; ctx.fillRect(0, 0, W, H)
  if (s.mono) {
    const fl = clamp(u / 0.25) * (0.85 + 0.15 * hash(fr, 5))
    ctx.save(); ctx.globalAlpha = fl
    alignMark(cx, cy, size, 1, { stroke: 2.2, line: 'rgba(235,245,255,0.95)', lineGlow: 'rgba(190,220,255,1)', noChakra: true })
    ctx.restore()
  } else alignMark(cx, cy, size, p, { stroke: 0.8, lineGlow: 'rgba(217,205,240,0.6)' })
  if (s.word || s.words) await KIND.words({ ...s, bg: 'transparent', y: s.wy ?? 0.72 }, u, ub, fr)
}

// crack: thin white fractures drawing across black (the quiet beat before the turn)
KIND.crack = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  const p = clamp(u / s.dur * 1.3)
  ctx.save()
  ctx.strokeStyle = 'rgba(240,235,255,0.85)'; ctx.lineWidth = 2.2
  ctx.shadowColor = 'rgba(200,180,255,0.6)'; ctx.shadowBlur = 8
  for (let c = 0; c < (s.n || 5); c++) {
    let x = hash(c, 11) * W, y = H * (0.55 + hash(c, 12) * 0.45)
    const segs = 14
    ctx.beginPath(); ctx.moveTo(x, y)
    for (let k = 0; k < segs * p; k++) {
      x += (hash(c, k, 1) - 0.4) * 90; y -= 40 + hash(c, k, 2) * 70
      ctx.lineTo(x, y)
    }
    ctx.stroke()
  }
  ctx.restore()
  if (s.word || s.words) await KIND.words({ ...s, bg: 'transparent' }, u, ub, fr)
}

// flash: a few frames of torn collage between sections
KIND.flash = async (s, u, ub, fr) => {
  const imgs = s.imgs || []
  const k = Math.floor(u * 30 / (s.hold || 2))
  const ref = imgs[k % Math.max(1, imgs.length)]
  bg(['#e8231f', '#0b0710', '#efe9e1', '#ff4fb8', '#150b35'][Math.floor(hash(k, s.i) * 5)])
  const full = imgs[(k + 1) % Math.max(1, imgs.length)]
  if (full && picture(full)) { drawCover(picture(full), { zoom: 1.3, focus: [hash(k, 21), hash(k, 22)] }); grade(['red', 'pink', 'violet', 'dark'][k % 4], 0.8) }
  if (ref) {
    const im = picture(ref)
    if (im) {
      const x = hash(k, 2) * W * 0.4, y = hash(k, 3) * H * 0.4
      drawCover(im, { x: x - W * 0.1, y: y - H * 0.1, w: W * (0.5 + hash(k, 4) * 0.7), h: H * (0.4 + hash(k, 5) * 0.7), focus: [hash(k, 6), hash(k, 7)], zoom: 1.6 })
    }
  }
  ctx.fillStyle = ['#0b0710', '#f2c75c', '#ff4fb8', '#efe9e1'][Math.floor(hash(k, 9) * 4)]
  ctx.fillRect(hash(k, 10) * W, hash(k, 11) * H, W * 0.35 * hash(k, 12), H * 0.25 * hash(k, 13))
}

// veil: a picture behind frosted glass that clears (face last, the veil lifts)
KIND.veil = async (s, u, ub, fr) => {
  bg('black')
  const p = ease.inOut((ub - (s.liftAt ?? 1)) / (s.liftB ?? 2))
  const blur = (1 - p) * (s.blur || 60)
  ctx.save()
  ctx.filter = `blur(${blur}px) saturate(${0.6 + 0.4 * p})`
  drawCover(picture(s.img), { focus: A.focus?.[s.img] || [0.5, 0.5], zoom: 1.15 - 0.08 * p })
  ctx.restore()
  grade(s.grade, 1 - p * 0.7)
  if (p < 1) { ctx.fillStyle = `rgba(20,11,53,${0.45 * (1 - p)})`; ctx.fillRect(0, 0, W, H) }
  if (s.word || s.words) await KIND.words({ ...s, img: null, bg: 'transparent' }, u, ub, fr)
}

// card: an Align mystery card dealt in and flipped (chart first, face last)
KIND.card = async (s, u, ub, fr) => {
  bg(s.bg || 'void')
  if (s.under) await layerImage({ ...s, img: s.under }, u, ub)
  const cw = 760, ch = 1140
  const cx = W / 2, cy = (s.y ?? 0.47) * H
  const deal = ease.out(ub / 1.2)
  const flip = ease.inOut((ub - (s.flipAt ?? 2.5)) / 0.9)
  const sx = Math.cos(flip * Math.PI)
  const push = 1 + 0.05 * clamp(ub / 6)
  ctx.save()
  ctx.translate(cx + (1 - deal) * 500, cy + (1 - deal) * 1100); ctx.rotate((1 - deal) * 1.1 + (s.rot || -0.03))
  ctx.scale((Math.abs(sx) || 0.001) * push, push * (1 + 0.06 * Math.sin(flip * Math.PI)))
  ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 60
  const r = 40
  const path = () => { ctx.beginPath(); ctx.roundRect(-cw / 2, -ch / 2, cw, ch, r) }
  if (sx > 0) {
    // back: indigo, gold frame, the mark
    path(); const g = ctx.createLinearGradient(0, -ch / 2, 0, ch / 2); g.addColorStop(0, '#2a1a5e'); g.addColorStop(1, '#0b0620'); ctx.fillStyle = g; ctx.fill()
    ctx.shadowBlur = 0
    ctx.strokeStyle = '#f2c75c'; ctx.lineWidth = 6; path(); ctx.stroke()
    ctx.strokeStyle = 'rgba(242,199,92,0.5)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.roundRect(-cw / 2 + 26, -ch / 2 + 26, cw - 52, ch - 52, 26); ctx.stroke()
    alignMark(0, -80, 380, 1, { stroke: 0.8 })
    glowText(s.sign || "Scorpio", font("garamond", 88), 0, 250, '#efe6d6', null)
    glowText(s.signLine || 'SUN · MOON IN PISCES · LEO RISING', font('mono', 30), 0, 340, "rgba(239,230,214,0.7)", null, { ls: 3 })
    for (let k = 0; k < 4; k++) sparkle((k % 2 ? 1 : -1) * (cw / 2 - 60), (k < 2 ? -1 : 1) * (ch / 2 - 60), 16, '#f2c75c', 0, false)
  } else {
    ctx.save(); path(); ctx.clip()
    drawCover(picture(s.img), { x: -cw / 2, y: -ch / 2, w: cw, h: ch, focus: A.focus?.[s.img] || [0.5, 0.4] })
    ctx.restore()
    ctx.shadowBlur = 0
    ctx.strokeStyle = '#f2c75c'; ctx.lineWidth = 6; path(); ctx.stroke()
  }
  ctx.restore()
  if (s.word || s.words) await KIND.words({ ...s, img: null, bg: 'transparent', y: s.wy ?? 0.88 }, u, ub, fr)
}

// cta: the mark, the wordmark, a line and the beta pill
KIND.cta = async (s, u, ub, fr) => {
  bg(s.bg || 'void')
  if (s.under) await layerImage({ ...s, img: s.under }, u, ub)
  if (s.stars !== false) {
    for (let k = 0; k < 120; k++) {
      const x = hash(k, 21) * W, y = hash(k, 22) * H, r = 0.8 + hash(k, 23) * 2.2
      ctx.fillStyle = `rgba(255,248,235,${0.3 + 0.5 * hash(k, 24) * (0.6 + 0.4 * Math.sin(u * 3 + k))})`
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill()
    }
  }
  const p = clamp(u / 0.8)
  alignMark(W / 2, H * 0.36, 360, p, { stroke: 0.8, lineGlow: 'rgba(217,205,240,0.6)' })
  const wa = clamp((u - 0.35) / 0.4)
  ctx.save(); ctx.globalAlpha = wa
  glowText('Align', font('garamond', 150), W / 2, H * 0.53, '#efe6d6', 'rgba(239,230,214,0.35)', { blurs: [40] })
  ctx.restore()
  const la = clamp((u - 0.6) / 0.4)
  ctx.save(); ctx.globalAlpha = la
  glowText(s.line || 'Chart first. Face last.', font('garamond', 64, 400), W / 2, H * 0.61, '#efe6d6', null)
  ctx.restore()
  const pa = clamp((u - 0.9) / 0.4)
  if (pa > 0) {
    ctx.save(); ctx.globalAlpha = pa
    const pw = 560, ph = 110, px = (W - pw) / 2, py = H * 0.7
    const g = ctx.createLinearGradient(px, py, px + pw, py + ph)
    g.addColorStop(0, '#f4f1fb'); g.addColorStop(0.35, '#d9d2ec'); g.addColorStop(0.55, '#fffaf0'); g.addColorStop(1, '#c9c0e0')
    ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(px, py, pw, ph, 55); ctx.fill()
    glowText(s.pill || 'Join the beta', font('inter', 44, 700), W / 2, py + ph / 2 + 2, '#1e1240', null)
    if (s.foot) glowText(s.foot, font('mono', 26), W / 2, py + ph + 80, 'rgba(239,230,214,0.6)', null, { ls: 4 })
    ctx.restore()
  }
}


// ---------- v2: collage, paint, warp, drip, stickers ----------
const CACHE = new Map()
function offscreen(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c }
function srcCanvas(img, max = 1200) {
  const s = Math.min(1, max / Math.max(img.width, img.height))
  const c = offscreen(Math.round(img.width * s), Math.round(img.height * s))
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height)
  return c
}

// painterly: a Kuwahara filter (integral images) so photos read as brushwork
function painted(ref, r = 3, max = 900, sat = 1.25) {
  const key = `paint|${ref}|${r}|${max}|${sat}`
  if (CACHE.has(key)) return CACHE.get(key)
  const img = picture(ref)
  if (!img) return null
  const c = srcCanvas(img, max), w = c.width, h = c.height
  const x = c.getContext('2d', { willReadFrequently: true })
  const d = x.getImageData(0, 0, w, h), px = d.data
  const W1 = w + 1
  const I = [new Float64Array(W1 * (h + 1)), new Float64Array(W1 * (h + 1)), new Float64Array(W1 * (h + 1)), new Float64Array(W1 * (h + 1)), new Float64Array(W1 * (h + 1))]
  for (let yy = 0; yy < h; yy++) {
    const row = [0, 0, 0, 0, 0]
    for (let xx = 0; xx < w; xx++) {
      const q = (yy * w + xx) * 4
      const R = px[q], G = px[q + 1], B = px[q + 2], L = 0.3 * R + 0.59 * G + 0.11 * B
      row[0] += R; row[1] += G; row[2] += B; row[3] += L; row[4] += L * L
      const o = (yy + 1) * W1 + xx + 1, o2 = yy * W1 + xx + 1
      for (let k = 0; k < 5; k++) I[k][o] = I[k][o2] + row[k]
    }
  }
  const box = (k, x0, y0, x1, y1) => I[k][y1 * W1 + x1] - I[k][y0 * W1 + x1] - I[k][y1 * W1 + x0] + I[k][y0 * W1 + x0]
  const out = x.createImageData(w, h), op = out.data
  for (let yy = 0; yy < h; yy++) for (let xx = 0; xx < w; xx++) {
    let best = 1e18, br = 0, bg = 0, bb = 0
    for (const [ax, ay] of [[-r, -r], [0, -r], [-r, 0], [0, 0]]) {
      const x0 = Math.max(0, xx + ax), y0 = Math.max(0, yy + ay), x1 = Math.min(w, xx + ax + r + 1), y1 = Math.min(h, yy + ay + r + 1)
      const n = (x1 - x0) * (y1 - y0)
      const m = box(3, x0, y0, x1, y1) / n
      const v = box(4, x0, y0, x1, y1) / n - m * m
      if (v < best) { best = v; br = box(0, x0, y0, x1, y1) / n; bg = box(1, x0, y0, x1, y1) / n; bb = box(2, x0, y0, x1, y1) / n }
    }
    const q = (yy * w + xx) * 4
    const L = 0.3 * br + 0.59 * bg + 0.11 * bb
    op[q] = clamp(L + (br - L) * sat, 0, 255); op[q + 1] = clamp(L + (bg - L) * sat, 0, 255); op[q + 2] = clamp(L + (bb - L) * sat, 0, 255); op[q + 3] = 255
  }
  x.putImageData(out, 0, 0)
  CACHE.set(key, c)
  return c
}

// silhouette: the dark shapes of a backlit photo, filled flat or with a field of stars
function silhouette(ref, o = {}) {
  const thr = o.thr ?? 70, fill = o.fill || 'stars', inv = !!o.invert
  const key = `sil|${ref}|${thr}|${fill}|${inv}|${o.base || ''}`
  if (CACHE.has(key)) return CACHE.get(key)
  const img = picture(ref)
  if (!img) return null
  const c = srcCanvas(img, 1100), w = c.width, h = c.height
  const x = c.getContext('2d', { willReadFrequently: true })
  const d = x.getImageData(0, 0, w, h), px = d.data
  const mask = offscreen(w, h), mx = mask.getContext('2d')
  const md = mx.createImageData(w, h)
  for (let q = 0; q < px.length; q += 4) {
    const L = 0.3 * px[q] + 0.59 * px[q + 1] + 0.11 * px[q + 2]
    let a = clamp((thr + 14 - L) / 28)
    if (inv) a = 1 - a
    md.data[q + 3] = a * 255
  }
  mx.putImageData(md, 0, 0)
  const out = offscreen(w, h), ox = out.getContext('2d')
  ox.fillStyle = col(o.base || (fill === 'stars' ? '#06061a' : fill)); ox.fillRect(0, 0, w, h)
  if (fill === 'stars') {
    for (let k = 0; k < w * h / 900; k++) {
      const sx = hash(k, 91) * w, sy = hash(k, 92) * h, r = 0.6 + Math.pow(hash(k, 93), 4) * 3.4
      ox.fillStyle = `rgba(255,255,255,${0.45 + 0.55 * hash(k, 94)})`
      ox.shadowColor = '#fff'; ox.shadowBlur = r * 3
      ox.beginPath(); ox.arc(sx, sy, r, 0, Math.PI * 2); ox.fill()
    }
  }
  ox.shadowBlur = 0
  ox.globalCompositeOperation = 'destination-in'; ox.drawImage(mask, 0, 0)
  CACHE.set(key, out)
  return out
}

// keyed cut-out: the object off its plain background (estimated from the border), optional sticker edge
function cutoutKey(ref, o = {}) {
  const lo = o.lo ?? 40, hi = o.hi ?? 90, edge = o.edge || 0
  const key = `key|${ref}|${lo}|${hi}|${edge}|${o.edgeColor || ''}|${o.crop || ''}`
  if (CACHE.has(key)) return CACHE.get(key)
  const img = picture(ref)
  if (!img) return null
  let c = srcCanvas(img, 1000)
  if (o.crop) { // [x0,y0,x1,y1] in 0..1
    const [a, b, e, f] = o.crop, cc = offscreen(Math.round((e - a) * c.width), Math.round((f - b) * c.height))
    cc.getContext('2d').drawImage(c, -a * c.width, -b * c.height); c = cc
  }
  const w = c.width, h = c.height
  const x = c.getContext('2d', { willReadFrequently: true })
  const d = x.getImageData(0, 0, w, h), px = d.data
  // border colour: median of the outer ring
  const ring = []
  for (let i = 0; i < w; i += 3) for (const yy of [1, h - 2]) { const q = (yy * w + i) * 4; ring.push([px[q], px[q + 1], px[q + 2]]) }
  for (let j = 0; j < h; j += 3) for (const xx of [1, w - 2]) { const q = (j * w + xx) * 4; ring.push([px[q], px[q + 1], px[q + 2]]) }
  const med = [0, 1, 2].map((k) => ring.map((p) => p[k]).sort((a, b) => a - b)[ring.length >> 1])
  for (let q = 0; q < px.length; q += 4) {
    const dd = Math.hypot(px[q] - med[0], px[q + 1] - med[1], px[q + 2] - med[2])
    px[q + 3] = clamp((dd - lo) / (hi - lo)) * 255
  }
  x.putImageData(d, 0, 0)
  if (!edge) { CACHE.set(key, c); return c }
  const out = offscreen(w + edge * 2, h + edge * 2), ox = out.getContext('2d')
  for (let a = 0; a < 16; a++) ox.drawImage(c, edge + Math.cos(a / 16 * Math.PI * 2) * edge, edge + Math.sin(a / 16 * Math.PI * 2) * edge)
  ox.globalCompositeOperation = 'source-in'; ox.fillStyle = col(o.edgeColor || 'white'); ox.fillRect(0, 0, out.width, out.height)
  ox.globalCompositeOperation = 'source-over'; ox.drawImage(c, edge, edge)
  CACHE.set(key, out)
  return out
}

// the cartoon star stickers (six points, yellow and blue, with a darker edge and a shine)
function stickerStar(x, y, r, color = 'yellow', rot = 0) {
  const pal = { yellow: ['#ffe14a', '#e0a600', '#fff7b0'], blue: ['#3aa0ff', '#1659c9', '#bfe6ff'], pink: ['#ff7ad9', '#c43a9e', '#ffd3f2'] }[color] || [color, '#0006', '#fff8']
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
  const path = (rr) => {
    ctx.beginPath()
    for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2 - Math.PI / 2, q = k % 2 ? rr * 0.52 : rr; ctx[k ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q) }
    ctx.closePath()
  }
  ctx.lineJoin = 'round'
  ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = r * 0.25; ctx.shadowOffsetY = r * 0.06
  path(r); ctx.fillStyle = pal[1]; ctx.fill()
  ctx.shadowBlur = 0; ctx.shadowOffsetY = 0
  path(r * 0.9); const g = ctx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, pal[2]); g.addColorStop(0.35, pal[0]); g.addColorStop(1, pal[1]); ctx.fillStyle = g; ctx.fill()
  ctx.globalAlpha = 0.7; ctx.fillStyle = pal[2]; ctx.beginPath(); ctx.ellipse(-r * 0.22, -r * 0.3, r * 0.16, r * 0.08, -0.6, 0, Math.PI * 2); ctx.fill()
  ctx.restore()
}

function starField(n, seed, u, o = {}) {
  ctx.save()
  for (let k = 0; k < n; k++) {
    const x = hash(seed, k, 1) * W, y = hash(seed, k, 2) * H * (o.h ?? 1), r = 0.8 + Math.pow(hash(seed, k, 3), 5) * (o.big ?? 7)
    ctx.globalAlpha = (0.4 + 0.6 * hash(seed, k, 4)) * (0.75 + 0.25 * Math.sin(u * 9 + k))
    ctx.fillStyle = '#fff'; ctx.shadowColor = '#fff'; ctx.shadowBlur = r * 4
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill()
  }
  ctx.restore()
}

// gradient map over what is drawn so far (thermal scan look), palette cycling over time
const GMAPS = {
  thermal: ['#000010', '#1a0a6e', '#7a00b8', '#ff0080', '#ff4a00', '#ffd000', '#ffffff'],
  mri: ['#000000', '#0b1d6e', '#00a0ff', '#00ff9c', '#fff200', '#ff3d00', '#ff00a8'],
  pinkred: ['#0a0004', '#5a0010', '#e8231f', '#ff4fb8', '#ffd6f2'],
}
function gradientMap(name, shift = 0, a = 1) {
  const stops = (GMAPS[name] || GMAPS.thermal).map((h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)])
  const lut = new Uint8ClampedArray(256 * 3)
  for (let i = 0; i < 256; i++) {
    let v = (i / 255 + shift) % 1
    const f = v * (stops.length - 1), k = Math.floor(f), t = f - k, A0 = stops[k], B0 = stops[Math.min(k + 1, stops.length - 1)]
    for (let c = 0; c < 3; c++) lut[i * 3 + c] = A0[c] + (B0[c] - A0[c]) * t
  }
  const d = ctx.getImageData(0, 0, W, H), px = d.data
  for (let q = 0; q < px.length; q += 4) {
    const L = (0.3 * px[q] + 0.59 * px[q + 1] + 0.11 * px[q + 2]) | 0
    px[q] = px[q] + (lut[L * 3] - px[q]) * a; px[q + 1] = px[q + 1] + (lut[L * 3 + 1] - px[q + 1]) * a; px[q + 2] = px[q + 2] + (lut[L * 3 + 2] - px[q + 2]) * a
  }
  ctx.putImageData(d, 0, 0)
}

// draw a canvas/picture centred at (x, y) with width w (0..1 of frame), rotation and bob
function placed(im, L, u) {
  if (!im) return
  const w = W * (L.w ?? 1), h = w * im.height / im.width
  const bob = L.bob ? Math.sin(u * (L.bobF || 6) + (L.ph || 0)) * L.bob : 0
  const z = (L.z0 ?? 1) + ((L.z1 ?? L.z0 ?? 1) - (L.z0 ?? 1)) * clamp(u / (L.zs || 0.6))
  ctx.save()
  ctx.translate(W * (L.x ?? 0.5) + (L.dx || 0) * u * W, H * (L.y ?? 0.5) + bob + (L.dy || 0) * u * H)
  ctx.rotate(((L.rot || 0) + (L.spin || 0) * u) * Math.PI / 180)
  ctx.scale(z * (L.flip ? -1 : 1), z)
  if (L.alpha != null) ctx.globalAlpha = L.alpha
  if (L.blend) ctx.globalCompositeOperation = L.blend
  if (L.filter) ctx.filter = L.filter
  ctx.drawImage(im, -w / 2, -h / 2, w, h)
  ctx.restore()
}

// a collage scene: a list of layers painted in order
async function collage(layers, u, ub, seed = 0) {
  for (const L of layers) {
    const t = L.t
    if (L.at != null && ub < L.at) continue
    if (t === 'bg') bg(L.c)
    else if (t === 'grad') {
      const g = L.dir === 'h' ? ctx.createLinearGradient(0, 0, W, 0) : ctx.createLinearGradient(0, 0, 0, H)
      L.c.forEach((c, i) => g.addColorStop(i / (L.c.length - 1), col(c)))
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H)
    } else if (t === 'stars') starField(L.n || 140, L.seed ?? seed, u, L)
    else if (t === 'img') {
      const im = L.img.startsWith('@clip') ? await clipFrame(L.img, u + (L.clipStart || 0)) : (L.paint ? painted(L.img, L.r || 3, L.max || 900, L.sat || 1.25) : picture(L.img))
      ctx.save()
      if (L.alpha != null) ctx.globalAlpha = L.alpha
      if (L.blend) ctx.globalCompositeOperation = L.blend
      if (L.filter) ctx.filter = L.filter
      const z = (L.z0 ?? 1.1) + ((L.z1 ?? 1.0) - (L.z0 ?? 1.1)) * ease.out(u / (L.zs || 0.8))
      drawCover(im, { focus: L.focus || A.focus?.[L.img] || [0.5, 0.5], zoom: z, dy: (L.tilt || 0) * (1 - ease.out(u / (L.ts || 0.8))) * H })
      ctx.restore()
      if (L.grade) grade(L.grade, L.gradeA ?? 1)
    } else if (t === 'sil') placed(silhouette(L.img, L), L, u)
    else if (t === 'cut') placed(cutoutKey(L.img, L), L, u)
    else if (t === 'stickers') {
      const n = L.n || 8
      for (let k = 0; k < n; k++) {
        const s0 = (L.seed ?? seed) * 31 + k
        const cl = (L.colors || ['yellow', 'yellow', 'blue'])[k % (L.colors || [0, 0, 0]).length]
        const r = (L.r || 70) * (0.5 + hash(s0, 3) * 0.9) * (1 + 0.12 * Math.sin(u * 14 + k))
        const x = (L.xs?.[k] ?? hash(s0, 1)) * W, y = (L.ys?.[k] ?? hash(s0, 2)) * H + Math.sin(u * 7 + k) * 10
        if (L.pop && u < hash(s0, 5) * L.pop) continue
        stickerStar(x, y, r, cl, hash(s0, 4) * 1.2 - 0.6 + u * (hash(s0, 6) - 0.5) * 2)
      }
    } else if (t === 'gmap') gradientMap(L.map || 'thermal', (L.shift || 0) + u * (L.cycle || 0), L.a ?? 1)
    else if (t === 'grade') grade(L.g, L.a ?? 1)
    else if (t === 'word') glowText(L.text, font(L.font || 'anton', L.size || 200, L.weight || 400), W * (L.x ?? 0.5), H * (L.y ?? 0.5), col(L.color || '#ffe3f6'), L.glow === false ? null : col(L.glow || 'pink'), { blurs: L.blurs || [80, 34, 12], core: L.core ? col(L.core) : undefined })
  }
}

KIND.collage = async (s, u, ub, fr) => {
  bg(s.bg || 'black')
  await collage(s.layers, u, ub, s.i)
  if (s.word || s.words) await KIND.words({ ...s, img: null, bg: 'transparent' }, u, ub, fr)
}

// scribble: the stop-motion painted opener, a new hand-made frame every few frames
KIND.scribble = async (s, u, ub, fr) => {
  const hold = s.hold || 3
  const k = Math.floor(Math.floor(u * 30) / hold)
  const pal = s.pal || ['#d8261c', '#efe2c4', '#f2c230', '#ff6fb5', '#1b1530', '#e9d6b0']
  const imgs = s.imgs || []
  if (imgs.length && hash(k, 1) < (s.imgP ?? 0.45)) {
    const ref = imgs[k % imgs.length]
    drawCover(painted(ref, 4, 500, 1.6) || picture(ref), { zoom: 1.1 + hash(k, 2) * 0.6, focus: [hash(k, 3), hash(k, 4)] })
  } else bg(pal[Math.floor(hash(k, 5) * pal.length)])
  // a rounded TV-screen blob of flat paint
  ctx.save()
  const bx = W * (0.1 + hash(k, 6) * 0.3), by = H * (0.15 + hash(k, 7) * 0.4), bw = W * (0.5 + hash(k, 8) * 0.4), bh = H * (0.25 + hash(k, 9) * 0.3)
  ctx.fillStyle = pal[Math.floor(hash(k, 10) * pal.length)]
  ctx.globalAlpha = 0.92
  ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, Math.min(bw, bh) * 0.28); ctx.fill()
  ctx.globalAlpha = 1
  // chalk scribbles
  for (let n = 0; n < 3 + hash(k, 11) * 4; n++) {
    ctx.strokeStyle = hash(k, n, 12) < 0.6 ? 'rgba(250,246,236,0.9)' : 'rgba(20,14,20,0.85)'
    ctx.lineCap = 'round'
    let x = hash(k, n, 13) * W, y = hash(k, n, 14) * H
    for (let pass = 0; pass < 3; pass++) {
      ctx.lineWidth = 4 + hash(k, n, 15) * 10 - pass * 2
      ctx.beginPath(); let xx = x + pass * 3, yy = y + pass * 2; ctx.moveTo(xx, yy)
      for (let m = 0; m < 10; m++) { xx += (hash(k, n, m, 16) - 0.5) * 260; yy += (hash(k, n, m, 17) - 0.5) * 260; ctx.quadraticCurveTo(xx + (hash(k, n, m, 18) - 0.5) * 120, yy + (hash(k, n, m, 19) - 0.5) * 120, xx, yy) }
      ctx.stroke()
    }
  }
  ctx.restore()
}

// invite: the end page, Align's own invite card (no store chrome)
KIND.invite = async (s, u, ub, fr) => {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#ff5fc8'); g.addColorStop(0.3, '#f45ec4'); g.addColorStop(1, '#2a0f3e')
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H)
  const slide = ease.out(u / 0.25)
  ctx.save(); ctx.translate(0, (1 - slide) * 120)
  glowText('align', font('garamond', 150, 500), W / 2 - 40, H * 0.1, '#1a0b2c', null)
  sparkle(W / 2 + 150, H * 0.085, 34, '#1a0b2c', 0, false)
  // app row
  const iy = H * 0.19
  ctx.fillStyle = '#150b35'; ctx.beginPath(); ctx.roundRect(70, iy, 190, 190, 44); ctx.fill()
  alignMark(165, iy + 95, 190, 1, { stroke: 1.1, line: 'rgba(242,199,92,0.95)' })
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'
  ctx.fillStyle = '#1a0b2c'; ctx.font = font('inter', 46, 800); ctx.fillText('Align', 300, iy + 70)
  ctx.font = font('inter', 34, 600); ctx.fillStyle = 'rgba(26,11,44,0.75)'; ctx.fillText(s.sub || 'chart first, face last', 300, iy + 118)
  ctx.fillStyle = '#1a0b2c'; ctx.beginPath(); ctx.roundRect(300, iy + 140, 150, 58, 29); ctx.fill()
  ctx.fillStyle = '#ff6ad5'; ctx.font = font('inter', 30, 800); ctx.textAlign = 'center'; ctx.fillText('JOIN', 375, iy + 180)
  // two panels
  const py = H * 0.34, ph = H * 0.56
  ctx.save(); ctx.beginPath(); ctx.roundRect(60, py, 600, ph, 46); ctx.clip()
  const pg = ctx.createLinearGradient(0, py, 0, py + ph); pg.addColorStop(0, '#2a1a5e'); pg.addColorStop(1, '#0b0620'); ctx.fillStyle = pg; ctx.fillRect(60, py, 600, ph)
  if (s.img) { ctx.globalAlpha = 0.85; drawCover(painted(s.img, 3, 640) || picture(s.img), { x: 60, y: py + ph * 0.42, w: 600, h: ph * 0.58, focus: A.focus?.[s.img] || [0.5, 0.5] }); ctx.globalAlpha = 1 }
  ctx.restore()
  glowText("YOU'RE", font('anton', 128), 360, py + 120, '#ffd9f2', '#ff4fb8', { blurs: [30] })
  glowText('INVITED', font('anton', 128), 360, py + 250, '#ffd9f2', '#ff4fb8', { blurs: [30] })
  ctx.save(); ctx.beginPath(); ctx.roundRect(690, py, 420, ph, 46); ctx.clip()
  ctx.fillStyle = '#ffc6ec'; ctx.fillRect(690, py, 420, ph)
  ctx.restore()
  stickerStar(800, py + 120, 60, 'pink', 0.2)
  ctx.fillStyle = '#1a0b2c'; ctx.textAlign = 'left'; ctx.font = font('anton', 96)
  ;(s.side || ['A NEW', 'DECK', 'EVERY', 'NIGHT']).forEach((l, i) => ctx.fillText(l, 730, py + 290 + i * 104))
  ctx.restore()
}

// post effects: bulge warp (fisheye), drip/smear, white flash
let tmpA = null, tmpB = null
function warpFrame(k) {
  if (!tmpA) { tmpA = offscreen(W, H); tmpB = offscreen(W, H) }
  const a = tmpA.getContext('2d'), b = tmpB.getContext('2d')
  a.clearRect(0, 0, W, H); a.drawImage(cv, 0, 0)
  // horizontal: centre columns magnified
  const map = (d) => Math.sign(d) * Math.pow(Math.abs(d), 1 + k)
  b.clearRect(0, 0, W, H)
  const step = 3
  for (let x = 0; x < W; x += step) {
    const d = (x + step / 2 - W / 2) / (W / 2), sx = W / 2 + map(d) * W / 2
    const d2 = (x + step * 1.5 - W / 2) / (W / 2), sx2 = W / 2 + map(d2) * W / 2
    b.drawImage(tmpA, sx, 0, Math.max(0.5, sx2 - sx), H, x, 0, step, H)
  }
  mainCtx.save(); mainCtx.globalCompositeOperation = 'copy'
  for (let y = 0; y < H; y += step) {
    const d = (y + step / 2 - H / 2) / (H / 2), sy = H / 2 + map(d) * 0.6 * H / 2 + d * 0.4 * H / 2
    const d2 = (y + step * 1.5 - H / 2) / (H / 2), sy2 = H / 2 + map(d2) * 0.6 * H / 2 + d2 * 0.4 * H / 2
    mainCtx.drawImage(tmpB, 0, sy, W, Math.max(0.5, sy2 - sy), 0, y, W, step)
    if (y === 0) mainCtx.globalCompositeOperation = 'source-over'
  }
  mainCtx.restore()
}
function dripFrame(amount, u, seed) {
  if (!tmpA) { tmpA = offscreen(W, H); tmpB = offscreen(W, H) }
  const a = tmpA.getContext('2d'); a.clearRect(0, 0, W, H); a.drawImage(cv, 0, 0)
  mainCtx.save(); mainCtx.globalCompositeOperation = 'lighten'
  const sw = 6
  for (let x = 0; x < W; x += sw) {
    const n = 0.35 + 0.65 * Math.pow(hash(Math.floor(x / 18), seed, 5), 2)
    const L = amount * n * H * 0.5
    if (L < 2) continue
    mainCtx.globalAlpha = 0.85
    mainCtx.drawImage(tmpA, x, 0, sw, H, x, 0, sw, H + L)
    mainCtx.globalAlpha = 0.5
    mainCtx.drawImage(tmpA, x, 0, sw, H, x, 0, sw, H + L * 2.2)
  }
  mainCtx.restore()
}

// ---------- frame ----------
let lastShot = -1
let keyCv = null, keyX = null
window.frame = async (t, o = {}) => {
  const fps = S.fps || 30
  const fr = Math.round(t * fps)
  let s = shots.find((x) => t >= x.t0 && t < x.t0 + x.dur) || shots[shots.length - 1]
  const u = t - s.t0, ub = u / beat
  // resolve pictures used this frame
  for (const [ref, url] of Object.entries(A.images)) { const v = IMG.get(url); if (v instanceof Promise) IMG.set(url, await v) }
  ctx.save()
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; ctx.shadowBlur = 0
  // punch-in on the cut: two frames of zoom + split
  const cutF = Math.floor(u * fps)
  const punch = s.punch !== false && cutF < 2 && s.i > 0
  if (punch) { ctx.translate(W / 2, H / 2); ctx.scale(1.04 - cutF * 0.02, 1.04 - cutF * 0.02); ctx.translate(-W / 2, -H / 2) }
  if (s.shake) { const a = s.shake * Math.max(0, 1 - u / 0.4); ctx.translate((hash(fr, 31) - 0.5) * a, (hash(fr, 32) - 0.5) * a) }
  await (KIND[s.k] || KIND.words)(s, u, ub, fr)
  ctx.restore()
  if (s.warp) { const wv = typeof s.warp === 'number' ? s.warp : s.warp.k; warpFrame(wv * (1 + 0.35 * Math.exp(-u * 8))) }
  if (s.drip) dripFrame(s.drip * clamp((u - (s.dripAt || 0)) / Math.max(0.05, s.dur - (s.dripAt || 0))), u, s.i)
  // post: chromatic split on the cut, grain, vignette, flicker
  if (punch && S.post?.split !== false) {
    ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.35
    ctx.drawImage(cv, 10, 0); ctx.drawImage(cv, -10, 0); ctx.restore()
  }
  const post = { grain: 0.16, vignette: 0.8, flicker: 0.04, ...(S.post || {}), ...(s.post || {}) }
  if (post.vignette) { ctx.save(); ctx.globalAlpha = post.vignette; ctx.drawImage(vignette, 0, 0); ctx.restore() }
  if (post.grain) {
    ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = post.grain
    ctx.drawImage(grain[fr % grain.length], 0, 0, W, H); ctx.restore()
  }
  if (s.white) { const wf = Math.floor(u * fps); if (wf < s.white) { ctx.save(); ctx.globalAlpha = 1 - wf / (s.white + 1) * 0.6; ctx.globalCompositeOperation = s.whiteMode || 'screen'; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); ctx.restore() } }
  if (post.flicker) { ctx.fillStyle = `rgba(0,0,0,${post.flicker * hash(fr, 77)})`; ctx.fillRect(0, 0, W, H) }
  return cv.toDataURL('image/jpeg', o.q || 0.9)
}
