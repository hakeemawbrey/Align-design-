// Comment-to-DM for Instagram, the ManyChat way, on Meta's official API.
// Someone comments a keyword ("beta") on a post; the account sends them one
// private reply (a DM tied to that comment) and optionally a public reply.
//
// Plain JavaScript with no dependencies so the Supabase Edge Function (Deno)
// and the Node tests share it. `fetch` and the store are injected.

export const DEFAULT_VERSION = 'v24.0'

const GRAPH = {
  instagram: 'https://graph.instagram.com',
  facebook: 'https://graph.facebook.com',
}

/**
 * Accounts from the environment, keyed by the Instagram account id that Meta
 * puts in each webhook entry. Same naming as instagram/src/ig.mjs:
 *   IG_<NAME>_TOKEN       the account's long-lived token (needs the comments + messages permissions)
 *   IG_<NAME>_USER_ID     required here: the Instagram account's numeric id
 *   IG_<NAME>_LOGIN       optional: instagram | facebook (guessed from the token)
 *   IG_<NAME>_PAGE_ID     Facebook Login only: the linked Facebook Page's id
 *   IG_<NAME>_PAGE_TOKEN  Facebook Login only: that Page's access token (DMs are sent as the Page)
 */
export function accountsFromEnv(env) {
  const out = new Map()
  for (const [key, value] of Object.entries(env)) {
    const m = /^IG_([A-Z0-9_]+)_TOKEN$/.exec(key)
    if (!m || !value || m[1] === 'ACCESS' || m[1].endsWith('_PAGE')) continue
    const NAME = m[1]
    const userId = env[`IG_${NAME}_USER_ID`]?.trim()
    if (!userId) continue
    const explicit = (env[`IG_${NAME}_LOGIN`] ?? '').trim().toLowerCase()
    const login = explicit === 'facebook' || explicit === 'instagram' ? explicit : /^IG/.test(value.trim()) ? 'instagram' : 'facebook'
    out.set(userId, {
      name: NAME.toLowerCase(),
      userId,
      token: value.trim(),
      login,
      pageId: env[`IG_${NAME}_PAGE_ID`]?.trim() || null,
      pageToken: env[`IG_${NAME}_PAGE_TOKEN`]?.trim() || null,
    })
  }
  return out
}

/** Lowercase, accents and punctuation gone, so "BETA!!", "Béta 🙏" and "beta." all read "beta". */
export function normalize(text) {
  return String(text ?? '')
    .normalize('NFKD').replace(/\p{M}/gu, '')
    .toLowerCase()
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim()
}

/**
 * The first rule whose keyword appears in the comment as a whole word (or
 * whole phrase), on a post the rule covers. "beta" matches "beta pls" and
 * "BETA!!" but not "alphabetical".
 */
export function matchRule(text, mediaId, rules) {
  const words = ` ${normalize(text)} `
  for (const rule of rules) {
    if (Array.isArray(rule.media) && !rule.media.includes(mediaId)) continue
    for (const kw of rule.keywords ?? []) {
      const k = normalize(kw)
      if (k && words.includes(` ${k} `)) return { rule, keyword: kw }
    }
  }
  return null
}

/** Every new comment in a webhook delivery. */
export function commentsIn(payload) {
  const out = []
  if (payload?.object !== 'instagram') return out
  for (const entry of payload.entry ?? []) {
    for (const change of entry.changes ?? []) {
      if (change.field !== 'comments' && change.field !== 'live_comments') continue
      const v = change.value ?? {}
      if (!v.id) continue
      out.push({
        accountId: String(entry.id),
        commentId: String(v.id),
        text: v.text ?? '',
        fromId: v.from?.id ? String(v.from.id) : null,
        username: v.from?.username ?? null,
        mediaId: v.media?.id ? String(v.media.id) : null,
        parentId: v.parent_id ?? null,
      })
    }
  }
  return out
}

/** Fill {name} with @username, or drop it neatly when there's none. */
export function fill(template, comment) {
  const name = comment.username ? `@${comment.username}` : ''
  return template.replace(/\s*\{name\}/g, name ? ` ${name}` : '').replace(/^\s+/, '').replace(/\s+([,.!?])/g, '$1')
}

/** Pick a public reply, steadily by comment id, so it varies across comments. */
export function pickReply(replies, commentId) {
  const list = Array.isArray(replies) ? replies : replies ? [replies] : []
  if (!list.length) return null
  let h = 0
  for (const ch of String(commentId)) h = (h * 31 + ch.charCodeAt(0)) >>> 0
  return list[h % list.length]
}

/**
 * Check Meta's X-Hub-Signature-256 header: an HMAC-SHA256 of the raw body
 * with the app secret. Without this anyone could make the account send DMs.
 */
export async function verifySignature(rawBody, header, appSecret) {
  if (!header || !appSecret) return false
  const m = /^sha256=([0-9a-f]{64})$/i.exec(header.trim())
  if (!m) return false
  const enc = new TextEncoder()
  const key = await crypto.subtle.importKey('raw', enc.encode(appSecret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign'])
  const sig = new Uint8Array(await crypto.subtle.sign('HMAC', key, enc.encode(rawBody)))
  const want = m[1].toLowerCase()
  const got = [...sig].map((b) => b.toString(16).padStart(2, '0')).join('')
  let diff = 0
  for (let i = 0; i < want.length; i++) diff |= want.charCodeAt(i) ^ got.charCodeAt(i)
  return diff === 0
}

/** A Meta error as one line, never with a token in it. */
function metaError(body, status) {
  const e = body?.error
  return e ? `${e.message} (code ${e.code}${e.error_subcode ? `, subcode ${e.error_subcode}` : ''})` : `HTTP ${status}`
}

/** Sends the private reply and the public reply for one account. */
export function sender(account, { fetch = globalThis.fetch, version = DEFAULT_VERSION } = {}) {
  const base = `${GRAPH[account.login] ?? GRAPH.facebook}/${version}`

  async function post(url, token, { json, form }) {
    const res = await fetch(url, json
      ? { method: 'POST', headers: { 'content-type': 'application/json', authorization: `Bearer ${token}` }, body: JSON.stringify(json) }
      : { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded', authorization: `Bearer ${token}` }, body: new URLSearchParams(form).toString() })
    const body = await res.json().catch(() => null)
    if (!res.ok || body?.error) throw new Error(metaError(body, res.status))
    return body
  }

  return {
    /** One DM to the commenter, tied to their comment. Meta allows one per comment, within 7 days. */
    async privateReply(commentId, text) {
      const body = { recipient: { comment_id: commentId }, message: { text } }
      if (account.login === 'instagram') return post(`${base}/${account.userId}/messages`, account.token, { json: body })
      if (!account.pageId || !account.pageToken) throw new Error(`account "${account.name}" uses Facebook Login: set IG_${account.name.toUpperCase()}_PAGE_ID and IG_${account.name.toUpperCase()}_PAGE_TOKEN`)
      return post(`${base}/${account.pageId}/messages`, account.pageToken, { json: body })
    },
    /** A public reply under the comment. */
    async publicReply(commentId, text) {
      return post(`${base}/${commentId}/replies`, account.token, { form: { message: text } })
    },
  }
}

/**
 * Handle one webhook delivery. Returns what happened to each comment.
 *
 * store.claim(row)  -> true if this comment is new (so nobody gets two DMs), false if seen before
 * store.finish(commentId, patch)
 */
export async function handleDelivery(payload, { rules, accounts, store, fetch, version, log = () => {} }) {
  const results = []
  for (const c of commentsIn(payload)) {
    const account = accounts.get(c.accountId)
    if (!account) { results.push({ commentId: c.commentId, status: 'ignored', why: 'unknown account' }); continue }
    if (c.fromId && c.fromId === account.userId) { results.push({ commentId: c.commentId, status: 'ignored', why: 'own comment' }); continue }

    const hit = matchRule(c.text, c.mediaId, rules)
    if (!hit) { results.push({ commentId: c.commentId, status: 'ignored', why: 'no keyword' }); continue }

    const fresh = await store.claim({
      comment_id: c.commentId, account_id: c.accountId, media_id: c.mediaId,
      from_id: c.fromId, username: c.username, comment: c.text,
      rule: hit.rule.name ?? hit.keyword, keyword: hit.keyword, status: 'sending',
    })
    if (!fresh) { results.push({ commentId: c.commentId, status: 'ignored', why: 'already handled' }); continue }

    const send = sender(account, { fetch, version })
    try {
      await send.privateReply(c.commentId, fill(hit.rule.dm, c))
    } catch (err) {
      log(`DM to comment ${c.commentId} failed: ${err.message}`)
      await store.finish(c.commentId, { status: 'failed', error: err.message })
      results.push({ commentId: c.commentId, status: 'failed', error: err.message })
      continue
    }

    let replyError = null
    const reply = pickReply(hit.rule.public_reply, c.commentId)
    if (reply) {
      try { await send.publicReply(c.commentId, fill(reply, c)) } catch (err) { replyError = `public reply: ${err.message}`; log(replyError) }
    }
    await store.finish(c.commentId, { status: 'sent', error: replyError, sent_at: new Date().toISOString() })
    results.push({ commentId: c.commentId, status: 'sent', keyword: hit.keyword })
  }
  return results
}

/** The comment log in Supabase, through its REST API with the service-role key. */
export function supabaseStore(url, serviceKey, { fetch = globalThis.fetch } = {}) {
  const table = `${url.replace(/\/$/, '')}/rest/v1/ig_comment_dms`
  const headers = { apikey: serviceKey, authorization: `Bearer ${serviceKey}`, 'content-type': 'application/json' }
  return {
    async claim(row) {
      const res = await fetch(`${table}?on_conflict=comment_id`, {
        method: 'POST',
        headers: { ...headers, prefer: 'resolution=ignore-duplicates,return=representation' },
        body: JSON.stringify(row),
      })
      if (!res.ok) throw new Error(`Supabase claim failed: HTTP ${res.status} ${await res.text()}`)
      const rows = await res.json()
      return Array.isArray(rows) && rows.length > 0
    },
    async finish(commentId, patch) {
      const res = await fetch(`${table}?comment_id=eq.${encodeURIComponent(commentId)}`, {
        method: 'PATCH', headers: { ...headers, prefer: 'return=minimal' }, body: JSON.stringify(patch),
      })
      if (!res.ok) throw new Error(`Supabase update failed: HTTP ${res.status} ${await res.text()}`)
    },
  }
}
