"""Contact sheets of the previews: python3 sheet.py out.jpg dir1 dir2 ..."""
import sys
from PIL import Image
out, ds = sys.argv[1], sys.argv[2:]
fs = [f'preview/{d}-{t}.png' for d in ds for t in ['C', 'R', 'FA']]
S = Image.new('RGB', (len(fs)*420, 580), (239, 233, 250))
for i, f in enumerate(fs):
    im = Image.open(f); im.thumbnail((405, 565)); S.paste(im, (i*420+6, 6), im)
S.save(out, quality=85)
