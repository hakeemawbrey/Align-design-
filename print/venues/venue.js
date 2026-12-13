// Venue editions: date-spot cards for partner venues, drawn in the house frame (houston-cards/cards.html),
// like the Flora event card. Loaded by cards.html after flora.js.
// cards.html?view=card&side=front&sign=leo&venue=petit-beignets&item=beignet&rarity=GR&n=7&ground=css&artimg=../venues/petit-beignets/win/beignet-GR.png
// Same voice as the app: plain words, second person, the same three reads (SPARK, CLASH, ALIGN).
window.VENUES = {
  'petit-beignets': {
    code: 'PETIT BEIGNETS', run: 100, badge: '../venues/petit-beignets/art/badge.png',
    place: 'Petit Beignets & Tapioca', area: 'NW Houston', mode: 'Venue edition',
    // orange leads: the logo's orange on a burnt-sugar ground, with a warm pearl border
    palette: { color: '#f2903e', light: '#ffe4c4', dark: '#5a2108', ground: ['#e07a2e', '#b4501a', '#5e2309'] },
    pearl: ['repeating-linear-gradient(125deg, rgba(255,255,255,0) 0pt, rgba(255,255,255,0.55) 9pt, rgba(255,255,255,0) 20pt, rgba(255,190,140,0) 34pt, rgba(255,190,140,0.35) 44pt, rgba(255,190,140,0) 56pt)',
      'linear-gradient(125deg, #f3b98a 0%, #fff0dc 10%, #ffd7b8 20%, #fff6e6 30%, #ffe2c2 42%, #ffffff 50%, #f7c99c 60%, #ffe9d2 70%, #fff3e3 80%, #ffd2ae 90%, #f0b283 100%)'].join(', '),
    items: {
      beignet: { title: 'Beignets', strength: { pull: 3, push: 2, align: 3 },
        general: 'Hot, sweet and a little messy. You leave a trail of sugar and nobody minds.',
        pull: 'Someone who orders the second plate without asking. Sugar on the sleeve, no apology.',
        push: 'You keep the last one for yourself. Share it once and see what happens.',
        align: 'Matcha people, boba people, anyone sitting close enough to share a plate.' },
      matcha: { title: 'Matcha', strength: { pull: 2, push: 1, align: 3 },
        general: 'Calm on top, strong underneath. People drive across town just for you.',
        pull: 'A slow afternoon and someone who remembers exactly how you take it.',
        push: 'You go quiet when you’re sure. Say it out loud once.',
        align: 'Anyone who likes it green, a little bitter and a little sweet.' },
      tapioca: { title: 'Tapioca', strength: { pull: 3, push: 2, align: 2 },
        general: 'Soft outside, a chew nobody saw coming. You’re worth the detour.',
        pull: 'Two straws, one cup, a table by the window.',
        push: 'Half sweet or full sweet, you have opinions. Let them choose once.',
        align: 'Brown sugar, taro, Thai green. Whoever is in line behind you.' },
      coffee: { title: 'Cà Phê', strength: { pull: 2, push: 3, align: 2 },
        general: 'Strong, slow and sweet at the bottom. You’re at your best after dark.',
        pull: 'A late table and a conversation that outlasts the ice.',
        push: 'You take your time to drip. Not everyone waits. The right one does.',
        align: 'Night owls and early birds, meeting in the middle.' },
      banhmi: { title: 'Bánh Mì', strength: { pull: 2, push: 2, align: 3 },
        general: 'Crisp outside, bright inside. Two cultures, one kitchen, and you carry both.',
        pull: 'Someone who splits one with you and steals the pickled carrots.',
        push: 'Cilantro is not up for debate. Neither are you.',
        align: 'Anyone who knows the best things come from two places at once.' },
      sugar: { title: 'Powdered Sugar', strength: { pull: 3, push: 3, align: 3 }, mode: 'Special move',
        general: 'The special move. A little dust on everything, and the whole night gets sweeter.',
        pull: 'Someone who laughs when the sugar goes everywhere.',
        push: 'Black shirt, front row. You knew the risk.',
        align: 'Everyone at the table, by the end of the night.' },
      // the place card: the venue itself, for the night you meet there
      place: { title: 'Petit Beignets', dates: '22490 Hwy 249 · NW Houston', name: 'Date spot', strength: { pull: 3, push: 1, align: 3 },
        general: 'Vietnamese street food meets New Orleans. Two cultures, one kitchen, one table for two.',
        pull: 'Beignets fresh from the fryer and someone who doesn’t mind the sugar.',
        push: 'Everyone wants the window seat. Get there early or get there together.',
        align: 'Every sign at the table tonight. You met them here.' },
    },
  },
}

;(() => {
  const q = new URLSearchParams(location.search)
  const v = window.VENUES[q.get('venue')]
  if (!v) return
  const it = v.items[q.get('item')] || v.items.place
  const s = SIGNS.find((x) => x.id === q.get('sign')) || SIGNS[0]
  Object.assign(s, { animal: it.title, dates: it.dates || v.place, name: it.name || v.area, mode: it.mode || v.mode,
    general: it.general, pull: it.pull, push: it.push, align: it.align, strength: it.strength })
  SIGN_PALETTE[s.id] = v.palette
  window.PEARL = v.pearl
  Object.assign(EDITION, { code: v.code, run: v.run })
  // the venue's badge stands where the element orb sits
  document.addEventListener('DOMContentLoaded', () => {
    const st = document.createElement('style')
    st.textContent = `.ppanel-edge{background:linear-gradient(125deg,#e9a46c,#fff1e0 40%,#f3c49a 70%,#fff4e6)!important}
      .sphere{background:radial-gradient(circle at 35% 30%,#fff,#ffd2a8 22%,#ef8636 60%)!important}
      .vbadge{width:21pt;height:21pt;border-radius:50%;box-shadow:0 0 0 .6pt #fff3e3,0 0 4pt rgba(255,190,120,.6)}`
    document.head.appendChild(st)
    for (const o of document.querySelectorAll('.orb')) o.outerHTML = `<img class="vbadge" src="${v.badge}" alt="">`
    if (q.get('vfx')) applyVFX(q.get('vfx'), v)
    if (q.has('rules')) applyRules(q.get('item') || 'place', v)
  })
})()

// ---- TCG-study variants of the house card (?vfx=holo|reverse|etched|extended|popout|fullart|gold|serial|promo) ----
// Each borrows a common trading-card technique; on press, the shimmer layers become real foil, spot gloss or emboss.
function applyVFX(fx, v) {
  const A = '../venues/petit-beignets/', card = document.querySelector('.card.front'), trim = card.querySelector('.trim')
  const art = card.querySelector('.art'), img = art.querySelector('img'), pan = card.querySelector('.ppanel')
  const add = (parent, html) => { parent.insertAdjacentHTML('beforeend', html) }
  const css = (t) => { const st = document.createElement('style'); st.textContent = t; document.head.appendChild(st) }
  const star = (c) => `data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24'><path d='M6 1.2 L7 5 L10.8 6 L7 7 L6 10.8 L5 7 L1.2 6 L5 5Z' fill='${c}'/><circle cx='18' cy='18' r='1.3' fill='${c}'/></svg>`
  const SPARK = `data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='60' height='60'><g fill='white'><path d='M8 3 L9 7 L13 8 L9 9 L8 13 L7 9 L3 8 L7 7Z'/><path d='M41 30 L41.6 32.4 L44 33 L41.6 33.6 L41 36 L40.4 33.6 L38 33 L40.4 32.4Z'/><circle cx='27' cy='14' r='.8'/><circle cx='52' cy='8' r='.6'/><circle cx='18' cy='47' r='.9'/><circle cx='50' cy='52' r='.7'/><circle cx='32' cy='50' r='.5'/></g></svg>`
  const RAINBOW = 'linear-gradient(115deg, transparent 12%, rgba(255,110,190,.55) 26%, rgba(110,220,255,.55) 36%, rgba(255,240,120,.55) 46%, rgba(140,255,170,.5) 55%, transparent 68%), linear-gradient(115deg, transparent 58%, rgba(255,180,120,.45) 72%, rgba(200,150,255,.45) 80%, transparent 92%)'
  css(`.fx{position:absolute;pointer-events:none}`)
  if (fx === 'holo') {            // holo rare: the art window is foil, the rest stays matte
    add(art, `<div class="fx" style="inset:0;background:${RAINBOW};mix-blend-mode:color-dodge;opacity:.5"></div>
      <div class="fx" style="inset:0;background:url(&quot;${SPARK}&quot;) 0 0/22pt;mix-blend-mode:screen;opacity:.7"></div>`)
  }
  if (fx === 'reverse') {         // reverse holo: everything but the window is foil
    add(pan, `<div class="fx" style="inset:0;background:${RAINBOW};mix-blend-mode:soft-light;opacity:.7"></div>
      <div class="fx" style="inset:0;background:url(&quot;${SPARK}&quot;) 0 0/26pt;mix-blend-mode:screen;opacity:.3"></div>`)
    css(`.art{box-shadow:0 0 0 .8pt #fff3e3, 0 2pt 6pt rgba(60,20,0,.4)}`)
  }
  if (fx === 'etched') {          // textured foil: an embossed star-and-sugar lattice across the panel, foil showing through it
    const m = star('black')
    add(pan, `<div class="fx" style="inset:0;background:linear-gradient(135deg,#fff3d6,#ffc98e 30%,#fff 48%,#ffb46a 66%,#fff1d8);-webkit-mask:url(&quot;${m}&quot;) 0 0/9pt;mask:url(&quot;${m}&quot;) 0 0/9pt;opacity:.28;mix-blend-mode:screen"></div>
      <div class="fx" style="inset:0;background:url(&quot;${star('rgba(60,20,0,.55)')}&quot;) .35pt .35pt/9pt;mix-blend-mode:multiply;opacity:.2"></div>`)
    css(`.art{box-shadow:0 0 0 .9pt #ffe7c7}`)
  }
  if (fx === 'extended') {        // extended art: the window runs to the panel's edges
    img.src = A + 'win/logo-C-wide.png'
    css(`.art{left:-1pt!important;right:-1pt!important;top:36pt!important;height:98pt!important;border-radius:0!important}.art .edge{display:none}`)
  }
  if (fx === 'popout' || fx === 'serial') {   // frame break: the character steps out of the window
    img.src = A + 'win/logo-bg-C.png'
    const top = card.querySelector('.f-top > div'), title = top.querySelector('.f-animal').textContent, sub = top.querySelector('.f-dates').textContent
    top.style.visibility = 'hidden'
    add(trim, `<div class="fx" style="left:8pt;right:8pt;top:0;height:132.5pt;overflow:hidden"><img src="${A}art/mascot.png" style="position:absolute;left:12pt;top:13pt;width:140pt;filter:drop-shadow(0 0 .9pt #fff3e3) drop-shadow(0 0 .9pt #fff3e3) drop-shadow(0 3pt 3pt rgba(60,20,0,.45))"></div>
      <div class="fx" style="left:14pt;right:14pt;top:110pt;text-align:center"><div class="f-animal" style="font-size:12.5pt">${title}</div><div class="f-dates" style="margin-top:1.6pt">${sub}</div></div>`)
    css(`.vbadge{position:relative;z-index:3}.art{box-shadow:0 0 0 .9pt #fff1e0}`)
    if (fx === 'serial') {         // serialized: a one-of-one, numbered in foil
      add(art, `<div class="fx" style="inset:0;background:${RAINBOW};mix-blend-mode:color-dodge;opacity:.55"></div>`)
      add(trim, `<div class="fx" style="right:17pt;top:113pt;width:24pt;height:16pt;border-radius:4pt;background:linear-gradient(125deg,#a8742a,#f7dc8f 30%,#b98531 52%,#ffefb5 72%,#a8742a);box-shadow:0 1pt 2pt rgba(60,20,0,.5);display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:var(--mono);color:#3a2208">
        <b style="font-size:6.6pt;line-height:1;letter-spacing:.04em">1/1</b><span style="font-size:2.6pt;letter-spacing:.2em;margin-top:1pt">PILOT</span></div>`)
      const ser = card.querySelector('.serial'); ser.innerHTML = '<b style="font-weight:700;letter-spacing:.12em">1/1</b> · № 001/001'
    }
  }
  if (fx === 'fullart') {         // full art: the picture is the whole card, text sits on it
    pan.style.background = `url(${A}win/logo-full.png) center/cover, #e0782e`
    add(pan, `<div class="fx" style="left:0;right:0;bottom:0;height:50%;background:linear-gradient(180deg,transparent,rgba(70,22,4,.7) 22%,rgba(50,14,2,.88))"></div>`)
    art.style.background = 'transparent'; img.style.display = 'none'; art.querySelector('.edge')?.remove()
    add(trim, `<img class="fx" src="${A}art/logo.png" style="left:38pt;top:31pt;width:104pt;filter:drop-shadow(0 0 1pt #fff3e3) drop-shadow(0 0 1pt #fff3e3) drop-shadow(0 0 .6pt #fff3e3) drop-shadow(0 3pt 4pt rgba(60,20,0,.45))">`)
  }
  if (fx === 'gold') {            // gold: the whole card in one metal, the logo stamped
    img.src = A + 'win/logo-SR.png'
    const G = 'linear-gradient(125deg,#9c6a24,#e9c77a 18%,#fff0c0 30%,#c7984a 44%,#8a5e1c 58%,#e3bd68 72%,#fff2c8 84%,#a8742a)'
    card.querySelector('.pearl').style.background = G
    pan.style.background = 'linear-gradient(160deg,#f3d88e,#d8a94e 35%,#f7e3a6 55%,#c1903f 80%,#e8c574)'
    add(pan, `<div class="fx" style="inset:0;background:url(&quot;${SPARK}&quot;) 0 0/26pt;mix-blend-mode:screen;opacity:.6"></div>`)
    css(`.card.front{--ink:#3a2208!important;--ink-2:#5a3a12!important;--label-1:#2e1a06;--align:#6a4410}
      .f-dates{color:#5a3a12!important}.ppanel-edge{background:#7a5418!important}.chip{background:rgba(255,240,200,.35)!important;border-color:#6a4410!important}
      .read .lab{filter:brightness(.55) saturate(1.4)}.dot{filter:brightness(.55) saturate(1.4)}.art{box-shadow:0 0 0 .9pt #7a5418}.rule{background:linear-gradient(90deg,#6a4410,transparent)!important}`)
  }
  if (fx === 'promo') {           // event promo: a foil stamp on the art, like a launch-night stamp
    add(art, `<div class="fx" style="left:7pt;top:6pt;width:32pt;height:32pt;border-radius:50%;background:radial-gradient(circle,#fff6e4 0 55%,transparent 56%),conic-gradient(#a8742a,#f7dc8f,#b98531,#ffefb5,#a8742a);transform:rotate(-12deg);display:grid;place-items:center;box-shadow:0 1pt 2pt rgba(60,20,0,.35)">
      <div style="text-align:center;font-family:var(--mono);color:#7a3a10;line-height:1.15"><div style="font-size:3pt;letter-spacing:.18em">OPENING</div><div style="font-family:var(--serif);font-style:italic;font-size:7.4pt;letter-spacing:0">Night</div><div style="font-size:3pt;letter-spacing:.18em">2026</div></div></div>`)
  }
}

// ---- card-game body (?rules): a type line and a rules box in place of the sign reads, like the Sanman Studios event cards ----
const RULES = {
  place: { type: 'Venue — Date Spot', text: '<b>Your table is ready.</b> Play at <b>Petit Beignets &amp; Tapioca</b>, 22490 Hwy 249, any day 11AM–8PM. When this card enters, order for each other.',
    flavor: '“Powdered sugar is a love language.”', stat: 'ATK 11AM / DEF 8PM' },
  sugar: { type: 'Special Move — Instant', text: '<b>Play any time at the table.</b> Dust everyone within reach. Every player who laughs draws a beignet.',
    flavor: '“Haha, special move.” — the owner', stat: 'SUGAR ∞ / DIGNITY 0' },
  beignet: { type: 'Treat — Fusion', text: '<b>Hot, three to a plate.</b>', fuse: ['matcha', 'Matcha', 'Find its holder. Together, claim something sweet at the counter.'], stat: 'HOT 3 / SWEET 3' },
  matcha: { type: 'Drink — Fusion', text: '<b>Calm on top, strong underneath.</b>', fuse: ['beignet', 'Beignets', 'Find its holder. Together, claim something sweet at the counter.'], stat: 'CALM 3 / STRONG 3' },
  tapioca: { type: 'Item — Two Straws', text: '<b>Equip to one cup.</b> Both players drink at once. Reach the pearls together and you are Aligned.',
    flavor: '“Boba worth the detour.”', stat: 'PEARLS 12 / STRAWS 2' },
  coffee: { type: 'Ritual — After Dark', text: '<b>Play after 6PM.</b> Slow drip: skip your next turn to keep talking. The right one waits.',
    flavor: '“Strong, slow and sweet at the bottom.”', stat: 'DRIP 1 / KICK 3' },
  banhmi: { type: 'Item — Two Cultures', text: '<b>When this card enters, split it in half.</b> Each half counts as a whole.',
    flavor: '“Bánh mì done right.”', stat: 'CRUNCH 3 / CILANTRO ?' },
}
function applyRules(item, v) {
  const r = RULES[item] || RULES.place, A = '../venues/petit-beignets/', card = document.querySelector('.card.front'), trim = card.querySelector('.trim')
  for (const sel of ['.badges', '.general', '.rule', '.reads']) card.querySelector(sel)?.remove()
  const st = document.createElement('style'); st.textContent = `
    .vtype{position:absolute;left:14pt;right:14pt;top:137pt;height:13pt;border-radius:3.5pt;display:flex;align-items:center;justify-content:space-between;padding:0 3pt 0 6pt;
      background:linear-gradient(180deg,rgba(255,236,214,.16),rgba(60,18,4,.28));box-shadow:inset 0 0 0 .55pt rgba(255,226,196,.55);font-family:var(--serif);font-size:7.6pt;color:#fff1e0}
    .vtype .coin{width:9.5pt;height:9.5pt;border-radius:50%;display:grid;place-items:center;font-family:var(--mono);font-size:4.4pt;font-weight:700;color:#4a2a06;
      background:radial-gradient(circle at 35% 30%,#fff6d0,#f2c75c 45%,#b98531);box-shadow:0 .4pt 1pt rgba(40,10,0,.5)}
    .vrules{position:absolute;left:14pt;right:14pt;top:153.5pt;height:77pt;border-radius:4pt;padding:5.6pt 7pt 5pt;display:flex;flex-direction:column;
      background:linear-gradient(170deg,#fffaf0,#f7e8d2);box-shadow:inset 0 0 0 .5pt rgba(120,60,20,.35),0 1pt 3pt rgba(40,10,0,.3);color:#2a1206;font-family:var(--serif)}
    .vrules .tx{font-size:7.1pt;line-height:1.22}
    .vrules .hr{height:.5pt;background:rgba(120,60,20,.25);margin:4pt 0 3.4pt}
    .vrules .fl{font-style:italic;font-size:6.6pt;line-height:1.2;color:#6a4632}
    .vrules .stat{margin-top:auto;text-align:right;font-weight:700;font-size:6.6pt;letter-spacing:.02em}
    .vrules .fuse{display:flex;gap:5pt;align-items:center}
    .vrules .fuse img{width:24pt;height:24pt;border-radius:3pt;object-fit:cover;box-shadow:0 0 0 .7pt #b98531}
    .vrules .fuse small{display:block;font-family:var(--mono);font-size:3.8pt;letter-spacing:.2em;color:#a0701e}
    .vrules .fuse b{display:block;font-size:8.2pt;line-height:1.1}
    .vrules .fuse i{display:block;font-size:6.2pt;line-height:1.15;color:#6a4632}`
  if (new URLSearchParams(location.search).get('vfx') === 'gold') st.textContent += `.vtype{color:#3a2208;background:linear-gradient(180deg,rgba(255,248,220,.5),rgba(150,100,30,.25));box-shadow:inset 0 0 0 .55pt #7a5418}`
  document.head.appendChild(st)
  const fuse = r.fuse ? `<div class="hr"></div><div class="fuse"><img src="${A}win/logo-${r.fuse[0]}.png"><div><small>FUSE WITH</small><b>${r.fuse[1]}</b><i>${r.fuse[2]}</i></div></div>` : ''
  trim.insertAdjacentHTML('beforeend', `<div class="vtype"><span>${r.type}</span><span class="coin">2</span></div>
    <div class="vrules"><div class="tx">${r.text}</div>${r.flavor ? `<div class="hr"></div><div class="fl">${r.flavor}</div>` : ''}${fuse}<div class="stat">${r.stat}</div></div>`)
}
