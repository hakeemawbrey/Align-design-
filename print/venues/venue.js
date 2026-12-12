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
  })
})()
