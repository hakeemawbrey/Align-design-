import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createHmac } from 'node:crypto'
import { readFileSync } from 'node:fs'
import {
  accountsFromEnv, matchRule, commentsIn, fill, pickReply, verifySignature, handleDelivery,
} from '../../supabase/functions/ig-comment-dm/logic.mjs'

const rules = JSON.parse(readFileSync(new URL('../../supabase/functions/ig-comment-dm/rules.json', import.meta.url))).rules

const delivery = (comments, accountId = '1784') => ({
  object: 'instagram',
  entry: [{ id: accountId, time: 1, changes: comments.map((c, i) => ({
    field: 'comments',
    value: { id: c.id ?? `c${i}`, text: c.text, from: { id: c.fromId ?? `u${i}`, username: c.username ?? `fan${i}` }, media: { id: c.media ?? 'm1' } },
  })) }],
})

function fakeMeta() {
  const calls = []
  const fetch = async (url, init) => {
    calls.push({ url, body: init.body, auth: init.headers.authorization })
    return { ok: true, status: 200, json: async () => ({ id: 'x' }) }
  }
  return { fetch, calls }
}

function memoryStore() {
  const rows = new Map()
  return {
    rows,
    async claim(row) { if (rows.has(row.comment_id)) return false; rows.set(row.comment_id, row); return true },
    async finish(id, patch) { Object.assign(rows.get(id), patch) },
  }
}

const accounts = accountsFromEnv({ IG_MAIN_TOKEN: 'IGAAtoken', IG_MAIN_USER_ID: '1784' })

test('"beta" matches as a word in any case or punctuation, not inside other words', () => {
  for (const t of ['beta', 'BETA!!', 'Beta 🙏', 'can i get the beta pls', 'béta.', 'omg beta?']) assert.ok(matchRule(t, 'm1', rules), t)
  for (const t of ['alphabetical', 'betas? no', 'bet', '']) assert.equal(matchRule(t, 'm1', rules), null, t)
})

test('a rule can be limited to certain posts', () => {
  const only = [{ keywords: ['beta'], media: ['m9'], dm: 'x' }]
  assert.ok(matchRule('beta', 'm9', only))
  assert.equal(matchRule('beta', 'm1', only), null)
})

test('{name} becomes the @handle, or disappears cleanly', () => {
  assert.equal(fill('hey {name} ✨ hi', { username: 'luna' }), 'hey @luna ✨ hi')
  assert.equal(fill('sent you a DM {name}!', { username: null }), 'sent you a DM!')
})

test('public replies vary across comments but stay fixed per comment', () => {
  const picks = new Set(['a1', 'b2', 'c3', 'd4', 'e5', 'f6'].map((id) => pickReply(['x', 'y', 'z'], id)))
  assert.ok(picks.size > 1)
  assert.equal(pickReply(['x', 'y', 'z'], 'a1'), pickReply(['x', 'y', 'z'], 'a1'))
})

test('the signature check accepts Meta\'s HMAC and rejects anything else', async () => {
  const body = JSON.stringify(delivery([{ text: 'beta' }]))
  const good = 'sha256=' + createHmac('sha256', 'secret').update(body).digest('hex')
  assert.equal(await verifySignature(body, good, 'secret'), true)
  assert.equal(await verifySignature(body, good, 'other'), false)
  assert.equal(await verifySignature(body + ' ', good, 'secret'), false)
  assert.equal(await verifySignature(body, null, 'secret'), false)
})

test('a "beta" comment gets one private reply and one public reply', async () => {
  const meta = fakeMeta(); const store = memoryStore()
  const out = await handleDelivery(delivery([{ id: 'c1', text: 'BETA please', username: 'luna' }]), { rules, accounts, store, fetch: meta.fetch })
  assert.deepEqual(out.map((r) => r.status), ['sent'])
  assert.equal(meta.calls.length, 2)
  const [dm, reply] = meta.calls
  assert.equal(dm.url, 'https://graph.instagram.com/v24.0/1784/messages')
  const sent = JSON.parse(dm.body)
  assert.deepEqual(sent.recipient, { comment_id: 'c1' })
  assert.match(sent.message.text, /@luna/)
  assert.match(sent.message.text, /https:\/\/comealign\.com/)
  assert.equal(dm.auth, 'Bearer IGAAtoken')
  assert.equal(reply.url, 'https://graph.instagram.com/v24.0/c1/replies')
  assert.equal(store.rows.get('c1').status, 'sent')
})

test('no DM twice for the same comment, none for other comments or our own', async () => {
  const meta = fakeMeta(); const store = memoryStore()
  const payload = delivery([
    { id: 'c1', text: 'beta' },
    { id: 'c2', text: 'love this' },
    { id: 'c3', text: 'beta', fromId: '1784' },
  ])
  await handleDelivery(payload, { rules, accounts, store, fetch: meta.fetch })
  const again = await handleDelivery(payload, { rules, accounts, store, fetch: meta.fetch })
  assert.equal(meta.calls.filter((c) => c.url.endsWith('/messages')).length, 1)
  assert.deepEqual(again.map((r) => r.why), ['already handled', 'no keyword', 'own comment'])
})

test('a failed DM is logged as failed and skips the public reply', async () => {
  const store = memoryStore()
  const fetch = async () => ({ ok: false, status: 400, json: async () => ({ error: { message: 'outside window', code: 10 } }) })
  const out = await handleDelivery(delivery([{ id: 'c1', text: 'beta' }]), { rules, accounts, store, fetch })
  assert.equal(out[0].status, 'failed')
  assert.match(store.rows.get('c1').error, /outside window/)
})

test('Facebook Login accounts send the DM as their Page', async () => {
  const fb = accountsFromEnv({ IG_MAIN_TOKEN: 'EAAuser', IG_MAIN_USER_ID: '1784', IG_MAIN_PAGE_ID: '555', IG_MAIN_PAGE_TOKEN: 'EAApage' })
  const meta = fakeMeta()
  await handleDelivery(delivery([{ id: 'c1', text: 'beta' }]), { rules, accounts: fb, store: memoryStore(), fetch: meta.fetch })
  assert.equal(meta.calls[0].url, 'https://graph.facebook.com/v24.0/555/messages')
  assert.equal(meta.calls[0].auth, 'Bearer EAApage')
  assert.equal(meta.calls[1].auth, 'Bearer EAAuser')
})

test('only comment changes on Instagram are read', () => {
  assert.deepEqual(commentsIn({ object: 'page', entry: [] }), [])
  assert.equal(commentsIn(delivery([{ text: 'hi' }])).length, 1)
})
