# Petit Beignets · venue edition

Date-spot cards for Petit Beignets & Tapioca (22490 State Hwy 249, Ste A, NW Houston), in the house family with Flora and Celestial.

## The house frame

The house frame is `print/houston-cards/cards.html`, which loads `print/venues/venue.js`. That file holds the copy, the orange palette and the warm pearl border. It also puts the venue badge where the element orb sits.

- The rarity ladder (C, MR silver, GR gold, UR pearl, SR gold on cream) is a set of finishes on archival plates.
- `windows.py` crops the plates, makes their line masks and writes `window.html` using the art board's CSS. `node windows.mjs` then saves `win/*.png`.

## Alternate directions

The alternate directions are in `cards.html?d=neon|postcard|porc|matcha|sugar&t=C|GR|SR&i=<item>`:

- neon: After Hours
- postcard: a photochrom-tinted New Orleans postcard
- porc: Vietnamese porcelain
- matcha: gold leaf on jade
- sugar: the secret Powdered Sugar card

Their art comes from:

- `alt_art.py`: the photochrom tint, the plate cut-out and red glaze, and the gold and pearl leaf prints.
- `prep.py`: the logo, badge and mascot cut-outs, the sugar textures and the neon mascot.

## Build commands

- `node render.mjs [prefix]`: renders 600 dpi print PNGs with bleed into `out/`.
- `python3 preview.py`: writes round-cornered previews.
- `python3 sheet.py`: makes contact sheets.
- `python3 page.py`: builds the review page.

## Sources

Archival plates are in `src/plates/` (public domain or CC0), with details in `src/plates/sources.json`. They come from:

- Library of Congress (Detroit Publishing Co.)
- The Met
- Cleveland Museum of Art
- Wellcome Collection (Bentley & Trimen)
- Merian, via the Biodiversity Heritage Library

For print, replace the logo cut-outs with the shop's original logo file.

## v3 · mascot hero set (current)

The mascot is the hero of every card, remade in nine art processes, each at C / GR / SR.

- `hero.py [name…]` builds the art layers in `art/h-*` from `art/mascot.png`: dust (5 powders), chrome / gold / holo, glass, patent, riso, flash, royal (mascot in the 1901 Royal St. photochrom), ukiyo (woodblock mascot in Hokusai's tea fields).
- `hero.html?d=dust|neon|chrome|glass|patent|royal|ukiyo|flash|riso&t=C|GR|SR&i=<item>&p=<powder>` is the card template.
- `node render.mjs hero-` renders them to `out/`, then `python3 preview.py` and `python3 page.py` for the review page in `page/`.

## v4 · orange round (current lead)

- `orange.py [riso pop cut lino]` builds `art/h-o-*`: two-drum riso mascots in five second inks, pop-art mascot, flat screenprint cut-outs (cream, navy-engraved, orange, black) and a linocut in orange, cream and gold.
- `hero.html?d=riso2|pop|poster|crate|sun|lino` are the new directions; `node render.mjs or-` renders them.
