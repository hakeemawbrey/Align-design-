# Flora: the plant set

Research and art library for the plant-themed zodiac card set.

- `catalog/` — one JSON per research pass (`folio` botanical books, `herbal` herbals and nature prints,
  `east` Japan and China, `ornament` decorative art), each record with source page, full-res image URL and licence.
  `*-leads.json` are finds not yet downloaded. `lore.json` is the sign-to-plant research with quoted sources;
  `ideas.md` covers card finishes, costs and mechanics.
- `board/` — the art board page (published as the "Flora Art Board" artifact): ladder, plants, catalog, ideas, rights.
- `scripts/` — rebuild the board from the catalogs. The full-size images (about 240 MB) are not committed;
  every record's `image_url` points back to the museum file.
