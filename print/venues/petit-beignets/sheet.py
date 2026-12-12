"""Contact sheet of previews: python3 sheet.py out.jpg name1 name2 ..."""
import sys
from PIL import Image
out, ns = sys.argv[1], sys.argv[2:]
S = Image.new('RGB', (len(ns)*420, 580), (241, 230, 216))
for i, n in enumerate(ns):
    im = Image.open(f'preview/{n}.png'); im.thumbnail((405, 565)); S.paste(im, (i*420+6, 6), im)
S.save(out, quality=85)
