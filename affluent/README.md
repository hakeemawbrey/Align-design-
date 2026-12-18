# Affluent Attorney: redesign concept

A homepage redesign for affluentattorney.com, a luxury journal and events guide
for Texas attorneys. It deliberately does **not** use Align's design language:
it is set like a contemporary art gallery, not a night-sky card game.

- **Live mockup:** https://claude.ai/artifact/Jt3FStMpgLxY5XerpAwHb4 (private until shared)

| Path | What |
| --- | --- |
| `mockup/index.html` | The page: header, full-width masthead, cover story, step-closer detail tour, viewing rooms on painted walls, gold-leaf interlude, essay, evenings schedule, journal, the letter, membership, works-shown footer |
| `mockup/art.js` | Painting credits (title, painter, collection, link) the page reads |
| `mockup/gilt-frame.py` | Renders `art/frame-gilt-{a,b,c}.jpg`: three carved, burnished gilt frames (rope and shell; egg-and-dart with a ribbon frieze; Florentine punchwork with rosettes), lit as polished metal, used as CSS border-images |
| `mockup/art/damask.svg` | Tone-on-tone silk damask for the painted walls |
| `mockup/art/` | 24 curated public-domain paintings (17 in use), resized to 2000px, with `CREDITS.json` |

## The gallery language

- **Ground:** gallery white `#f6f5f1`, ink `#0e0e0e`, hairlines `#d9d7d0`. Lapis and gold: ultramarine `#0b2fd6` for the letter band, hover and availability, and polished gold for the masthead, buttons, rules and big figures, with a slow glint. Every painting hangs in a carved gilt frame that sparkles; a black-and-gold interlude sits between the rooms and the essay. The salon hangs all 24 works frame to frame on red damask with brass nameplates, and any painting opens in a full-screen private viewing. Viewing rooms sit on painted walls taken from their paintings; membership is a dark after-hours room.
- **Type:** one family, Archivo, varied by width. Expanded capitals for the masthead and section titles, regular width for text. No serif, no italics.
- **Paintings:** shown whole, never cropped or darkened, each with a museum wall label (painter and dates, title, collection). Journal works sit on white mats.
- **Structure:** a 12-column grid with black rules between sections. Text links with underlines; square controls; no rounded corners, gradients or grain. Motion is slow: the lights come up on load, a pinned zoom into the cover painting, a loupe over every work.
- **Voice:** factual and institutional, like a gallery's own site. Sample evenings are marked as samples; no invented testimonials or figures.

What is left out on purpose, because it is Align's: indigo night grounds, gold
foil on card frames (gold here is polished metal and carved picture frames), pearl buttons, EB Garamond italic, tracked mono labels, № serials, film
grain, the veil reveal and the one-italic-word headline.
