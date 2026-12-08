// Supabase Edge Function: Instagram comment-to-DM webhook.
// Meta calls GET once to verify the URL, then POSTs every new comment.
// See supabase/functions/ig-comment-dm/README.md for setup.

import rulesFile from './rules.json' with { type: 'json' }
import { accountsFromEnv, handleDelivery, supabaseStore, verifySignature } from './logic.mjs'

const env = Deno.env.toObject()
const accounts = accountsFromEnv(env)
const store = supabaseStore(env.SUPABASE_URL, env.SUPABASE_SERVICE_ROLE_KEY)

Deno.serve(async (req) => {
  const url = new URL(req.url)

  // Meta's one-time check that this URL is ours.
  if (req.method === 'GET') {
    const ok = url.searchParams.get('hub.mode') === 'subscribe' &&
      !!env.IG_WEBHOOK_VERIFY_TOKEN &&
      url.searchParams.get('hub.verify_token') === env.IG_WEBHOOK_VERIFY_TOKEN
    return ok ? new Response(url.searchParams.get('hub.challenge') ?? '', { status: 200 }) : new Response('forbidden', { status: 403 })
  }
  if (req.method !== 'POST') return new Response('method not allowed', { status: 405 })

  const raw = await req.text()
  if (!(await verifySignature(raw, req.headers.get('x-hub-signature-256'), env.META_APP_SECRET))) {
    return new Response('bad signature', { status: 401 })
  }

  let payload: unknown
  try { payload = JSON.parse(raw) } catch { return new Response('bad json', { status: 400 }) }

  try {
    const results = await handleDelivery(payload, { rules: rulesFile.rules, accounts, store, log: console.log })
    for (const r of results) if (r.status !== 'ignored') console.log(JSON.stringify(r))
  } catch (err) {
    // Still answer 200: Meta retries failed deliveries and then turns the webhook off.
    console.error(err)
  }
  return new Response('ok', { status: 200 })
})
