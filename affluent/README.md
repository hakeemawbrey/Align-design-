# Affluent Attorney: redesign concept

A homepage redesign for affluentattorney.com, a luxury journal and events guide
for Texas attorneys, set in Align's design language. Public-domain paintings
hang on deep gallery walls, each with its museum label.

- **Live mockup:** https://claude.ai/artifact/Jt3FStMpgLxY5XerpAwHb4 (private until shared)
- **Design language doc:** https://claude.ai/artifact/Y8cZpZpsaStFeqcf31rDpr

| Path | What |
| --- | --- |
| `mockup/index.html` | The page: masthead, cover story, contents, six rooms, feature, quote band, salons, journal, the Letter, membership, credits footer |
| `mockup/art.js` | Which painting hangs where (`ART_MAP`) and the credits the page prints |
| `mockup/art/` | 24 curated paintings (16 in use), resized to 2000px, with `CREDITS.json` (source, licence, landing page, focus point, mood) |

## The rules it follows

- One gilt frame per painting, no double rules. Arched frames for the rooms.
- Gallery wall `#191422`, bone text `#efe6d6`, paper `#f2ece1`. Gold is a finish only; every button is pearl.
- EB Garamond italic headlines, Sofia Sans Condensed tracked labels, Sofia Sans body.
- Sample dates are marked as samples. No invented testimonials or figures.

To swap a painting, change its file in `ART_MAP` inside `mockup/art.js`; the
placard and the credits update themselves.
