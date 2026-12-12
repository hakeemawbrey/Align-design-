# Affluent Attorney: redesign concept

A homepage redesign for affluentattorney.com, a luxury journal and events guide
for Texas attorneys, set like a private collection catalogue: a giant serif
wordmark cut by a full-bleed Koninck sky, extreme painting details, a hover
index of six rooms, evenings listed as auction lots, and a provenance footer.

- **Live mockup:** https://claude.ai/artifact/Jt3FStMpgLxY5XerpAwHb4 (private until shared)
- **Design language doc:** https://claude.ai/artifact/Y8cZpZpsaStFeqcf31rDpr

| Path | What |
| --- | --- |
| `mockup/index.html` | The page: hero, statement with inline paintings, cover story, room index, the Sunday letter, evenings as lots, journal, membership, provenance footer |
| `mockup/art.js` | Painting credits the provenance footer prints |
| `mockup/art/` | 24 curated paintings (16 in use), resized to 2000px, with `CREDITS.json` (source, licence, landing page, focus point, mood) |

## The rules it follows

- Oxblood `#3a0f15`, espresso `#17110e` and bone `#ece4d6`. No gold gradients, no pill buttons: links are text with a drawn underline.
- Instrument Serif (roman and italic, very large, tight tracking) with Instrument Sans at small sizes.
- Paintings run full-bleed or as extreme details, each captioned with painter and title. Film grain over the whole page.
- Motion: the hero painting lifts in like a veil; on desktop the room index shows the room's painting at the cursor, and paintings carry a View or Read cursor.
- Sample evenings are marked as samples. No invented testimonials or figures.
