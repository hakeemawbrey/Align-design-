// npm run covers -- --from all-240-reels.csv [--out covers] [--handle @align.hq]
//
// Cover images (1080×1920 JPG) for reels you already have, named after each
// video: 001-aries-xyz.mp4 → 001-aries-xyz-cover.jpg. Takes the batch's CSV
// (file, sign, topic, world, seconds, line, caption) or a plan/approved JSON.
// Each cover shows that reel's world, sign and line, with the account handle.
import fs from 'node:fs'
import path from 'node:path'
import { launchBrowser } from './browser.mjs'
import { serve } from './serve.mjs'
import { ROOT, lineId } from './content.mjs'

const args = process.argv.slice(2)
const opt = (name, def) => {
  const i = args.indexOf('--' + name)
  return i === -1 || args[i + 1] === undefined ? def : args[i + 1]
}
const FROM = opt('from', null)
if (!FROM) {
  console.error('usage: npm run covers -- --from all-240-reels.csv [--out covers]')
  process.exit(1)
}
const OUT = path.resolve(ROOT, opt('out', 'covers'))
const HANDLE = opt('handle', '@align.hq')
fs.mkdirSync(OUT, { recursive: true })

// a small CSV reader that handles quoted fields with commas and newlines
function parseCsv(text) {
  const rows = []
  let row = [], field = '', q = false
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (q) {
      if (c === '"' && text[i + 1] === '"') field += '"', i++
      else if (c === '"') q = false
      else field += c
    } else if (c === '"') q = true
    else if (c === ',') row.push(field), (field = '')
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++
      row.push(field), rows.push(row), (row = []), (field = '')
    } else field += c
  }
  if (field || row.length) row.push(field), rows.push(row)
  const [head, ...body] = rows.filter((r) => r.length > 1)
  return body.map((r) => Object.fromEntries(head.map((h, i) => [h.trim(), r[i]])))
}

const src = path.resolve(process.cwd(), FROM)
const raw = fs.readFileSync(src, 'utf8')
const list = src.endsWith('.csv')
  ? parseCsv(raw).map((r) => ({ base: r.file.replace(/\.mp4$/, ''), sign: r.sign, topic: r.topic, world: r.world, text: r.line, caption: '' }))
  : JSON.parse(raw).map((r, i) => ({ base: `${String(i + 1).padStart(3, '0')}-${r.sign}-${r.id.split('-')[1]}`, ...r }))

const server = await serve(0)
const browser = await launchBrowser()
const page = await browser.newPage()
page.on('pageerror', (e) => console.error('  page error:', e.message))
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render=1`)
await page.waitForFunction(() => window.ZEXE_READY === true, null, { timeout: 30000 })
let made = 0
for (const r of list) {
  const file = path.join(OUT, `${r.base}-cover.jpg`)
  if (fs.existsSync(file)) continue
  const item = { sign: r.sign, topic: r.topic, text: r.text, caption: r.caption, id: lineId(r.sign, r.text), seed: r.seed || `${r.base}:cover`, ...(r.world ? { world: r.world } : {}) }
  await page.evaluate((it) => window.ZEXE.prepare(it), item)
  fs.writeFileSync(file, Buffer.from(await page.evaluate((h) => window.ZEXE.cover(h), HANDLE), 'base64'))
  made++
  if (made % 10 === 0) console.log(`  ${made} covers`)
}
await browser.close()
server.close()
console.log(`${made} cover(s) in ${path.relative(process.cwd(), OUT) || '.'}`)
