# Align manifesto reels

Vertical manifesto reels (1080 × 1920, 30 fps, 15–40 s) about Align's core idea, **chart first, face last**,
in the format of a kinetic-type manifesto: a silent hook line, small glowing words that land one per beat,
huge stretched condensed type (giant letters, repeated word walls), grainy cinematic pictures (a rose that
burns, eyes cut out like collage), a quiet turn with the Align mark lighting its chakra column, a montage on
the drop, the stacked-type finale on a flat colour, then the end card.

The published pages: the options https://claude.ai/artifact/EfAsxDacyUqzuZbmGNhSaA · the image library https://claude.ai/artifact/78MBTT4X1ex7HgrME4Fy5M

Everything is original or open: the score is synthesised per reel (`score.py`), the fonts are OFL
(`fonts/`), and every picture comes from the **image library** (`library/`), all public domain, CC0,
CC BY or CC BY-SA, with credits written next to each video.

| Path | What |
| --- | --- |
| `scripts/*.json` | one reel per file: the options (A: dating apps are dead, B: everyone is a face now, C: the 15 s cut of A); round one is kept in `scripts/v1/` |
| `SPEC.md` | the script format and every shot kind |
| `engine.js` | the frame engine (canvas, runs in Chromium) |
| `render.mjs` | script → frames → score → MP4 (+ 720p web copy, cover, credits) |
| `score.py` | the original score from the engine's cues (numpy only) |
| `review.py` | builds `out/review/`, a page with every rendered option |
| `library/` | the image library: `pools/*.json` (credits, tags, focus), tools to fetch, keep and browse |

## Render

Node 18+ with Playwright (Chromium), Python 3 with numpy and Pillow, ffmpeg.

```bash
node reels/manifesto/render.mjs --stills a-dead      # contact sheet of every shot, seconds
node reels/manifesto/render.mjs a-dead               # → reels/manifesto/out/a-dead.mp4
node reels/manifesto/render.mjs --seed 2 a-dead      # same words, other pictures from the library
node reels/manifesto/render.mjs --jobs 2             # everything
python3 reels/manifesto/review.py                    # the review page
```

A 40-second reel takes about a minute and a half. `<id>.mp4` is the file to post; `<id>.credits.txt`
holds the caption and the picture credits (CC BY / BY-SA work must be credited in the caption or comments).

## The image library

The pictures live as metadata in git (`library/pools/<pool>.json`: title, creator, licence, source page,
tags, crop focus) and as files in a git-ignored cache. To rebuild the cache on a new machine, re-run the
fetches or download each `url` into `library/img/<pool>/<file>`.

```bash
python3 reels/manifesto/library/fetch.py nebula "rosette nebula" "heart nebula" --sources commons,nasa
#   → library/cache/nebula/sheet-N.jpg (numbered 9:16 contact sheets)
python3 reels/manifesto/library/keep.py nebula 3 7 12 --tags heart,red --focus 7=0.5,0.3
python3 reels/manifesto/library/site.py             # → out/library/index.html, the browsable library
```

Pools: deep space (`nebula`, `galaxy`, `starfield`, `moon`, `planets`), stars on paper (`atlas`,
`zodiac-art`, `mystic`, `cosmos-paint`), souls (`souls`, `lovers`, `hands-eyes`, `angels-light`),
fire and light (`rose-fire`, `aura-light`, `sky-red`, `dead-feeds`, `wild`), cut-out material for the painted
collages (`collage`: clouds, mouths, silhouettes, birds, horses, eyes, eclipses, fire, roses, hands, fireworks, paint,
couples, busts) and video clips (`motion`).

## Copy rules

Same as the other Align reels: the word is **alignment**, never compatibility; no scores or percentages;
astrology is a lens, real astronomy only where true ("the iron in your blood came from dying stars" is);
no real apps, brands or people named; real Align features only (mystery cards, chart first and face last,
the veil lifting when you both align, a new deck every night, aura photos, talk cards).
