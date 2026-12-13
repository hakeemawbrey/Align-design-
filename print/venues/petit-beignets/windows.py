# Art windows for the house frame: crop each plate to the window (152 x 95 pt), make its line mask, then draw
# each finish with the Pantheon art board's own CSS (print/art-board/index.html), as print/flora/cards/windows.py does.
# python3 windows.py && node windows.mjs
import re, base64, os, subprocess
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
CROPS = {  # name: (plate, (x0, y0, x1, y1) as fractions)
  'royal':    ('nola-royal-street',      (0.06, 0.08, 0.92, 0.764)),
  'market':   ('nola-french-market',     (0.05, 0.22, 0.95, 0.927)),
  'jackson':  ('nola-jackson-square',    (0.06, 0.10, 0.94, 0.799)),
  'balcony':  ('nola-balcony-watercolor', (0.03, 0.30, 0.90, 0.735)),
  'hokusai':  ('tea-hokusai-katakura',   (0.02, 0.03, 0.98, 0.97)),
  'cassava':  ('cassava-merian-pl4',     (0.05, 0.45, 0.95, 0.815)),
  'coffee':   ('coffee-coffea-bentley',  (0.00, 0.08, 1.00, 0.489)),
  'bird':     ('viet-bird-bamboo-dish',  (0.15, 0.20, 0.85, 0.783)),
  'thea':     ('tea-camellia-thea',      (0.08, 0.08, 0.95, 0.416)),
  'cane':     ('sugar-cane-bentley',     (0.00, 0.15, 1.00, 0.95)),
}
def tone(im, name):  # the B/W glass negatives: warm them to a sepia so they sit in the orange frame
    if not name in ('royal', 'market', 'jackson'): return im
    g = np.asarray(im.convert('L')).astype(np.float32)/255
    g = np.clip((g - np.percentile(g, 1)) / (np.percentile(g, 99.5) - np.percentile(g, 1)), 0, 1)
    lo, mid, hi = np.array([38, 22, 12]), np.array([168, 112, 64]), np.array([250, 236, 210])
    a = g[..., None]; c = np.where(a < .55, lo + (mid - lo)*(a/.55), mid + (hi - mid)*((a - .55)/.45))
    return Image.fromarray(c.clip(0, 255).astype(np.uint8))
for n, (pl, (a, b, c, d)) in CROPS.items():
    im = Image.open(f'src/plates/{pl}.jpg').convert('RGB'); W, H = im.size
    im = tone(im.crop((int(a*W), int(b*H), int(c*W), int(d*H))), n); im.thumbnail((2600, 2600), Image.LANCZOS)
    im.save(f'crops/{n}.jpg', quality=92); print(n, im.size)
subprocess.run(['python3', '../../art-board/tools/linemask.py', 'crops', 'masks'], env={**os.environ, 'MAXPX': '1800'}, check=True)

MASK = lambda n: 'data:image/png;base64,' + base64.b64encode(open(f'masks/{n}.png', 'rb').read()).decode()
css = re.search(r'<style>(.*?)</style>', open('../../art-board/index.html', encoding='utf-8').read(), re.S).group(1)
WIN = [  # (output, crop, finish, focal point)
  ('place-C', 'royal', 'print', '50% 45%'), ('place-MR', 'market', 'silver', '50% 50%'), ('place-GR', 'jackson', 'gold', '50% 50%'),
  ('place-UR', 'balcony', 'pearl', '50% 50%'), ('place-SR', 'royal', 'goldpaper', '50% 45%'),
  ('beignet-C', 'market', 'print', '50% 55%'), ('matcha-C', 'hokusai', 'print', '50% 50%'), ('tapioca-C', 'cassava', 'print', '50% 50%'),
  ('coffee-C', 'coffee', 'print', '50% 40%'), ('banhmi-C', 'bird', 'print', '50% 50%'), ('matcha-GR', 'thea', 'gold', '50% 50%'),
  ('sugar-SR', 'cane', 'goldpaper', '50% 50%'),
]
html = ['<!doctype html><meta charset="utf-8"><style>', css,
        'body{margin:0;background:transparent} .card{width:220px;height:308px;position:relative;box-shadow:none;background:none}</style><body>']
for name, crop, fx, fp in WIN:
    html.append(f'<div class="card fx-{fx}" id="{name}" style="--edge:#ffc69aaa"><div class="art">'
                f'<div class="fi" style="--fp:{fp}"><img src="crops/{crop}.jpg">'
                f'<div class="foil" style="-webkit-mask-image:url({MASK(crop)});mask-image:url({MASK(crop)})"></div></div>'
                f'<div class="grain"></div><div class="edge"></div></div></div>')
open('window.html', 'w', encoding='utf-8').write('\n'.join(html))
print(len(WIN), 'windows')
