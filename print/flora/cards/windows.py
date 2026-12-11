# Build window.html: each Flora art window in each finish, drawn with the Pantheon art board's own CSS
# (print/art-board/index.html), so finishes match the approved Pantheon cards. render_windows.mjs saves them at 600 dpi.
import re, base64
MASK = lambda n: 'data:image/png;base64,' + base64.b64encode(open(f'masks/{n}.png', 'rb').read()).decode()
css = re.search(r'<style>(.*?)</style>', open('../../art-board/index.html', encoding='utf-8').read(), re.S).group(1)
# extra finishes for the Flora ideas: leaf-vein holo on silver, and a glow-in-the-dark night bloom
VEIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='90' height='60' viewBox='0 0 90 60'>"
        "<g fill='none' stroke='white' stroke-width='0.9' opacity='0.9'><path d='M0 30 Q45 26 90 30'/>"
        + ''.join(f"<path d='M{x} 30 Q{x+9} {18 if i%2 else 42} {x+20} {8 if i%2 else 52}'/>" for i, x in enumerate(range(2, 80, 9)))
        + "</g></svg>")
extra = f"""
.fx-silverholo .foil {{ background-image: url("{VEIN}"), var(--silver); background-size: 46px 31px, 260% 260%; background-blend-mode: overlay; }}
.fx-silverholo .art {{ background: #170c36; }}
.fx-silverholo .art::after {{ opacity: 1; background: linear-gradient(115deg, rgba(255,120,200,.35), rgba(120,220,255,.35) 35%, rgba(170,255,170,.3) 55%, rgba(255,230,120,.35) 75%, rgba(200,140,255,.35)); mix-blend-mode: color; }}
.fx-glow .foil {{ background: #c9ffe6; filter: drop-shadow(0 0 2px #7dffc4) drop-shadow(0 0 6px #3fe0a0); }}
.fx-glow .art {{ background: radial-gradient(80% 90% at 50% 50%, #0b2a26, #03100f 70%); }}
.fx-glow .edge {{ --vig: 2, 12, 10; }}
"""
WIN = [  # (output name, crop, finish, focal point, tall?)
  ('C', 'c-grasset-thistle', 'print', '50% 40%', False),
  ('MR', 'mr-passe-thistle', 'silver', '50% 50%', False),
  ('GR', 'gr-gart-thistle', 'gold', '50% 35%', False),
  ('UR', 'ur-seder-thistle', 'pearl', '50% 45%', False),
  ('SR', 'sr-crane-thistle', 'goldpaper', '50% 50%', False),
  ('MRholo', 'mr-passe-thistle', 'silverholo', '50% 50%', False),
  ('GLOW', 'ur-seder-thistle', 'glow', '50% 45%', False),
  ('DAY', 'ur-seder-thistle', 'print', '50% 45%', False),
  ('ALT', 'alt-wellcome-thistle', 'print', '50% 40%', False),
  ('EVT', 'evt-ehret-magnolia', 'print', '50% 30%', False),
  ('EVTGOLD', 'evt-ehret-magnolia', 'gold', '50% 30%', False),
  ('PRINTMR', 'mr-passe-thistle', 'print', '50% 50%', False),
]
html = ['<!doctype html><meta charset="utf-8"><style>', css, extra,
        'body{margin:0;background:transparent} .card{width:220px;height:308px;position:relative;box-shadow:none;background:none}</style><body>']
for name, crop, fx, fp, tall in WIN:
    html.append(f'<div class="card fx-{fx}" id="{name}" style="--edge:#fbc1b1aa"><div class="art">'
                f'<div class="fi{" tall" if tall else ""}" style="--fp:{fp}"><img src="crops/{crop}.jpg">'
                f'<div class="foil" style="-webkit-mask-image:url({MASK(crop)});mask-image:url({MASK(crop)})"></div></div>'
                f'<div class="grain"></div><div class="edge"></div></div></div>')
open('window.html', 'w', encoding='utf-8').write('\n'.join(html))
print(len(WIN), 'windows')
