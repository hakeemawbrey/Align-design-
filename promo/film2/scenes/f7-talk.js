// ─────────────────────────────────────────────── F7 · IT'S MUTUAL → THEN YOU TALK (v5: the promo v13 beats, 23.85–29.45)
// One sky spine: the same sky / star layers / moon / grain as f3–f6 (./f3-chart.js), with the first film's S7 aurora
// laid over it. v5 replaces v4's phone screens with the finalized promo's card beats:
//   23.85–24.00 fades up over f6 (same sky; f6's card has receded, the moon is home)
//   23.95–24.45 two face-down Align cards glide in from both edges · 24.50 / 24.60 they flip (holo backs → Hakeem, Juniper)
//               on a white bloom between them · 24.75 "IT'S MUTUAL / You both aligned." (right) · hold to 26.15
//   26.15–26.50 cards + caption drift out left / fade
//   26.50 "THE TALK DECK / Then you talk in cards." (left) · 26.55 + i·0.09 five gold talk cards deal into a fan (right)
//   27.40–27.80 the Star lifts out of the fan (gold ring + glint 27.8) · hold · 28.95–29.45 drift down + fade (f8 types)
import { clamp, lerp, prog, ease, tw, rng, el, C } from '../../src/lib.js'
import { W, H, VERT, A, SERIF, MONO, fill, img } from '../../src/scenes/common.js'
import { drawMoon } from '../../src/scenes/fx-moon.js'
import { drawSky, skyCam, drawGrain, MOON_HOME } from './f3-chart.js'

const T0 = 23.85, T1 = 29.45
const T_IN = 23.82, T_FLIP = [24.5, 24.6], CAP_A = 24.75, A_OUT = 26.15
const CAP_B = 26.5, T_DEAL = 26.55, T_LIFT = 27.4, T_GLINT = 27.8, T_EXIT = 28.95
const AU_IN = [23.85, 24.6], AU_OUT = [29.0, 29.45]

// ── shared sky camera for f7 + f8: continues skyCam (static after 15.2) with a slow linear drift + push-in,
//    so nothing eases to a dead hold at the 24.0 / 26.6 handoffs. f8 imports these so its sky is identical.
export function skyPan(t) { return [-(t - 24) * 7, (t - 24) * 3.5] }
export function skyZoom(t) { return 1 + 0.008 * (t - 24) }
let DIM = null
function dimPlate() {
  if (DIM) return DIM
  DIM = document.createElement('canvas'); DIM.width = W; DIM.height = H
  const x = DIM.getContext('2d')
  x.fillStyle = 'rgba(11,6,32,0.34)'; x.fillRect(0, 0, W, H)
  x.save(); x.translate(W / 2, H / 2); if (VERT) x.scale(0.62, 1.05); else x.scale(1, 0.6)
  const g = x.createRadialGradient(0, 0, 0, 0, 0, 1000)
  g.addColorStop(0, 'rgba(11,6,32,0.5)'); g.addColorStop(0.55, 'rgba(11,6,32,0.32)'); g.addColorStop(1, 'rgba(11,6,32,0)')
  x.fillStyle = g; x.fillRect(-1100, -1100, 2200, 2200); x.restore()
  return DIM
}
/** paint the S1 sky (opaque) + its crescent moon at drawSky's own spot; moonGlow lets f8 brighten it */
export function paintSky(bx, t, { moonAlpha = 1, moonGlow = 3 } = {}) {
  const z = skyZoom(t), pan = skyPan(t)
  bx.setTransform(z, 0, 0, z, W / 2 * (1 - z), H / 2 * (1 - z))
  drawSky(bx, t, { pan, moon: 0 })
  bx.setTransform(1, 0, 0, 1, 0, 0)
  bx.drawImage(dimPlate(), 0, 0)                     // nebula dimmed toward ~35% in the middle, where phone/type sit
  bx.setTransform(z, 0, 0, z, W / 2 * (1 - z), H / 2 * (1 - z))
  const { zoom, dx, dy } = skyCam(t)
  const driftX = dx + pan[0], driftY = dy + pan[1]
  // same placement as drawSky's moon after its 7.5 move (1716, 122, r52·zoom, phase .14) — f3–f6 moon spot
  drawMoon(bx, MOON_HOME.x + driftX * 1.3, MOON_HOME.y + driftY * 1.3, 52 * zoom, 0.14, { alpha: moonAlpha, glow: moonGlow, earthshine: 1, darkAlpha: 0.62 })
  bx.setTransform(1, 0, 0, 1, 0, 0)
}
/** shared grain look (≥0.5, overlay) */
export function grainCanvas(parent, op = 0.55) {
  const c = el('canvas', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', mixBlendMode: 'overlay', opacity: op, pointerEvents: 'none' }, parent)
  c.width = W; c.height = H
  return c.getContext('2d')
}

const MW = VERT ? 420 : 400, MH = Math.round(MW * 1548 / 1152)                 // match cards (holo backs / fronts) 400 × 538
const MX = VERT ? [300, 780] : [560, 990], MY = VERT ? 800 : H / 2 - 10
const CW = 290, CH = Math.round(CW * 1194 / 744)                    // talk cards 290 × 465
const FAN_C = VERT ? { x: 540, y: 1180 + 900 } : { x: 1430, y: 560 + 900 }, FAN_R = 900               // fan pivot well below the hand
const FAN = [{ src: 'card-talk-2.png', a: -16 }, { src: 'card-talk-4.png', a: -8 }, { src: 'card-talk-3.png', a: 0, hero: true }, { src: 'card-talk-5.png', a: 8 }, { src: 'card-talk-6.png', a: 16 }]

export default function build(stage) {
  const root = fill(stage, { background: C.void })
  // ── sky: the shared S1 nebula plate (canvas), then the S7 aurora as an OVERLAY layer on top of it
  const bgC = el('canvas', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px' }, root)
  bgC.width = W; bgC.height = H
  const bx = bgC.getContext('2d')
  const sky = fill(root, { background: 'transparent', opacity: 0 })     // aurora overlay (fades in/out)
  // dims the nebula's centre under the phone + caption (~35% plate there), part of the overlay
  fill(sky, { background: 'radial-gradient(70% 62% at 50% 46%, rgba(9,4,26,0.62) 0%, rgba(9,4,26,0.42) 55%, rgba(9,4,26,0.08) 100%)' })
  const GA = el('canvas', { position: 'absolute', left: '-240px', top: '-240px', width: (W + 480) + 'px', height: (H + 480) + 'px', mixBlendMode: 'screen', transformOrigin: '50% 66%', opacity: 0.8 }, sky)
  GA.width = W + 480; GA.height = H + 480
  {
    const g = GA.getContext('2d'), r = rng(7707)
    // a very flat dome whose crown sits on the aurora hem (screen y ≈ 790), never across the phone's middle
    const gx = (W + 480) * 0.52, gy = 240 + 790 + 420, RX = 2200, RY = 420, ROT = -0.03
    const at = (a, off) => {
      const x = Math.cos(a) * (RX + off), y = Math.sin(a) * (RY + off * 0.5)
      return [gx + x * Math.cos(ROT) - y * Math.sin(ROT), gy + x * Math.sin(ROT) + y * Math.cos(ROT)]
    }
    const A0 = Math.PI * 1.13, A1 = Math.PI * 1.87
    for (let k = 0; k < 340; k++) {
      const u = k / 339, a = lerp(A0, A1, u), fade = Math.sin(Math.PI * u)
      const [x, y] = at(a, (r() - 0.5) * 40)
      const col = u < 0.5 ? [lerp(242, 232, u * 2), lerp(170, 98, u * 2), lerp(120, 160, u * 2)] : [lerp(232, 170, u * 2 - 1), lerp(98, 120, u * 2 - 1), lerp(160, 255, u * 2 - 1)]
      const rad = 60 + r() * 50
      const gr = g.createRadialGradient(x, y, 0, x, y, rad)
      gr.addColorStop(0, `rgba(${col.map(Math.round)},${0.085 * fade})`); gr.addColorStop(1, `rgba(${col.map(Math.round)},0)`)
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 6.29); g.fill()
    }
    for (let k = 0; k < 1400; k++) {
      const u = r(), a = lerp(A0, A1, u), fade = Math.sin(Math.PI * u)
      const off = (r() + r() + r() - 1.5) * 70
      const [x, y] = at(a, off)
      const s = r() < 0.06 ? 1.6 : 0.4 + r() * 0.8
      g.fillStyle = `rgba(255,244,230,${(0.18 + r() * 0.55) * fade * Math.max(0, 1 - Math.abs(off) / 130)})`
      g.beginPath(); g.arc(x, y, s, 0, 6.29); g.fill()
    }
  }
  // full-resolution curtain of crisp vertical rays (the first film's S7 look at ~25–26s), hem y ≈ 760–820
  const AU = el('canvas', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', mixBlendMode: 'screen' }, sky)
  AU.width = W; AU.height = H
  const au = AU.getContext('2d')
  const NR = 300, HEM = 0.732
  const ar = rng(7171), RAYS = Array.from({ length: NR }, (_, k) => ({ u: (k + ar()) / NR, h: 0.55 + ar() * 0.7, a: 0.35 + ar() * 0.65, ph: ar() * 6.28, sp: 0.6 + ar() * 1.4, w: 1.6 + ar() * 2.6 }))
  const hemY = (u, t, hh) => hh * (HEM + 0.02 * Math.sin(u * 5.2 + t * 0.45) + 0.009 * Math.sin(u * 13 - t * 0.8))
  function drawAurora(t, k) {
    au.clearRect(0, 0, AU.width, AU.height)
    const w = AU.width, hh = AU.height
    au.globalCompositeOperation = 'lighter'
    RAYS.forEach(r => {
      const x = r.u * w, hem = hemY(r.u, t, hh) + (1 - k) * 40
      const env = Math.pow(Math.sin(Math.PI * clamp(r.u * 1.08 - 0.04, 0, 1)), 0.7)
      const fl = r.a * (0.55 + 0.45 * Math.sin(t * r.sp + r.ph)) * env * k
      // rays rise out of the hem as the overlay arrives
      const len = hh * 0.34 * r.h * (0.85 + 0.15 * Math.sin(t * 0.6 + r.ph)) * lerp(0.3, 1, ease.outCubic(k))
      const warm = clamp(1 - r.u * 3.2, 0, 1)
      const c0 = warm > 0 ? `${Math.round(lerp(232, 242, warm))},${Math.round(lerp(98, 154, warm))},${Math.round(lerp(138, 74, warm))}` : '232,98,138'
      const g = au.createLinearGradient(0, hem, 0, hem - len)
      g.addColorStop(0, 'rgba(255,214,226,0)')
      g.addColorStop(0.03, `rgba(255,190,214,${0.5 * fl})`)
      g.addColorStop(0.1, `rgba(${c0},${0.6 * fl})`)
      g.addColorStop(0.42, `rgba(190,96,240,${0.26 * fl})`)
      g.addColorStop(1, 'rgba(140,90,255,0)')
      au.fillStyle = g
      au.globalAlpha = 0.55; au.fillRect(x - r.w * 2, hem - len, r.w * 4, len + 2)   // soft sheath
      au.globalAlpha = 1; au.fillRect(x - r.w / 2, hem - len, r.w, len + 2)         // crisp core
      au.globalAlpha = 1
    })
    au.beginPath()
    for (let i = 0; i <= 96; i++) { const u = i / 96, y = hemY(u, t, hh) + (1 - k) * 40; i ? au.lineTo(u * w, y) : au.moveTo(u * w, y) }
    const hg = au.createLinearGradient(0, 0, w, 0)
    hg.addColorStop(0, 'rgba(242,154,74,0)'); hg.addColorStop(0.18, `rgba(242,154,74,${0.4 * k})`); hg.addColorStop(0.5, `rgba(255,130,180,${0.5 * k})`)
    hg.addColorStop(0.85, `rgba(190,110,255,${0.4 * k})`); hg.addColorStop(1, 'rgba(190,110,255,0)')
    au.strokeStyle = hg; au.lineWidth = 4; au.shadowColor = `rgba(255,120,180,${0.8 * k})`; au.shadowBlur = 24
    au.stroke(); au.shadowBlur = 0
    au.globalCompositeOperation = 'source-over'
  }
  // a low warm bloom under the curtain so the sky isn't flat
  const BLOOM = [
    { c: '232,98,138', x: 0.30, y: 1.1, r: 760, a: 0.3 },
    { c: '180,92,255', x: 0.72, y: 1.08, r: 820, a: 0.3 },
  ].map((b, i) => ({ ...b, i, e: el('div', { position: 'absolute', width: b.r * 2 + 'px', height: b.r * 2 + 'px', borderRadius: '50%', mixBlendMode: 'screen',
    background: `radial-gradient(closest-side, rgba(${b.c},${b.a}), rgba(${b.c},${b.a * 0.4}) 48%, rgba(${b.c},0) 100%)` }, sky) }))

  // ── pixel sparkles + field twinkles (canvas, scene space)
  const cv = el('canvas', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px' }, root)
  cv.width = W; cv.height = H
  const cx = cv.getContext('2d')
  const fr = rng(7240)
  const FIELD = Array.from({ length: 60 }, () => {
    let x, y
    do { x = fr() * W; y = fr() * H } while (x > 380 && x < 1880 && y > 220 && y < 860)
    return { x, y, u: fr() < 0.22 ? 3 : 2, ph: fr() * 6.28, sp: 1.5 + fr() * 2.5, a: 0.4 + fr() * 0.5 }
  })
  function pix(x, y, u, a, col, big) {
    if (a <= 0.003) return
    x = Math.round(x); y = Math.round(y)
    cx.fillStyle = `rgba(${col},${a})`
    cx.fillRect(x - u / 2, y - u / 2, u, u)
    cx.fillStyle = `rgba(${col},${a * 0.75})`
    cx.fillRect(x - u / 2, y - u * 1.5, u, u); cx.fillRect(x - u / 2, y + u / 2, u, u)
    cx.fillRect(x - u * 1.5, y - u / 2, u, u); cx.fillRect(x + u / 2, y - u / 2, u, u)
    if (big) {
      cx.fillStyle = `rgba(${col},${a * 0.4})`
      cx.fillRect(x - u / 2, y - u * 2.5, u, u); cx.fillRect(x - u / 2, y + u * 1.5, u, u)
      cx.fillRect(x - u * 2.5, y - u / 2, u, u); cx.fillRect(x + u * 1.5, y - u / 2, u, u)
    }
  }
  // burst from the landed card: 14 pixel stars flung outward on deterministic rays
  const br = rng(2542)
  const BURST = Array.from({ length: 16 }, (_, i) => ({ a: (i / 16) * Math.PI * 2 + br() * 0.3, d: 150 + br() * 170, u: br() < 0.4 ? 4 : 3, col: ['255,226,160', '255,246,234', '242,199,92', '255,190,214'][i % 4], dl: br() * 0.08 }))

  // ── cards in perspective
  const tilt = fill(root, { background: 'transparent' })
  const persp = el('div', { position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', perspective: '2200px' }, tilt)
  const bloomA = el('div', { position: 'absolute', left: ((MX[0] + MX[1]) / 2 - 420) + 'px', top: (MY - 420) + 'px', width: '840px', height: '840px', borderRadius: '50%', mixBlendMode: 'screen',
    background: 'radial-gradient(closest-side, rgba(255,250,244,0.95), rgba(226,206,255,0.45) 32%, rgba(180,140,255,0.12) 62%, rgba(180,140,255,0) 100%)', opacity: 0 }, persp)
  const pair = ['card-match-me.png', 'card-match-them.png'].map((src, i) => {
    const g = el('div', { position: 'absolute', left: -MW / 2 + 'px', top: -MH / 2 + 'px', width: MW + 'px', height: MH + 'px', transformStyle: 'preserve-3d', willChange: 'transform' }, persp)
    const face = (s, back) => { const f = el('div', { position: 'absolute', inset: 0, backfaceVisibility: 'hidden', transform: back ? 'rotateY(180deg)' : 'none' }, g)
      img(f, A + 'holo/' + s, { left: 0, top: 0, width: '100%', height: '100%', filter: 'drop-shadow(0 30px 40px rgba(4,2,14,0.6))' }); return f }
    const faces = [face(src, false), face('card-match-back.png', true)]   // fade the faces, not g (opacity on g would flatten the 3D flip)
    return { g, i, faces }
  })
  const cards = FAN.map(f => {
    const c = el('div', { position: 'absolute', left: 0, top: 0, width: CW + 'px', height: CH + 'px', marginLeft: -CW / 2 + 'px', marginTop: -CH / 2 + 'px', opacity: 0, willChange: 'transform' }, persp)
    const ring = el('div', { position: 'absolute', inset: '-40px', borderRadius: '40px', background: 'radial-gradient(closest-side, rgba(242,199,92,0.6), rgba(242,199,92,0.16) 60%, rgba(242,199,92,0) 100%)', opacity: 0 }, c)
    img(c, A + f.src, { left: 0, top: 0, width: '100%', height: '100%', filter: 'drop-shadow(0 26px 34px rgba(4,2,14,0.65))' })
    const clip = el('div', { position: 'absolute', inset: '3%', borderRadius: '6%', overflow: 'hidden', mixBlendMode: 'screen' }, c)
    const sheen = el('div', { position: 'absolute', left: '-60%', top: '-30%', width: '45%', height: '160%', transform: 'rotate(20deg)', opacity: 0,
      background: 'linear-gradient(90deg, rgba(255,226,160,0) 0%, rgba(255,226,160,0.55) 40%, rgba(255,252,240,0.95) 50%, rgba(255,226,160,0.55) 60%, rgba(255,226,160,0) 100%)' }, clip)
    return { ...f, c, ring, sheen }
  })

  // ── captions (S7 style): mono eyebrow + serif italic line, soft indigo scrim; above the grain
  const gx = grainCanvas(root, 0.3)
  const capLayer = fill(root, { background: 'transparent' })
  function caption(left, right, eyebrow, words, vtop) {
    const box = el('div', { position: 'absolute', top: (VERT ? vtop : H / 2 - 70) + 'px', ...(VERT ? { left: 0, width: W + 'px', textAlign: 'center' } : right != null ? { right: right + 'px', textAlign: 'right' } : { left: left + 'px', textAlign: 'left' }), opacity: 0, isolation: 'isolate' }, capLayer)
    el('div', { position: 'absolute', left: '-300px', right: '-300px', top: '-130px', bottom: '-130px', zIndex: -1,
      background: `radial-gradient(closest-side, ${[[0, 1], [25, 0.95], [48, 0.76], [66, 0.48], [82, 0.2], [100, 0]].map(([o, k]) => `rgba(11,6,32,${(0.6 * k).toFixed(3)}) ${o}%`).join(', ')})` }, box)
    el('div', { fontFamily: MONO, fontSize: '28px', letterSpacing: '0.24em', color: C.bone, textShadow: '0 0 16px rgba(8,4,24,0.85)', marginBottom: '14px' }, box, eyebrow)
    const line = el('div', { fontFamily: SERIF, fontStyle: 'italic', fontSize: '80px', lineHeight: 1.05, color: '#efe6d6', whiteSpace: 'nowrap', textShadow: '0 0 26px rgba(8,4,24,0.75), 0 0 8px rgba(8,4,24,0.6)' }, box, '')
    const sp = words.map((w, i) => el('span', { display: 'inline-block', opacity: 0, marginRight: i < words.length - 1 ? '0.24em' : '0' }, line, w))
    return { box, sp }
  }
  const capA = caption(MX[1] + MW / 2 + 80, null, 'IT’S MUTUAL', ['You', 'both', 'aligned.'], 1230)
  const capB = caption(null, W - 930, 'THE TALK DECK', ['Then', 'you', 'talk', 'in', 'cards.'], 640)
  function showCap(c, t, a, out) {
    const ci = ease.outCubic(prog(t, a, a + 0.32)), co = ease.inQuad(prog(t, out, out + 0.3))
    c.box.style.opacity = String(Math.min(prog(t, a, a + 0.12), 1 - co))
    c.box.style.transform = VERT ? `translateY(${lerp(24, 0, ci)}px)` : `translateX(${lerp(c.box.style.textAlign === 'right' ? -36 : 36, 0, ci)}px)`
    c.sp.forEach((s, i) => {
      const p = ease.outCubic(prog(t, a + 0.05 + i * 0.055, a + 0.3 + i * 0.055))
      s.style.opacity = String(p); s.style.transform = `translateY(${lerp(18, 0, p)}px)`; s.style.filter = p < 1 ? `blur(${(1 - p) * 6}px)` : 'none'
    })
  }

  return {
    start: T0, end: T1, root, fadeIn: 0.15,
    update(t) {
      paintSky(bx, t)
      const auK = ease.inOutQuad(prog(t, AU_IN[0], AU_IN[1])) * (1 - ease.inOutQuad(prog(t, AU_OUT[0], AU_OUT[1])))
      sky.style.opacity = String(auK)
      GA.style.transform = `rotate(${(t - 24.8) * 0.25}deg)`
      if (auK > 0.002) drawAurora(t, ease.inOutQuad(prog(t, AU_IN[0], AU_IN[1])))
      BLOOM.forEach(b => {
        b.e.style.transform = `translate(${b.x * W - b.r + Math.sin(t * 0.4 + b.i * 2) * 70}px, ${b.y * H - b.r + Math.cos(t * 0.5 + b.i) * 30}px)`
      })

      // ── beat A: two face-down cards glide in, flip together on a white bloom
      const aOut = ease.inCubic(prog(t, A_OUT, A_OUT + 0.38))
      pair.forEach(({ g, i, faces }) => {
        const inn = ease.outCubic(prog(t, T_IN + i * 0.06, T_IN + 0.5 + i * 0.06))
        const fl = ease.inOutCubic(prog(t, T_FLIP[i], T_FLIP[i] + 0.38))
        const from = MX[i] + (i ? 320 : -320)
        const x = lerp(from, MX[i], inn) - aOut * (700 + i * 200)
        const y = MY + Math.sin((t - 24) * 1.2 + i * 1.7) * 6 + lerp(40, 0, inn)
        const rz = lerp(i ? 9 : -9, i ? 2.5 : -2.5, inn) * (1 - fl * 0.6)
        const ry = 180 - 180 * fl + (i ? -6 : 6) * (1 - fl) + Math.sin((t - 24) * 0.9 + i) * 2.5 * fl
        const sc = 1 + 0.05 * Math.sin(Math.PI * fl)
        const op = String(ease.outQuad(prog(t, T_IN + i * 0.06, T_IN + 0.3 + i * 0.06)) * (1 - aOut))
        faces.forEach(f => { f.style.opacity = op })
        g.style.transform = `translate(${x}px, ${y}px) rotateZ(${rz}deg) rotateY(${ry}deg) scale(${sc})`
      })
      const bl = tw(t, [[T_FLIP[0] + 0.12, 0], [T_FLIP[1] + 0.3, 1, ease.outQuad], [T_FLIP[1] + 1.3, 0.22, ease.inOutQuad]]) * (1 - aOut)
      bloomA.style.opacity = String(bl)
      bloomA.style.transform = `scale(${lerp(0.7, 1.05, bl)})`
      showCap(capA, t, CAP_A, A_OUT)

      // ── beat B: the talk deck deals into a fan, the Star lifts out
      const bOut = ease.inCubic(prog(t, T_EXIT, T1))
      cards.forEach((c, i) => {
        const d = ease.outCubic(prog(t, T_DEAL + i * 0.09, T_DEAL + 0.5 + i * 0.09))
        const a = c.a * Math.PI / 180
        let x = FAN_C.x + Math.sin(a) * FAN_R, y = FAN_C.y - Math.cos(a) * FAN_R
        x = lerp(W + 320, x, d); y = lerp(y + 160, y, d)
        let rz = lerp(28, c.a, d), sc = 1
        if (c.hero) {
          const l = ease.outBack(prog(t, T_LIFT, T_LIFT + 0.4))
          y -= 70 * l; sc = 1 + 0.1 * l; rz *= 1 - l
        }
        y += Math.sin((t - 26) * 1.3 + i) * 4 * d + bOut * 160
        c.c.style.zIndex = c.hero ? '5' : String(i)
        c.c.style.opacity = String(prog(t, T_DEAL + i * 0.09, T_DEAL + 0.1 + i * 0.09) * (1 - bOut))
        c.c.style.transform = `translate(${x}px, ${y}px) rotateZ(${rz}deg) scale(${sc})`
        if (c.hero) {
          c.ring.style.opacity = String(tw(t, [[T_LIFT, 0], [T_GLINT + 0.05, 0.9, ease.outQuad], [T_GLINT + 0.7, 0.35, ease.inOutQuad]]))
          const gp = prog(t, T_GLINT, T_GLINT + 0.45)
          c.sheen.style.opacity = String(Math.sin(Math.PI * gp)); c.sheen.style.left = lerp(-60, 120, ease.inOutQuad(gp)) + '%'
        }
      })
      showCap(capB, t, CAP_B, T_EXIT + 0.05)
      capLayer.style.transform = `translateY(${bOut * 120}px)`

      // ── pixel layer: field twinkles under the aurora + a burst when the Star lifts
      cx.clearRect(0, 0, W, H)
      FIELD.forEach(f => pix(f.x, f.y, f.u, f.a * auK * (0.55 + 0.45 * Math.sin(t * f.sp + f.ph)), '255,250,242', false))
      const hx = FAN_C.x, hy = FAN_C.y - FAN_R - 70
      BURST.forEach(b => {
        const p = prog(t, T_GLINT + b.dl, T_GLINT + b.dl + 0.7)
        if (p <= 0 || p >= 1) return
        const d = ease.outCubic(p) * b.d * 1.2
        const blink = (Math.round(t * 30) + Math.round(b.a * 10)) % 3 === 0 ? 0.6 : 1
        pix(hx + Math.cos(b.a) * d, hy + Math.sin(b.a) * d * 0.9, b.u, (1 - ease.inQuad(p)) * blink, b.col, p < 0.5)
      })
      // sparkles around the flipped pair
      ;[[MX[0] - MW / 2 - 30, MY - MH / 2 + 40], [MX[1] + MW / 2 + 30, MY + MH / 2 - 60], [(MX[0] + MX[1]) / 2, MY - MH / 2 - 40]].forEach(([x, y], i) => {
        const k = prog(t, T_FLIP[1] + 0.3 + i * 0.1, T_FLIP[1] + 0.5 + i * 0.1) * (1 - aOut)
        pix(x - aOut * 700, y, 3, k * (0.55 + 0.45 * Math.sin(t * 3.3 + i * 2)), i % 2 ? '255,226,160' : '255,246,234', true)
      })
      drawGrain(gx, t)
    },
  }
}

export const cues = [
  ['whoosh', 23.92, 0.5, 0.08],             // two cards glide in
  ['whoosh', T_FLIP[0] - 0.02, 0.4, 0.07],  // they flip
  ['bell', T_FLIP[1] + 0.3, 880, 0.04, 1.8, 0], ['bell', T_FLIP[1] + 0.34, 1318.5, 0.025, 1.6, 0.2],
  ['glitter', T_FLIP[1] + 0.25, T_FLIP[1] + 0.9],
  ['bell', CAP_A + 0.02, 587.33, 0.03, 2.0, 0.25],
  ['whoosh', A_OUT, 0.45, 0.06],
  ...[0, 1, 2, 3, 4].map(i => ['tick', T_DEAL + i * 0.09, 0.05]),   // the fan deals
  ['bell', CAP_B + 0.02, 587.33, 0.04, 2.2, -0.2], ['bell', CAP_B + 0.24, 440, 0.03, 2.0, -0.25],
  ['bell', T_GLINT, 1174.66, 0.05, 1.6, 0.25], ['bell', T_GLINT + 0.03, 1760, 0.025, 1.2, 0.3],
  ['glitter', T_GLINT, T_GLINT + 0.5],
  ['whoosh', T_EXIT, 0.5, 0.05],
]
