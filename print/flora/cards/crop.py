# Crop each plate to the part that sits in the card's art window (152 x 95 pt), then make its foil mask.
import os, subprocess
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
CROPS = {  # file: (x0, y0, x1, y1) as fractions of the plate
  'c-grasset-thistle':    (0.10, 0.06, 0.96, 0.52),
  'mr-passe-thistle':     (0.09, 0.11, 0.93, 0.90),
  'gr-gart-thistle':      (0.08, 0.03, 0.92, 0.58),
  'ur-seder-thistle':     (0.13, 0.11, 0.86, 0.47),
  'sr-crane-thistle':     (0.391, 0.206, 0.859, 0.42),
  'alt-wellcome-thistle': (0.12, 0.10, 0.96, 0.58),
  'evt-ehret-magnolia':   (0.06, 0.04, 0.96, 0.62),
}
# retouch: paper-coloured patches over book text that falls inside a crop (fractions of the crop)
CLEAN = {
         'sr-crane-thistle': [(0.0, 0.0, 0.10, 0.68), (0.75, 0.50, 1.0, 0.80)]}
from PIL import ImageDraw, ImageFilter
for n, (a, b, c, d) in CROPS.items():
    im = Image.open(f'plates/{n}.jpg').convert('RGB'); W, H = im.size
    im = im.crop((int(a * W), int(b * H), int(c * W), int(d * H)))
    for (p, q, r, t) in CLEAN.get(n, []):
        w, h = im.size; box = (int(p * w), int(q * h), int(r * w), int(t * h))
        # sample the paper just outside the patch, so the fill matches the page tone
        y2 = min(h - 1, box[3] + 12); strip = im.crop((box[0], y2 - 8, box[2], y2)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
        patch = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), strip)
        m = Image.new('L', patch.size, 0); ImageDraw.Draw(m).rectangle((8, 8, patch.size[0] - 8, patch.size[1] - 8), 255)
        im.paste(patch, box[:2], m.filter(ImageFilter.GaussianBlur(6)))
    im.thumbnail((2600, 2600), Image.LANCZOS); im.save(f'crops/{n}.jpg', quality=92)
    print(n, im.size)
subprocess.run(['python3', '../../art-board/tools/linemask.py', 'crops', 'masks'], env={**os.environ, 'MAXPX': '1800'}, check=True)
