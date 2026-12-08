# Manifesto reels: the script format

A script is `scripts/<id>.json`:

```json
{
  "id": "a-dead", "option": "A", "title": "Dating apps are dead", "caption": "…",
  "bpm": 126,
  "music": { "key": "F#m", "prog": "dark", "drop": "four", "seed": 3 },
  "cover": 6.2,
  "post": { "grain": 0.16, "vignette": 0.8, "flicker": 0.04 },
  "shots": [ { "k": "words", "b": 3, "m": "build", "words": ["they", "promised"], "at": [0, 0.5] } ]
}
```

- Each shot lasts `b` beats (at `bpm`) or `s` seconds. Beat-timed shots keep every cut on the music.
- `m` starts a music section at that shot: `silent`, `intro`, `build`, `break`, `riser`, `drop`, `outro`.
- `sfx`: a cue name or a list (`"hit"`, `"glitch"`, `"boom"`, `"chime"`, `"whoosh"`, `"sub"`,
  `{ "k": "burn", "b": 1, "v": 3 }` at beat 1 of the shot). Giants and walls hit by default, marks and
  flashes glitch, the end card chimes. Word shots tick once per word (`"ticks": false` to stop).
- `punch: false` skips the two-frame punch-in and colour split on the cut; `shake: 30` shakes it.
- `music.key`: `F#m`, `Dm`, `Cm`, `Em`, `Am` (any minor key); `prog`: `dark` (i VI III VII), `dream`
  (i iv VI v), `lift` (VI VII i i); `drop`: `four` (four-on-the-floor) or `trap`.
- Colours accept names (`pink`, `spark`, `red`, `black`, `bone`, `gold`, `goldl`, `lilac`, `void`,
  `indigo`, `teal`, `cream`) or hex.
- Pictures are library refs: `@pool`, `@pool#tag`, `@pool#tag1+tag2`, `@pool/<id>`, `@clip#tag`.
  The same string is the same picture throughout the reel; `~2` asks for another from the same query.
  `--seed N` on the renderer swaps every picture for another match.
- Fonts: `inter`, `anton`, `shoulders` (Big Shoulders), `sixcaps`, `bebas`, `garamond` (italic),
  `garamondUp`, `fraktur`, `script` (Pinyon), `playfair`, `cinzel`, `mono`, `monoton`.

## Effects on any shot

- `warp: 0.3` bulges the frame like a fisheye (the giant type); `drip: 0.5` (+ `dripAt` beats) smears it
  downward as it plays; `white: 3` opens the shot on that many white flash frames.
- `paint: true` on a picture (image, montage, collage layer) runs a painterly filter so photographs read as brushwork.
- `words`: `pos` [[x, y]…] puts each word in its own place, `colors` per word in `swap` mode, `recolor` {at, color}.
- `paper`: `dim` greys the other words at `hiAt`, `solo` {at, color} leaves only the highlighted word.
- `stack`: `grad` [colours] for a gradient ground, `pop: false` for hard cuts, a negative `top` crops the first line.
- `montage`: an entry in `imgs` can be a collage scene `{layers: […]}`; `durs` sets beats per entry; `stickers` {…}.
- `wall`: `strips` {imgs, at, h} pastes collage eye strips in the gaps between rows.
- `image`: `tilt` (−0.12 starts low and tilts up).
- `mark`: `mono: true` draws the mark as a single white glowing line (no chakra colours).

## Shot kinds (`k`)

| k | what | params |
|---|---|---|
| `words` | small words landing on the beat | `words`, `at` (beats) or `step`, `mode` `swap` (one at a time) / `build`, `lines` [[0,1],[2]], `font`, `size`, `weight`, `color`, `glow` (false for none), `y`, `xs` (per-word x offsets), `fonts`/`sizes`/`colors` per line, `bg`, `img` (picture behind) |
| `paper` | off-white sheet, a sentence typed word by word, then recoloured | `words`, `at`, `hi` (colour per word), `hiAt`, `size` |
| `giant` | one word as full-height letter columns, landing one by one | `text`, `step` or `at`, `stages` [{b, bg, fg, glow, img}], `font`, `gap`, `margin`, `top` |
| `wall` | a word repeated in stacked rows, typed in, colours flipping | `text`, `rows`, `schemes` [[bg, fg]…], `every` (beats per scheme), `font`, `drift` (px/s scroll), `cut` {img, at, w, ratio, edge, y} (an oval collage cut-out) |
| `image` | a picture full-bleed with a slow push | `img`, `z0`→`z1` zoom, `pan`, `focus`, `grade` (`red`, `pink`, `violet`, `gold`, `blue`, `mono`, `warm`, `dark`), `gradeA`, `over` (picture/clip blended on top, `overBlend`), `burn` (+`burnAt`, `burnB`), `big` {text, color, font, h, w, y, at}, plus any `words` params |
| `fontcycle` | a big glowing word flickering through typefaces, then settling | `pre`, `word`, `post`, `fonts`, `settle`, `postAt`, `size`, `color`, `glow`, `core` |
| `montage` | pictures cut on the beat, a neon word, Align sparkles | `imgs`, `every` (beats), `word`, `font`, `size`, `glow`, `sparkles` (count or false), `grade` |
| `stack` | the finale: huge condensed lines stacking on a flat colour, page by page | `pages` [{lines, hold, step, colors, font}], `bg`, `fg`, `font`, `w` (column width 0–1), `v` (vertical stretch), `step`, `foot` |
| `mark` | the Align mark draws in and its chakra column lights, with a glitch | `markSize`, `y`, and `words` params (placed at `wy`) |
| `crack` | white fractures drawing across black | `n`, `bg`, optional words |
| `flash` | a beat of torn collage between sections | `imgs` |
| `veil` | a picture behind frosted glass that clears: face last | `img`, `liftAt`, `liftB`, `blur`, `grade`, words |
| `card` | an Align mystery card dealt in, then flipped to a picture | `img`, `sign`, `signLine`, `flipAt`, words (at `wy`) |
| `collage` | a scene built from layers, painted in order | `layers`: `{t:'bg',c}`, `{t:'grad',c:[…],dir}`, `{t:'stars',n,h}`, `{t:'img',img,paint,z0,z1,tilt,grade,blend,alpha}`, `{t:'sil',img,thr,fill:'stars'|colour,invert,w,x,y,rot,bob,dx}` (the dark shapes of a backlit photo), `{t:'cut',img,lo,hi,edge,crop,w,x,y,rot,bob}` (an object keyed off its plain background), `{t:'stickers',n,r,colors,pop}` (cartoon star stickers), `{t:'gmap',map:'thermal'|'mri'|'pinkred',cycle}` (gradient map over everything below), `{t:'word',text,font,size,glow,core}`; any layer takes `at` (beats) |
| `scribble` | the stop-motion painted opener: a new hand-made frame every `hold` frames | `imgs` (painted), `pal`, `hold`, `imgP` |
| `invite` | the end page: Align's invite card | `img`, `sub`, `side` (lines on the pink panel) |
| `cta` | the end card: mark, wordmark, line, pearl "Join the beta" pill | `line`, `pill`, `foot`, `under` |
