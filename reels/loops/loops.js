// Open/closed loop checker for short-video scripts.
// A loop opens when the script makes the viewer want something (a question, a tease, a promised list)
// and closes when it pays that off. Retention drops wherever no loop is open.
// Plain script: works as <script src="loops.js"> (sets globalThis.LoopCheck) and from Node via import().
;(function (G) {
  'use strict'

  const NUM = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10 }
  const ORD = { first: 1, second: 2, third: 3, fourth: 4, fifth: 5, sixth: 6, seventh: 7, eighth: 8, ninth: 9, tenth: 10 }
  const NOUNS = 'signs|things|reasons|ways|mistakes|steps|tips|rules|habits|questions|secrets|types|red flags|green flags|lessons|truths|facts|hacks|tricks|words|apps|places|ideas|stages|traits|myths'
  const STOP = new Set(('the a an and or but so to of in on at for with from by is are was were be been being it its this that these those ' +
    'you your youre i im me my we our they them their he she his her what why how when where who which do does did dont not no ' +
    'just really very can could would should will wont have has had about into than then there here thats its it\'s if as ' +
    'all any some more most get got make one thing things like know want need going gonna').split(' '))

  // [pattern, kind, label]. Kinds: tease (closes on the next payoff line), question, list, cliff, delay.
  const OPENERS = [
    [/\b(stay|stick around|watch|wait) (till|until|to) the end\b|\bby the end( of this)?\b/i, 'delay', 'promises a payoff at the end'],
    [/\b(i'?ll|i will|i'?m (gonna|going to)|let me) (tell|show|explain|reveal|get to|break down)\b/i, 'delay', 'promises to show you later'],
    [/\b(in a (sec|second|minute|moment|bit)|but first|before (i|we) (tell|show|get))\b/i, 'delay', 'puts the answer on hold'],
    [/\bhere'?s (the|what|why|how)\b|\bthis is (what|why|how)\b|\bheres (the|what|why|how)\b/i, 'tease', 'sets up a reveal'],
    [/\b(nobody|no one|most people|99% of people|people) (asks?|tells?|knows?|realizes?|talks? about|gets? (this|it) wrong|miss(es)?|notices?)\b/i, 'tease', 'hints at something hidden'],
    [/\b(the (one|biggest|real|only|weird|crazy|hidden|secret) (secret|mistake|reason|thing|trick|problem|part|sign))\b/i, 'tease', 'names a mystery'],
    [/\b(you won'?t believe|guess what|can you guess|what happened next|and then\b.*\bhappened|plot twist|the twist)\b/i, 'tease', 'teases what happens next'],
    [/\b(that'?s not even the|and it gets (stranger|weirder|worse|better|wilder)|it'?s not (even )?close|not even close|(nobody|no one) wants to hear|the (strange|weird|wild|crazy|scary|sad) part)\b/i, 'tease', 'holds back something bigger'],
    [/^(but|except|only)\b(?! here'?s)/i, 'tease', 'adds a twist'],
    [/\b(secret|catch|twist|problem|truth) is\s*[:…]?\s*$/i, 'tease', 'stops right before the answer'],
  ]
  const CLOSERS = /\b(the answer|turns out|it turns out|here'?s why|that'?s why|that'?s the|the reason (is|was|why)|because|so that'?s|now you know|which (means|is why)|the (secret|trick|truth|catch|twist|problem) (is|was)|spoiler|here it is|remember (when|how) i said|like i (said|promised)|as promised|it was|it'?s (actually|simple|because)|the real reason|that'?s how)\b/i
  // statements that leave something unexplained: "My brother went missing for two days."
  const IMPLIED = /\b(missing|disappeared|vanished|found (his|her|my|their|a|an|the)|quit|got fired|fired me|lost (my|his|her|everything)|crashed|one-way|married|divorced|banned|arrested|caught|didn'?t know|hadn'?t|wasn'?t supposed|weird|strange|stranger|suddenly|mystery|envelope|without telling|in my name|police|voicemail|\$\d[\d,.]*k?|\d+ (million|thousand)|for (two|three|\d+) (days|weeks|months|years)|no idea|not knowing|something (strange|weird|unexpected|changes|shifts)|the (best|worst|hard|strange) part|the (one|last) (question|thing|part|card)|makes you (nervous|wonder|pause)|stops you|disappears|gone for good|a hard one|then delete|read it twice|probably wasn'?t|it'?s not (your|the|a) \w+'?s? (mistake|fault)|only (a|half|part) (third|of)|never once|(has|have|had) never|scariest|strangest|weirdest|least \w+|longest|slowest|worst|more \w+ (in|than)|longer than|(spins?|moved?|moves|going) backward|aren'?t even close|thirteenth)\b/i
  const CTA = /\b(comment|let me know|tell me|which one are you|what would you do|drop (a|your)|follow|save this|share this|send this|tag (a|someone|your)|link in bio)\b/i
  const SERIES = /\b(part (2|two|ii)|next video|next part|follow (for|to see) (part|the rest|what)|to be continued)\b/i

  const plain = (s) => String(s || '').replace(/\*/g, '').replace(/\s*\|\s*/g, ' ').replace(/\s+/g, ' ').trim()
  const words = (s) => plain(s).split(' ').filter((w) => /[a-z0-9]/i.test(w))
  const stem = (w) => w.replace(/(ing|ed|es|s)$/, '')
  const keys = (s) => new Set(words(s).map((w) => w.toLowerCase().replace(/[^a-z0-9']/g, '')).filter((w) => w.length > 3 && !STOP.has(w)).map(stem))
  const numOf = (t) => (/^\d+$/.test(t) ? +t : NUM[t.toLowerCase()] || ORD[t.toLowerCase()] || 0)

  // Split a script into spoken lines. Lines may carry markers: [open], [open: name], [close], [close: name].
  function split(text) {
    let raw = String(text || '').replace(/\r/g, '').split('\n').map((l) => l.trim()).filter(Boolean)
    if (raw.length <= 2) {
      // one paragraph: break into sentences, keeping markers with their sentence
      raw = raw.join(' ').match(/[^.!?…]+(?:[.!?…]+["”’)]*|$)(\s*\[[^\]]*\])*/g)?.map((s) => s.trim()).filter(Boolean) || []
    }
    return raw.map((l) => {
      const marks = []
      const text = l.replace(/\[\s*(open|close|closes?|opens?)\s*(?::\s*([^\]]*))?\]/gi, (_, k, name) => {
        marks.push({ k: k.toLowerCase().startsWith('o') ? 'open' : 'close', name: (name || '').trim().toLowerCase() })
        return ''
      })
        .replace(/^\s*\(?\d{1,2}:\d{2}(?:\s*[-–]\s*\d{1,2}:\d{2})?\)?\s*/, '')
        .replace(/^\s*(?:[A-Z][A-Z0-9 ]{1,14}|(?:[Hh]ook|[Ii]ntro|[Oo]utro|CTA|[Bb]ody|VO|[Nn]arrator|[Ss]cene \d+|[Bb]eat \d+))\s*:\s*/, '') // drop timestamps and "HOOK:" labels
        .trim()
      return { text, marks }
    }).filter((l) => l.text || l.marks.length)
  }

  function listItem(text) {
    const t = plain(text)
    let m = t.match(new RegExp('\\b(?:sign|thing|reason|way|mistake|step|tip|rule|habit|number|no\\.?|#|lesson|myth|trait|stage|type)\\s*(\\d+|' + Object.keys(NUM).join('|') + ')\\b', 'i'))
    if (m) return numOf(m[1])
    m = t.match(new RegExp('\\b(' + Object.keys(ORD).join('|') + ')\\b(?!\\s+(?:time|date|impression|thing i))', 'i'))
    if (m) return numOf(m[1])
    m = t.match(/^\s*(\d+)[.)]\s/)
    if (m) return +m[1]
    if (/\b(the last one|last but not least|and finally|finally,|the final one)\b/i.test(t)) return 'last'
    return 0
  }

  function analyze(text, opt = {}) {
    const wpm = opt.wpm || 160
    const maxGap = opt.maxGap ?? 5
    const auto = opt.auto !== false
    const L = split(text)
    let t = 0
    const lines = L.map((l, i) => {
      const n = words(l.text).length
      const d = Math.max(0.8, (n / wpm) * 60 + (/[.!?…]$/.test(l.text) ? 0.25 : 0))
      const line = { i, text: l.text, marks: l.marks, words: n, t0: t, t1: t + d }
      t += d
      return line
    })
    const total = t
    const loops = []
    const at = (i) => lines[i]

    if (opt.loops) for (const l of opt.loops) if (l.open < lines.length) loops.push({ ...l, close: l.close != null && l.close < lines.length ? l.close : null })
    // explicit markers
    const stack = []
    if (!opt.loops) for (const ln of lines) for (const mk of ln.marks) {
      if (mk.k === 'open') { const lp = { kind: 'marked', open: ln.i, close: null, why: mk.name ? `marked "${mk.name}"` : 'marked open', name: mk.name }; loops.push(lp); stack.push(lp) }
      else {
        let k = -1
        for (let s = stack.length - 1; s >= 0; s--) if (!mk.name || stack[s].name === mk.name) { k = s; break }
        if (k >= 0) { stack[k].close = ln.i; stack[k].closeWhy = 'marked close'; stack.splice(k, 1) }
      }
    }

    if (auto && !opt.loops) {
      for (const ln of lines) {
        if (ln.marks.length) continue
        const s = plain(ln.text)
        const late = ln.t0 >= total * 0.8 || ln.i === lines.length - 1
        if (late && SERIES.test(s)) { loops.push({ kind: 'series', open: ln.i, close: null, why: 'leaves a loop open for the next video' }); continue }
        const lm = s.match(new RegExp('\\b(\\d+|' + Object.keys(NUM).join('|') + ')\\s+(?:\\w+\\s+){0,2}(' + NOUNS + ')\\b', 'i'))
        if (lm && numOf(lm[1]) > 1 && typeof listItem(s) !== 'number' || lm && numOf(lm[1]) > 1 && !listItem(s)) { loops.push({ kind: 'list', open: ln.i, close: null, n: numOf(lm[1]), why: `promises ${numOf(lm[1])} ${lm[2].toLowerCase()}` }); continue }
        if (late && CTA.test(s) && s.includes('?')) { loops.push({ kind: 'cta', open: ln.i, close: null, why: 'asks viewers to answer in the comments' }); continue }
        if (new RegExp('\\b(these|the following|this many|a few)\\s+(?:\\w+\\s+){0,2}(' + NOUNS + '|signs|people|friends|moves|lines)\\b', 'i').test(s)) { loops.push({ kind: 'tease', open: ln.i, close: null, why: 'promises a set of things', colon: true }); continue }
        if (/\?["”’)]*\s*$/.test(s)) {
          if (late && (CTA.test(s) || ln.i === lines.length - 1)) loops.push({ kind: 'cta', open: ln.i, close: null, why: 'asks viewers to answer in the comments' })
          else loops.push({ kind: 'question', open: ln.i, close: null, why: 'asks a question' })
          continue
        }
        if (/:\s*$/.test(s)) { loops.push({ kind: 'tease', open: ln.i, close: null, why: 'sets up what comes next', colon: true }); continue }
        if (/(\.\.\.|…|—|--|\bbut|\band then|\buntil)\s*["”’]?$/i.test(s)) { loops.push({ kind: 'cliff', open: ln.i, close: null, why: 'cuts off mid-thought' }); continue }
        let hit = false
        for (const [re, kind, why] of OPENERS) if (re.test(s)) { loops.push({ kind, open: ln.i, close: null, why }); hit = true; break }
        if (!hit && !late && IMPLIED.test(s) && !/^(so|that'?s|because)\b/i.test(s)) loops.push({ kind: 'implied', open: ln.i, close: null, why: 'leaves something unexplained' })
      }

      const opensAt = new Set(loops.map((l) => l.open))
      for (const lp of loops) {
        if (lp.close !== null || lp.kind === 'marked' || lp.kind === 'cta' || lp.kind === 'series') continue
        const o = at(lp.open)
        if (lp.kind === 'list') {
          const items = []
          for (let j = lp.open + 1; j < lines.length; j++) { const n = listItem(at(j).text); if (n) items.push([j, n]) }
          const countdown = items.length && items[0][1] === lp.n && lp.n > 1
          const hit = items.find(([, n]) => (countdown ? n === 1 : n === lp.n || n === 'last'))
          if (hit) {
            let j = hit[0]
            if (/:\s*$/.test(at(j).text) || at(j).words <= 4) j = Math.min(j + 1, lines.length - 1)
            lp.close = j; lp.closeWhy = countdown ? 'reaches number one' : `delivers item ${lp.n}`
          } else lp.note = items.length ? `only ${new Set(items.map((x) => x[1])).size} of ${lp.n} items found` : 'no numbered items found'
          continue
        }
        if (lp.kind === 'implied') {
          for (let j = lp.open + 1; j < lines.length; j++) if (at(j).words > 2 && !/\?\s*$/.test(at(j).text)) { lp.close = j; lp.closeWhy = 'follows up'; lp.weak = true; break }
          continue
        }
        if (lp.kind === 'cliff' || lp.kind === 'tease') {
          for (let j = lp.open + 1; j < lines.length; j++) {
            if (!opensAt.has(j) || CLOSERS.test(at(j).text)) {
              // "How each sign handles it:" followed by "Leo: …", "Virgo: …" holds until the last labelled line
              const label = /^[A-Z][\w' ]{0,18}:\s+\S/
              if (lp.colon && label.test(at(j).text)) while (j + 1 < lines.length && label.test(at(j + 1).text)) j++
              lp.close = j; lp.closeWhy = 'pays it off'; break
            }
          }
          continue
        }
        // question / delay: look for an answer cue or shared key words
        const k = keys(o.text)
        let first = null
        for (let j = lp.open + 1; j < lines.length; j++) {
          const s = plain(at(j).text)
          if (/\?\s*$/.test(s)) continue
          const shared = [...keys(s)].filter((w) => k.has(w)).length
          const cue = CLOSERS.test(s)
          if (first === null && !opensAt.has(j)) first = j
          if (lp.kind === 'delay' ? cue || shared >= 2 || j === lines.length - 1 && false : (cue && shared >= 1) || shared >= 2 || (cue && j === lp.open + 1)) {
            lp.close = j; lp.closeWhy = cue ? 'answers it' : 'returns to it'; break
          }
        }
        if (lp.close === null && lp.kind === 'question' && first !== null) { lp.close = first; lp.closeWhy = 'probably answered here'; lp.weak = true }
      }
    }

    loops.sort((a, b) => a.open - b.open || (a.close ?? 1e9) - (b.close ?? 1e9))
    loops.forEach((lp, n) => {
      lp.id = n
      lp.span = lp.close === null ? null : at(lp.close).t0 - at(lp.open).t1
    })

    // lanes, for drawing
    const laneEnd = []
    for (const lp of loops) {
      const end = lp.close ?? lines.length
      let k = laneEnd.findIndex((e) => e < lp.open)
      if (k < 0) k = laneEnd.length
      laneEnd[k] = end; lp.lane = k
    }

    // what is open while each line plays. A loop holds attention from its own line until its payoff line.
    const tracked = loops
    for (const ln of lines) ln.open = tracked.filter((l) => l.open <= ln.i && (l.close === null || l.close >= ln.i)).map((l) => l.id)
    // gaps: runs of lines where nothing is open
    const gaps = []
    let g = null
    for (const ln of lines) {
      const idle = ln.open.length === 0
      if (idle && !g) g = { from: ln.i, to: ln.i }
      else if (idle) g.to = ln.i
      if ((!idle || ln.i === lines.length - 1) && g) { gaps.push(g); g = null }
    }
    for (const gp of gaps) gp.secs = at(gp.to).t1 - at(gp.from).t0

    // checks
    const checks = []
    let chain = null
    const add = (level, title, detail, line) => checks.push({ level, title, detail, line })
    const real = loops.filter((l) => !['cta', 'series'].includes(l.kind))
    const hook = real.find((l) => at(l.open).t0 < 3)
    const fmt = (s) => s.toFixed(1) + ' s'
    if (!lines.length) return { lines, loops, gaps: [], checks: [{ level: 'warn', title: 'Paste a script to check it', detail: 'One spoken line per row works best.' }], score: 0, total: 0 }

    if (hook) add('good', 'The hook opens a loop', `Line ${hook.open + 1} ${hook.why}, so viewers have a reason to stay from the first second.`, hook.open)
    else add('bad', 'No loop in the first 3 seconds', 'The opening line gives viewers nothing to wait for. Open with a question, a promise ("3 signs…"), or a tease you pay off later.', 0)

    const main = hook && (real.filter((l) => at(l.open).t0 < 3).sort((a, b) => (b.close ?? 1e9) - (a.close ?? 1e9))[0])
    if (main && main.close !== null) {
      const p = at(main.close).t0 / total
      const next = loops.some((o) => o.id !== main.id && o.open <= main.close + 1 && o.open >= main.open && (o.close === null || o.close > main.close))
      if (p < 0.4 && next) add('good', 'The hook hands off to a new question', `It's answered at line ${main.close + 1}, but a new loop is already open, so viewers keep going.`, main.close)
      else if (p < 0.4) add('warn', 'The hook pays off early', `Its payoff lands at ${Math.round(p * 100)}% of the video (line ${main.close + 1}). Once the main question is answered, viewers have a reason to leave. Hold it until the last third.`, main.close)
      else add('good', 'The hook pays off late', `Its payoff lands at ${Math.round(p * 100)}% of the video (line ${main.close + 1}).`, main.close)
    }

    for (const lp of real.filter((l) => l.close === null)) {
      add('bad', `Line ${lp.open + 1} opens a loop that never closes`, `It ${lp.why}${lp.note ? ` (${lp.note})` : ''}, but the script never pays it off. Viewers who waited feel cheated. Answer it, or cut it.`, lp.open)
    }
    for (const lp of real.filter((l) => l.weak && l.kind === 'question')) add('warn', `Check that line ${lp.close + 1} answers line ${lp.open + 1}`, `"${plain(at(lp.open).text)}" — no clear answer was found, so the next line is assumed to answer it. If it doesn't, add one, or mark it with [open] and [close].`, lp.open)

    const ending = (gp) => gp.to === lines.length - 1 && gp.from > 0
    for (const gp of gaps) {
      if (ending(gp)) {
        if (gp.secs > 4 && gp.from > 0) add('warn', 'Long ending after the last payoff', `${fmt(gp.secs)} play after the final loop closes (line ${gp.from + 1} on). Keep the outro under 4 s, or open one last loop (a series tease, a question for the comments).`, gp.from)
        continue
      }
      if (gp.secs >= maxGap) add(gp.secs >= maxGap * 1.6 ? 'bad' : 'warn', `Nothing is open for ${fmt(gp.secs)}`, `Lines ${gp.from + 1}–${gp.to + 1} have no open question. This is where people scroll away. Open a new loop before the last one closes.`, gp.from)
    }

    // hand-offs: does a new loop open before (or as) the old one closes?
    let handoffs = 0, drops = 0
    for (const lp of real.filter((l) => l.close !== null && l.close < lines.length - 1)) {
      const still = loops.some((o) => o.id !== lp.id && o.open <= lp.close + 1 && (o.close === null || o.close > lp.close))
      if (still) handoffs++
      else if (total - at(lp.close).t1 > 4) drops++
    }
    if (handoffs) add('good', `${handoffs} loop${handoffs > 1 ? 's hand' : ' hands'} off cleanly`, 'Another loop was open when it closed, or opened right after, so attention carries straight through.', null)
    if (drops) add('warn', `${drops} payoff${drops > 1 ? 's leave' : ' leaves'} nothing open`, 'After these payoffs no other loop is running and the video keeps going. Open the next question before you answer the current one.', null)

    // the chain: every line answers something and gives viewers something new to wonder about
    const mid = lines.slice(1, -1)
    if (mid.length >= 3) {
      const both = mid.filter((ln) => real.some((l) => l.close === ln.i) && real.some((l) => l.open === ln.i))
      const share = both.length / mid.length
      const r = Math.round(share * 100)
      if (share >= 0.6) add('good', 'Lines chain together', `${both.length} of ${mid.length} middle lines answer something and open something new (${r}%).`, null)
      else add('warn', `Only ${both.length} of ${mid.length} middle lines chain`, 'The strongest scripts make every line answer the last question and raise a new one, so there is never a moment to leave. Rewrite the flat lines so each one leaves something unexplained.', mid.find((ln) => !both.includes(ln))?.i ?? null)
      chain = share
    }

    const per = real.length / Math.max(total, 1) * 15
    if (real.length && per < 1 && total > 20) add('warn', 'Few loops for the length', `${real.length} loop${real.length > 1 ? 's' : ''} in ${fmt(total)}. Aim for a new open question about every 10–15 s.`, null)
    if (loops.some((l) => l.kind === 'cta')) add('good', 'Ends on a question for the comments', 'An open question at the end is fine: it pushes viewers to comment instead of leaving them hanging.', loops.find((l) => l.kind === 'cta').open)
    if (loops.some((l) => l.kind === 'series')) add('good', 'Leaves a loop open for the next video', 'An intentional open loop at the end gives people a reason to follow.', loops.find((l) => l.kind === 'series').open)

    // score
    let score = 100
    const covered = lines.filter((l) => l.open.length).reduce((s, l) => s + (l.t1 - l.t0), 0) / total
    if (!hook) score -= 25
    score -= 15 * real.filter((l) => l.close === null).length
    for (const c of checks) if (c.level === 'warn') score -= 6; else if (c.level === 'bad' && /Nothing is open/.test(c.title)) score -= 12
    score -= Math.round((1 - covered) * 20)
    score = Math.max(0, Math.min(100, Math.round(score)))
    const order = { bad: 0, warn: 1, good: 2 }
    checks.sort((a, b) => order[a.level] - order[b.level])
    return { lines, loops, gaps, checks, score, total, covered, chain }
  }

  // Pull the spoken text out of a reel JSON script (beats with head/sub/say/vo/line/text), or return text as-is.
  function fromJSON(obj) {
    const beats = obj.beats || obj.lines || obj.scenes || []
    const out = []
    for (const b of beats) {
      if (typeof b === 'string') { out.push(b); continue }
      const spoken = b.say || b.vo || b.voice_over || b.line || b.text
      out.push(plain(typeof spoken === 'string' ? spoken : [b.head, b.sub].filter(Boolean).join(' ')))
    }
    if (!out.length && typeof obj.script === 'string') return obj.script
    return out.filter(Boolean).join('\n')
  }

  G.LoopCheck = { analyze, split, fromJSON, plain }
})(typeof globalThis !== 'undefined' ? globalThis : this)
