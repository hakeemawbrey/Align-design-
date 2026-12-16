# Vlog B-roll

Cuts full-screen B-roll into a talking-head vlog: hard cuts away from the
speaker to the app (or a concept card) when a feature is mentioned, then back.
Everything is in the comealign.com look: the violet nebula with four-point
stars, the site's pixel shooting stars, EB Garamond italic headlines, Space
Mono eyebrows with a gold ✦, and pearl/gold accents. The logo is the real Align mark
(seed-of-life circles and the chakra column, ported from
`app/src/components/intro/AlignMark.tsx`), drawing itself in like the splash, and
talk cards show the app's card back. Swears are bleeped, and stumbles are cut out.

| Path | What |
| --- | --- |
| `day2.json` | the plan for shoot 4, day 2: each B-roll's in/out time (on word boundaries), scene, copy, the bleep ranges, and `cuts` (stumbles removed from the source) |
| `broll.html` | the scene engine: `draw(scene, t, opts)` paints one 1080 × 1920 frame |
| `record.cjs` | records an app interaction (deck swipe, match flip, talk cards, Taurus room) at 3× via the CDP screencast |
| `render.mjs` | frames → B-roll clips → cut into the source video with the bleeped audio |

Scenes: `dream` (icon, wordmark, a line), `phone` (a recorded app clip in a phone
on the nebula, with eyebrow and headline), `ai` (a chat where the reply types
itself out and gets stamped AI-WRITTEN; no chatbot brand shown), `card` (a talk
card dealt and flipped, with a question), `signs` (the twelve aura cards).

## Render

```bash
cd app && npx vite build --mode beta --outDir /tmp/dist-beta && npx vite build --outDir /tmp/dist-full && cd ..
python3 -m http.server 4175 -d /tmp/dist-beta &
python3 -m http.server 4176 -d /tmp/dist-full &
for c in deck match talk club; do node reels/vlog/record.cjs $c; done
node reels/vlog/render.mjs "path/to/shoot 4 day 2 no cap.mov"     # → reels/out/vlog/shoot4-day2.mp4
```

For a new shoot, transcribe it with word timestamps, copy `day2.json`, and set
each B-roll's `from`/`to` to the words it covers. Bleep ranges and cuts are in seconds
on the source; every time is moved onto the edited timeline for you. Put a cut
under a B-roll so the jump in the talking head doesn't show.
