# Affluent Attorney: redesign concept

A homepage redesign for affluentattorney.com, a luxury journal and events guide
for Texas attorneys. It deliberately does **not** use Align's design language:
it is set like a contemporary art gallery, not a night-sky card game.

- **Live mockup:** https://claude.ai/artifact/Jt3FStMpgLxY5XerpAwHb4 (private until shared)

| Path | What |
| --- | --- |
| `mockup/index.html` | The page: header, full-width masthead, cover story, viewing rooms rail, essay, evenings schedule, journal, the letter, membership, works-shown footer |
| `mockup/art.js` | Painting credits (title, painter, collection, link) the page reads |
| `mockup/art/` | 24 curated public-domain paintings (17 in use), resized to 2000px, with `CREDITS.json` |

## The gallery language

- **Ground:** gallery white `#f6f5f1`, ink `#0e0e0e`, hairlines `#d9d7d0`. One colour only, ultramarine `#0b2fd6`, for the letter band, hover and availability.
- **Type:** one family, Archivo, varied by width. Expanded capitals for the masthead and section titles, regular width for text. No serif, no italics.
- **Paintings:** shown whole, never cropped or darkened, each with a museum wall label (painter and dates, title, collection). Journal works sit on white mats.
- **Structure:** a 12-column grid with black rules between sections. Text links with underlines; square controls; no rounded corners, shadows, gradients, grain or glow.
- **Voice:** factual and institutional, like a gallery's own site. Sample evenings are marked as samples; no invented testimonials or figures.

What is left out on purpose, because it is Align's: indigo night grounds, gold
foil, pearl buttons, EB Garamond italic, tracked mono labels, № serials, film
grain, the veil reveal and the one-italic-word headline.
