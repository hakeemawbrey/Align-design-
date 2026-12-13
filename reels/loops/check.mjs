// Check video scripts for open and closed loops.
//   node reels/loops/check.mjs script.txt [more.txt|reel.json …]   (or pipe text in on stdin)
//   --wpm 160   speaking speed     --gap 5   seconds with nothing open before it warns     --json   raw result
import { readFileSync } from 'node:fs'
import './loops.js'
const { analyze, fromJSON, plain } = globalThis.LoopCheck

const args = process.argv.slice(2)
const flag = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return +v }
const wpm = flag('--wpm', 160), maxGap = flag('--gap', 5)
const asJSON = args.includes('--json'); if (asJSON) args.splice(args.indexOf('--json'), 1)

const read = (f) => {
  const s = readFileSync(f === '-' ? 0 : f, 'utf8')
  if (/\.json$/i.test(f) || /^\s*\{/.test(s)) { try { return fromJSON(JSON.parse(s)) } catch {} }
  return s
}
const files = args.length ? args : ['-']
const tty = process.stdout.isTTY
const c = (code, s) => (tty ? `\x1b[${code}m${s}\x1b[0m` : s)
const icon = { good: c(32, '✓'), warn: c(33, '!'), bad: c(31, '✗') }
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

let worst = 100
for (const f of files) {
  const r = analyze(read(f), { wpm, maxGap })
  worst = Math.min(worst, r.score)
  if (asJSON) { console.log(JSON.stringify({ file: f, ...r }, null, 2)); continue }
  console.log(`\n${c(1, f === '-' ? 'stdin' : f)}  ·  ${c(1, r.score + '/100')}  ·  ${r.lines.length} lines, ~${r.total.toFixed(0)} s, ${r.loops.length} loops, ${Math.round((r.covered || 0) * 100)}% of the time with a loop open\n`)
  const lanes = Math.max(0, ...r.loops.map((l) => l.lane + 1))
  for (const ln of r.lines) {
    let g = ''
    for (let k = 0; k < lanes; k++) {
      const lp = r.loops.find((l) => l.lane === k && l.open <= ln.i && (l.close ?? r.lines.length) >= ln.i)
      g += !lp ? ' ' : lp.open === ln.i ? (lp.close === ln.i ? '●' : '◠') : lp.close === ln.i ? '●' : lp.close === null && ln.i === r.lines.length - 1 ? '?' : '│'
    }
    const tags = r.loops.filter((l) => l.open === ln.i).map((l) => c(31, `opens: ${l.why}`)).concat(r.loops.filter((l) => l.close === ln.i).map((l) => c(36, `closes line ${l.open + 1}`)))
    const idle = !ln.open.length ? c(90, ' ·') : '  '
    console.log(`${c(31, g)}${idle} ${c(90, mmss(ln.t0))}  ${plain(ln.text)}${tags.length ? '  ' + tags.join(', ') : ''}`)
  }
  console.log('')
  for (const k of r.checks) console.log(`${icon[k.level]} ${k.title}\n  ${c(90, k.detail)}`)
}
process.exitCode = worst < 50 ? 1 : 0
