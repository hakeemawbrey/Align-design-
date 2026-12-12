# Petit Beignets · venue date card pilot

Pilot date cards for Petit Beignets & Tapioca (22490 State Hwy 249, Ste A, NW Houston).

- `cards.html?d=<dir>&t=C|R|FA|S&i=<item>`: one card per URL.
  - Directions: pop (Sugar Rush), ticket (Order Ticket / Golden Ticket), move (Special Move), duo (Two Cultures), map (Date Spot), box (Pastry Box).
  - Items: beignet, matcha, boba, banhmi, sugar (the secret card).
- `node render.mjs [prefix]` renders 600 dpi print PNGs with bleed into `out/`.
- `python3 preview.py` writes trimmed, round-cornered previews to `preview/`.
- `python3 sheet.py sheet.jpg name...` makes a contact sheet.
- `prep.py` builds `art/` from the logo screenshots in `src/`: the logo, mascot and badge cut-outs, plus the powdered-sugar textures.
- The matcha, boba and bánh mì characters (`art/*.svg`) are original and drawn in the mascot's style.
- `page/index.html` is the design review page.

For print, replace `src/` with the shop's original logo file. The current cut-outs come from an Instagram screenshot.
