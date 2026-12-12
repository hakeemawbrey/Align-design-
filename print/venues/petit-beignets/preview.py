"""Trimmed, round-cornered previews (9 pt die-cut radius, like the house sets) of the 600 dpi print files."""
import sys
from PIL import Image, ImageDraw
from pathlib import Path
D = Path(__file__).parent; O = D/'out'; V = D/'preview'; V.mkdir(exist_ok=True)
B, RAD = 75, 75   # 9 pt bleed, 9 pt corner radius, at 600 dpi
def trim(name):
    im = Image.open(O/f'{name}.png').convert('RGBA'); im = im.crop((B, B, im.width-B, im.height-B))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width-1, im.height-1), RAD, fill=255); im.putalpha(m); return im
if __name__ == '__main__':
    for p in sorted(O.glob('*.png')):
        t = trim(p.stem); t.thumbnail((760, 1060), Image.LANCZOS); t.save(V/f'{p.stem}.png', optimize=True)
    print('previews', len(list(V.glob('*.png'))))
