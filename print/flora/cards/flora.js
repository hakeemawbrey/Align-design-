// Flora set: each sign as its plant. Loaded by houston-cards/cards.html after pantheon.js.
// Load a card with cards.html?view=card&side=front&sign=aries&plant=thistle&rarity=GR&n=7&artimg=../flora/cards/art/thistle-GR.png
// Same voice as the app and Pantheon: plain words, second person. Same three reads (SPARK, CLASH, ALIGN),
// and the same align signs as the base set. Culpeper's line and the Victorian meaning go on the backs.
window.FLORA_EDITION = { code: 'HOUSTON · FLORA', run: 50 }

window.FLORA = {
  thistle: { sign: 'aries', title: 'Thistle', latin: 'Carduus benedictus', common: 'Blessed thistle',
    general: 'Armour outside, a purple crown on top. You never back down.',
    pull: 'Someone brave enough to get close. You open up for anyone who doesn’t flinch.',
    push: 'The spikes go up before anyone swings. Not every hand is reaching to pick you.',
    align: 'Leo, Sagittarius, Gemini. People bold enough to grow right beside you.',
    ruler: 'Mars', culpeper: 'It is an herb of Mars, and under the sign of Aries.', culpeperRef: 'Culpeper, Complete Herbal, 1652',
    victorian: 'Austerity', weSay: 'Unbreakable', sow: 'Mar 21 – Apr 19', sun: 'Full sun', soil: 'Dry, stony, unbothered',
    height: '2 – 5 ft', companions: 'Leo · Sag. · Gemini', scent: 'Honey and hay' },
  // the event card: a plant of the host city, the 13th card of the Houston run
  magnolia: { sign: 'taurus', title: 'Magnolia', latin: 'Magnolia grandiflora', common: 'Southern magnolia', event: true,
    name: 'Houston', mode: 'Event edition', dates: 'The Magnolia City',
    general: 'Big, warm and in no hurry. You make the whole street smell like summer.',
    pull: 'A slow night that turns into an early morning. Someone who stays for the second drink.',
    push: 'You open all the way or not at all. Let people see the bud stage too.',
    align: 'Every sign at the table tonight. You met them here.' },
}

;(() => {
  const q = new URLSearchParams(location.search)
  const p = window.FLORA[q.get('plant')]
  if (!p) return
  const s = SIGNS.find((x) => x.id === p.sign)
  Object.assign(s, { animal: p.title, general: p.general, pull: p.pull, push: p.push, align: p.align })
  if (p.event) Object.assign(s, { name: p.name, mode: p.mode, dates: p.dates })
  Object.assign(EDITION, FLORA_EDITION)
  if (p.event) EDITION.code = 'HOUSTON · FLORA · EVENT'
})()

window.FLORA_CSS = `
  .fl-label { position:absolute; left:12pt; right:12pt; bottom:11pt; border:0.6pt solid #3b2a14; background:#f6efdd; padding:5pt 6pt 5pt; color:#2b1d0c; font-family:var(--mono); font-size:4.3pt; letter-spacing:0.06em; line-height:1.55; }
  .fl-label .h { display:flex; justify-content:space-between; border-bottom:0.5pt solid #3b2a14; padding-bottom:2.4pt; margin-bottom:2.6pt; font-weight:700; letter-spacing:0.18em; font-size:4.4pt; }
  .fl-label .nm { font-family:var(--serif); font-style:italic; font-size:9pt; letter-spacing:0; line-height:1.05; margin:0 0 1.6pt; }
  .fl-label .nm span { font-style:normal; font-size:6.2pt; color:#5b4527; }
  .fl-label .row { display:flex; gap:4pt; } .fl-label .row b { font-weight:700; min-width:24pt; display:inline-block; }
  .fl-label .ln { flex:1; border-bottom:0.45pt solid #6b5634; height:5.2pt; }
  .fl-sheet { position:absolute; inset:0; background:
      radial-gradient(120% 90% at 30% 20%, #fbf6ea 0%, #efe4cb 60%, #e2d3b2 100%); }
  .fl-specimen { position:absolute; left:20pt; right:20pt; top:16pt; height:146pt; background-size:contain; background-repeat:no-repeat; background-position:center; mix-blend-mode:multiply; opacity:0.92; filter:sepia(0.55) contrast(1.05); }
  .fl-tape { position:absolute; width:22pt; height:7pt; background:rgba(255,250,235,0.75); box-shadow:0 0 0 0.4pt rgba(120,100,60,0.25); }
  .fl-stamp { position:absolute; right:16pt; top:18pt; width:34pt; height:34pt; border-radius:50%; border:0.8pt solid rgba(120,40,90,0.65); color:rgba(120,40,90,0.75); font-family:var(--mono); font-size:3.4pt; letter-spacing:0.14em; display:grid; place-items:center; text-align:center; transform:rotate(-12deg); line-height:1.4; }
  .fl-qr { position:absolute; left:14pt; top:18pt; width:26pt; height:26pt; padding:1.6pt; background:#fff; border-radius:1.5pt; box-shadow:0 0 0 0.4pt rgba(60,40,20,0.4); }
  .fl-qr img { width:100%; height:100%; display:block; }

  .sp { position:absolute; inset:0; background:#efe2c2; }
  .sp-in { position:absolute; inset:8pt; border:0.9pt solid #6b2a17; border-radius:3pt; outline:0.45pt solid #6b2a17; outline-offset:-2.6pt; }
  .sp-co { position:absolute; left:0; right:0; top:15pt; text-align:center; font-family:var(--mono); font-weight:700; font-size:4.6pt; letter-spacing:0.34em; color:#6b2a17; }
  .sp-nm { position:absolute; left:0; right:0; top:24pt; text-align:center; font-family:var(--serif); font-size:23pt; line-height:1; letter-spacing:0.06em; color:#3a160b; text-transform:uppercase; }
  .sp-lat { position:absolute; left:0; right:0; top:48pt; text-align:center; font-family:var(--serif); font-style:italic; font-size:7.4pt; color:#6b2a17; }
  .sp-art { position:absolute; left:24pt; right:24pt; top:59pt; height:62pt; border:0.6pt solid #6b2a17; border-radius:2pt; overflow:hidden; background:#f7eed8; }
  .sp-art img { width:100%; height:100%; object-fit:cover; display:block; }
  .sp-grid { position:absolute; left:20pt; right:20pt; top:127pt; display:grid; grid-template-columns:1fr 1fr; gap:2.6pt 8pt; font-family:var(--mono); font-size:4pt; letter-spacing:0.08em; color:#3a160b; }
  .sp-grid b { display:block; font-size:3.7pt; letter-spacing:0.22em; color:#8a3a20; }
  .sp-q { position:absolute; left:18pt; right:18pt; top:174pt; text-align:center; font-family:var(--serif); font-style:italic; font-size:7pt; line-height:1.2; color:#3a160b; }
  .sp-q small { display:block; font-style:normal; font-family:var(--mono); font-size:3.6pt; letter-spacing:0.18em; color:#8a3a20; margin-top:2pt; }
  .sp-grow { position:absolute; left:20pt; right:20pt; top:206pt; display:flex; justify-content:space-between; align-items:center; font-family:var(--mono); font-size:3.5pt; letter-spacing:0.14em; color:#6b2a17; }
  .sp-grow i { display:inline-block; width:6pt; height:6pt; border:0.6pt solid #6b2a17; border-radius:50%; margin-right:1.6pt; vertical-align:-1.6pt; }
  .sp-grow i.on { background:#6b2a17; }
  .sp-foot { position:absolute; left:20pt; right:20pt; bottom:15pt; display:flex; justify-content:space-between; align-items:center; font-family:var(--mono); font-size:3.8pt; letter-spacing:0.16em; color:#6b2a17; }
  .sp-foot img { width:20pt; height:20pt; background:#fff; padding:1pt; }

  .fb-wreath { position:absolute; left:18pt; top:22pt; width:144pt; height:144pt; border-radius:50%; overflow:hidden;
      -webkit-mask-image: radial-gradient(circle, transparent 38%, #000 40%, #000 66%, transparent 70%); mask-image: radial-gradient(circle, transparent 38%, #000 40%, #000 66%, transparent 70%); }
  .fb-wreath i { position:absolute; inset:0; background: linear-gradient(120deg,#a87b26,#e2b450 16%,#fff0bd 28%,#e8bd5a 40%,#b5862e 52%,#f6d784 66%,#fff7d6 75%,#d09e3c 88%,#a87b26); }
  .fb-name { left:0; right:0; top:172pt; text-align:center; font-family:var(--serif); font-style:italic; font-size:24pt; line-height:1; color:#f4ecdf; }
  .fb-set { left:0; right:0; top:199pt; text-align:center; font-family:var(--mono); font-size:4.6pt; letter-spacing:0.42em; text-transform:uppercase; color:rgba(240,226,190,0.75); }

  .pairmark { position:absolute; top:118pt; width:18pt; height:18pt; border-radius:50%; z-index:5;
      background: radial-gradient(circle at 35% 30%, #fff7d6, #e2b450 45%, #8a5a14 100%); box-shadow:0 0 0 0.6pt rgba(60,30,0,0.5), 0 0 6pt rgba(255,200,120,0.5);
      display:grid; place-items:center; font-family:var(--glyph); font-size:10pt; color:#4a2e06; }
  .pairmark.r { right:-9pt; } .pairmark.l { left:-9pt; }
  html:has(.clear), body:has(.clear) { background: transparent !important; }
  .clear .ppanel { background: rgba(255,255,255,0.06) !important; backdrop-filter:none; box-shadow: inset 0 0 0 0.6pt rgba(255,255,255,0.55) !important; }
  .clear .pearl { background: linear-gradient(125deg, rgba(220,210,255,0.16), rgba(255,255,255,0.04) 40%, rgba(210,200,240,0.14) 70%, rgba(255,240,255,0.08)) !important; }
  .clear .art { background: transparent !important; }
  .card.clear { background: transparent !important; }
  .clear .ppanel-edge { background: linear-gradient(125deg, rgba(255,255,255,0.5), rgba(255,255,255,0.15) 50%, rgba(255,255,255,0.45)) !important; }
`

window.FLORA_BACKS = {
  // the set back: the Align mark inside a gold foil wreath made from the thistle engraving
  flora: () => el(`
  <div class="card back">
    <div class="pearl" style="background:${PEARL}"></div>
    <div class="ppanel-edge"></div>
    <div class="ppanel" style="background:
      radial-gradient(52% 36% at 50% 40%, rgba(200,150,80,0.35) 0%, rgba(200,150,80,0) 100%),
      radial-gradient(120% 90% at 50% 45%, #1f3a2c 0%, #142a20 55%, #0a1711 100%)">
      <div class="pb-rays" style="opacity:0.6"></div>
    </div>
    <div class="trim">
      <img class="abs" src="../flora/cards/art/wreath.png" alt="" style="left:18pt; top:12pt; width:144pt; height:144pt">
      <div class="abs pb-sol" style="left:56pt; top:50pt; width:68pt; height:68pt">${seedOfLife(true)}</div>
      <div class="abs fb-name">Align</div>
      <div class="abs fb-set">Flora · Houston</div>
      <div class="abs pb-qr" style="top:209pt; width:30pt; height:30pt; left:75pt"><img src="qr-htx.svg" alt=""></div>
    </div>
  </div>`),

  // a vintage seed packet: sowing dates are the sign's dates, companions are the signs you align with
  seed: () => {
    const p = FLORA[Q.get('plant') || 'thistle']
    return el(`
  <div class="card back">
    <div class="sp"></div>
    <div class="trim">
      <div class="sp-in"></div>
      <div class="sp-co">ALIGN SEED CO. · HOUSTON</div>
      <div class="sp-nm">${p.title}</div>
      <div class="sp-lat">${p.latin} · ${p.common}</div>
      <div class="sp-art"><img src="${Q.get('packetart') || '../flora/cards/crops/c-grasset-thistle.jpg'}" alt=""></div>
      <div class="sp-grid">
        <div><b>SOW</b>${p.sow}</div><div><b>RULED BY</b>${p.ruler} · <i style="font-family:var(--glyph); font-style:normal">♈</i> Aries</div>
        <div><b>SUN</b>${p.sun}</div><div><b>SOIL</b>${p.soil}</div>
        <div><b>HEIGHT</b>${p.height}</div><div><b>COMPANIONS</b>${p.companions}</div>
      </div>
      <div class="sp-q">“${p.culpeper}”<small>${p.culpeperRef.toUpperCase()}</small>
        <span style="display:block; margin-top:3pt; font-size:6.4pt">The Victorians said: <i>${p.victorian}</i>. We say: <b style="font-style:normal">${p.weSay}</b>.</span></div>
      <div class="sp-grow"><span><i class="on"></i>SEED</span><span><i></i>BUD</span><span><i></i>BLOOM</span><span><i></i>SEED HEAD</span><span><i></i>PRESSED</span></div>
      <div class="sp-foot"><span>SCAN TO GROW<br>COMEALIGN.COM</span><span>NET WT. ONE CARD</span><img src="qr-htx.svg" alt=""></div>
    </div>
  </div>`)
  },

  // a herbarium sheet: the card as a dated find. Collector = whoever got the card, locality = the event
  herbarium: () => {
    const p = FLORA[Q.get('plant') || 'thistle']
    const n = Q.has('n') ? String(Q.get('n')).padStart(2, '0') : '__'
    return el(`
  <div class="card back">
    <div class="fl-sheet"></div>
    <div class="trim">
      <div class="fl-specimen" style="background-image:url(${Q.get('specimen') || '../flora/cards/crops/alt-wellcome-thistle.jpg'})"></div>
      <div class="fl-tape" style="left:62pt; top:94pt; transform:rotate(-24deg)"></div>
      <div class="fl-tape" style="left:98pt; top:132pt; transform:rotate(18deg)"></div>
      <div class="fl-qr"><img src="qr-htx.svg" alt=""></div>
      <div class="fl-stamp">ALIGN<br>FLORA<br>HOUSTON</div>
      <div class="fl-label">
        <div class="h"><span>HERBARIUM ALIGNENSE</span><span>No. ${n} / ${EDITION.run}</span></div>
        <div class="nm">${p.latin} <span>${p.common} · <i style="font-family:var(--glyph); font-style:normal">♈</i> ${p.sign.toUpperCase()}</span></div>
        <div class="row"><span><b>LOCALITY</b>Houston, Texas · 29.76°N 95.37°W</span></div>
        <div class="row"><b>HABITAT</b><span class="ln"></span></div>
        <div class="row"><b>COLL.</b><span class="ln"></span><b style="min-width:12pt">DATE</b><span class="ln" style="flex:0.6"></span></div>
        <div class="row"><span><b>DET.</b>Align · ruled by ${p.ruler} (Culpeper 1652)</span></div>
      </div>
    </div>
  </div>`)
  },
}

// small additions to a rendered front: a pair seal on the inside edge (?pair=l|r), a clear-plastic look (?clear=1)
window.FLORA_FRONT = (card) => {
  const q = new URLSearchParams(location.search)
  if (!document.getElementById('flora-css')) document.head.appendChild(Object.assign(document.createElement('style'), { id: 'flora-css', textContent: FLORA_CSS }))
  if (q.get('pair')) card.querySelector('.trim').insertAdjacentHTML('beforeend', `<div class="pairmark ${q.get('pair')}">♂</div>`)
  if (q.has('clear')) card.classList.add('clear')
  return card
}
