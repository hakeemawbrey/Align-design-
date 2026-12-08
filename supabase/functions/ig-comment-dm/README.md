# Comment "beta", get a DM

When someone comments **beta** on an Align post or reel, the account sends them
a DM with the link to [comealign.com](https://comealign.com) and posts a public
reply under their comment ("sent you a DM @luna ✨"). It works the way ManyChat
does, through Meta's official Private Replies API, with no third-party service.

| File | What |
| --- | --- |
| `rules.json` | the keywords, the DM, the public replies, which posts |
| `logic.mjs` | matching, sending and the no-double-DM log (tested in `instagram/test/comment-dm.test.mjs`) |
| `index.ts` | the Supabase Edge Function Meta calls |
| `../../migrations/20261208000000_ig_comment_dms.sql` | the log table: everyone who asked |

## Change the message

Edit `rules.json` and deploy again. `{name}` becomes the commenter's @handle.

```json
{
  "name": "beta",
  "keywords": ["beta"],
  "media": "all",
  "dm": "hey {name} ✨ you're on the list. here's everything for the Align beta: https://comealign.com",
  "public_reply": ["sent you a DM {name} ✨", "check your DMs {name} 💌"]
}
```

- **keywords** match as whole words in any case: `BETA!!`, `beta pls` and
  `Béta 🙏` count, `alphabetical` doesn't. Add more, such as `["beta", "link"]`.
- **media**: `"all"`, or a list of post ids to run a keyword on certain reels only.
- **public_reply**: one is picked per comment so they don't all look the same.
  Leave it out for no public reply.
- Add more rules for other keywords; the first one that matches wins.

Meta's rules: **one DM per comment, sent within 7 days of it.** If the person
writes back, you can keep chatting for 24 hours. The table's primary key makes
sure nobody gets the same DM twice, even when Meta delivers a comment twice.

## Setup (once)

### 1. Meta app permissions

The same Meta app as posting (`instagram/README.md`) needs two more permissions.
**Instagram Login** is simplest here:

- `instagram_business_basic`, `instagram_business_manage_comments`,
  `instagram_business_manage_messages`

With **Facebook Login** instead: `instagram_basic`, `instagram_manage_comments`,
`instagram_manage_messages`, `pages_manage_metadata`, `pages_show_list`. DMs are
sent as the linked Facebook Page, so you also need the Page's id and Page access token.

Make a new long-lived token with those permissions. In the Instagram app, also
turn on **Settings → Messages and story replies → Message controls → Connected
tools → Allow access to messages**.

### 2. Create the table

Supabase → **SQL Editor** → run `supabase/migrations/20261208000000_ig_comment_dms.sql`.

### 3. Secrets

Supabase → **Edge Functions → Secrets** (or `supabase secrets set …`). Never
paste these into a chat.

```
META_APP_SECRET=…            # Meta app → App settings → Basic → App secret
IG_WEBHOOK_VERIFY_TOKEN=…    # any long random string you make up; used once in step 5
IG_MAIN_TOKEN=IGAA…          # the token from step 1
IG_MAIN_USER_ID=1784…        # the Instagram account's numeric id (`npm run accounts` in instagram/ shows it)

# Facebook Login only:
IG_MAIN_PAGE_ID=…
IG_MAIN_PAGE_TOKEN=EAA…
```

For more accounts, add `IG_SIGNS_TOKEN` / `IG_SIGNS_USER_ID` and so on. They all share `rules.json`.

### 4. Deploy

```bash
supabase functions deploy ig-comment-dm --no-verify-jwt
```

`--no-verify-jwt` is required: Meta can't sign in to Supabase. The function
checks Meta's own signature on every request instead, using `META_APP_SECRET`.

The URL is `https://<project-ref>.supabase.co/functions/v1/ig-comment-dm`.

### 5. Point Meta at it

Meta app → **Instagram → API setup → Configure webhooks** (or **Webhooks →
Instagram**):

- **Callback URL**: the URL from step 4
- **Verify token**: your `IG_WEBHOOK_VERIFY_TOKEN`
- Subscribe to the **comments** field.

With Instagram Login, also turn on webhooks for the account
(`POST /<IG_USER_ID>/subscribed_apps?subscribed_fields=comments`, or the toggle
next to the account on the API setup page).

### 6. Test, then App Review

Until Meta approves the app, it only DMs people who have a role on the app
(add a second Instagram account as a tester under **App roles**). Comment
"beta" from it and check:

- the DM arrives, and the public reply appears
- Supabase → **Table Editor → ig_comment_dms** has a row with status `sent`
- Supabase → **Edge Functions → ig-comment-dm → Logs** if it didn't

To DM everyone, submit **App Review** for **Advanced Access** to the comments
and messages permissions. Meta wants a short screen recording of a comment
getting its DM, plus a sentence on why: "People comment a keyword on our posts
to receive a link to our beta event". It usually takes a few days to two weeks.

## The list

Every row in `ig_comment_dms` is someone who asked for the beta: their handle,
what they wrote, which post, and when. Export it from the Table Editor as CSV.
A `failed` row shows Meta's reason in `error`. The usual reasons are a comment older
than 7 days, or "Allow access to messages" being off.
