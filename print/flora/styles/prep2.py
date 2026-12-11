"""Art for directions 7-12: Celestial, Woodblock, Breakout (Fuchs), Kaleidoscope, Crest, Bloom."""
import numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter, ImageDraw
from pathlib import Path
D = Path(__file__).parent; PL = D/'../cards/plates'; CR = D/'../cards/crops'; A = D/'art'
Image.MAX_IMAGE_PIXELS = None
def load(n, box=None):
    im = Image.open(PL/f'{n}.jpg').convert('RGB')
    if box: w, h = im.size; im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    return im
def ink_of(im, lo=None, hi=None, gamma=1.0):
    g = np.asarray(ImageOps.grayscale(im), float)
    lo = np.percentile(g, 2) if lo is None else lo; hi = np.percentile(g, 60) if hi is None else hi
    return np.clip((hi-g)/(hi-lo), 0, 1)**gamma
def tint(alpha, rgb, out):
    h, w = alpha.shape; Image.fromarray(np.dstack([np.full((h, w, 3), rgb, 'uint8'), (alpha*255).astype('uint8')]), 'RGBA').save(A/out)
def foil(alpha, stops, out, k=1.3):
    h, w = alpha.shape; y, x = np.mgrid[0:h, 0:w]; t = ((x/w*0.8+y/h*0.6)*k) % 1
    st = np.array(stops, float); pos = np.linspace(0, 1, len(st)); rgb = np.stack([np.interp(t, pos, st[:, c]) for c in range(3)], -1)
    Image.fromarray(np.dstack([rgb, alpha*255]).astype('uint8'), 'RGBA').save(A/out)
GOLD = [[150, 104, 32], [228, 184, 92], [255, 236, 170], [214, 164, 66], [160, 112, 36], [244, 210, 128], [150, 104, 32]]
PEARL = [[214, 200, 255], [196, 246, 236], [255, 222, 240], [236, 236, 255], [200, 232, 255], [255, 240, 214], [214, 200, 255]]
def keep_main(a, thr=0.25, grow=9, min_area=0.002):
    m = (a > thr).astype('uint8'); md = cv2.dilate(m, np.ones((grow, grow), 'uint8'))
    n, lab, st, _ = cv2.connectedComponentsWithStats(md)
    big = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > min_area*a.size]
    keep = np.isin(lab, [1+np.argmax(st[1:, cv2.CC_STAT_AREA])] + big[:0])
    return a*keep

# 7 CELESTIAL: Sibly's celestial man, head and shoulders (Aries rules the head)
load('sibly-zodiac-man', (0.19, 0.0, 0.81, 0.37)).save(A/'cel-head.jpg', quality=90)

# 8 WOODBLOCK: the Ming famine-herbal thistle
ming = load('ming-thistle', (0.33, 0.285, 0.905, 0.885)); ming.save(A/'wood-plant.jpg', quality=90)
load('ming-thistle', (0.0, 0.035, 1.0, 0.975)).save(A/'wood-page.jpg', quality=90)
a = ink_of(ming, hi=150, gamma=1.2); a = keep_main(a, grow=25)
tint(a, (176, 38, 30), 'wood-vermilion.png'); foil(a, GOLD, 'wood-gold.png'); tint(a, (22, 18, 16), 'wood-ink.png')

# 9 BREAKOUT: Fuchs's distaff thistle, 1542, cut free of the page so it can grow out of its window
fu = load('fuchs-atractylis', (0.10, 0.0, 0.78, 0.955))
a = ink_of(fu, hi=175, gamma=0.9); a = keep_main(a, thr=0.35, grow=15)
h, w = a.shape; s = 2600/h; a = cv2.resize(a, (int(w*s), 2600), interpolation=cv2.INTER_AREA)
a = np.clip(cv2.dilate(a.astype('float32'), np.ones((4, 4), 'uint8'))*1.25, 0, 1)   # woodcut lines thick enough to read at card size
tint(a, (40, 30, 22), 'fuchs-ink.png'); foil(a, GOLD, 'fuchs-gold.png'); foil(a, PEARL, 'fuchs-pearl.png', 1.8)

# 10 KALEIDOSCOPE: twelve mirrored folds (one per sign) of Seder's thistle plate
src = np.asarray(Image.open(CR/'ur-seder-thistle.jpg').convert('RGB'), float)
def kaleido(src, c, R, N=12, S=2200, phi=0.0):
    """a true mirror kaleidoscope: one wedge of the plate, reflected twelve times"""
    y, x = np.mgrid[0:S, 0:S]; cx = cy = S/2
    r = np.hypot(x-cx, y-cy)/(S/2); th = (np.arctan2(y-cy, x-cx)+np.pi) % (2*np.pi)
    wedge = 2*np.pi/N; t = th % wedge; t = np.where((th//wedge) % 2 == 1, wedge-t, t)
    u = c[0]+R*r*np.cos(t+phi); v = c[1]+R*r*np.sin(t+phi)
    out = cv2.remap(src.astype('float32'), u.astype('float32'), v.astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out, r
gsrc = np.asarray(Image.open(CR/'c-grasset-thistle.jpg').convert('RGB'), float); gh, gw = gsrc.shape[:2]
k, r = kaleido(gsrc, (gw*0.35, gh*0.35), gh*0.60, phi=1.0)
ssrc = np.asarray(Image.open(CR/'ur-seder-thistle.jpg').convert('RGB'), float); sh_, sw_ = ssrc.shape[:2]
ks, _ = kaleido(ssrc, (sw_*0.25, sh_*0.45), sh_*0.50, phi=0.0)
k2, _ = kaleido(ssrc, (sw_*0.20, sh_*0.60), sh_*0.45, phi=2.0)
Image.fromarray(np.clip(k2, 0, 255).astype('uint8')).save(A/'kal-seder.jpg', quality=90)
mask = np.clip((1-r)*40, 0, 1)
Image.fromarray(np.clip(k, 0, 255).astype('uint8')).save(A/'kal-color.jpg', quality=90)
ka = ink_of(Image.fromarray(np.clip(ks, 0, 255).astype('uint8')), gamma=1.1)*mask
foil(ka, PEARL, 'kal-pearl.png', 2.2); foil(ka, GOLD, 'kal-gold.png', 2.0)

# 11 CREST: a three-leaf thistle mon, from the milk-thistle leaf silhouette
leaf = Image.open(A/'sun-mask.png')  # reuse the photogram leaf: cut the single big leaf back out
lm = np.asarray(leaf) > 128
n, lab, st, _ = cv2.connectedComponentsWithStats(lm.astype('uint8'))
k1 = 1+np.argmax(st[1:, cv2.CC_STAT_AREA]); x0, y0, ww, hh = st[k1, :4]
solid = ((lab == k1)*255).astype('uint8'); cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
solid = cv2.drawContours(np.zeros_like(solid), cs, -1, 255, -1)    # fill the vein holes: a crest is a flat shape
one = Image.fromarray(solid).crop((x0, y0, x0+ww, y0+hh))
one = one.rotate(10, expand=True, resample=Image.BICUBIC)   # undo the photogram tilt so the leaf points up
bb = one.getbbox(); one = one.crop(bb)
S = 2000; mon = Image.new('L', (S, S), 0)
L = one.resize((int(one.width*900/one.height*1.25), 900), Image.LANCZOS)
for ang in (0, 120, 240):
    layer = Image.new('L', (S, S), 0); layer.paste(L, (S//2-L.width//2, S//2-L.height+40))
    mon = Image.fromarray(np.maximum(np.asarray(mon), np.asarray(layer.rotate(ang, center=(S//2, S//2), resample=Image.BICUBIC))))
d = ImageDraw.Draw(mon); d.ellipse((S//2-150, S//2-150, S//2+150, S//2+150), fill=255)   # the flower head at the centre
d.ellipse((S//2-95, S//2-95, S//2+95, S//2+95), fill=0)
for i in range(16):
    t = i/16*2*np.pi; d.line((S//2+60*np.cos(t), S//2+60*np.sin(t), S//2+140*np.cos(t), S//2+140*np.sin(t)), fill=0, width=14)
ring = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(ring); dr.ellipse((20, 20, S-20, S-20), fill=255); dr.ellipse((110, 110, S-110, S-110), fill=0)
inner = Image.new('L', (S, S), 0); ImageDraw.Draw(inner).ellipse((130, 130, S-130, S-130), fill=255)
mon = Image.fromarray(np.maximum(np.minimum(np.asarray(mon), np.asarray(inner)), np.asarray(ring)))
mon.save(A/'crest-mask.png')
ma = np.asarray(mon, float)/255
tint(ma, (28, 44, 92), 'crest-indigo.png'); tint(ma, (246, 240, 226), 'crest-white.png'); foil(ma, GOLD, 'crest-gold.png', 1.5)
# a katagami-style repeat of small crests for the full art
T = 520; tile = Image.new('L', (T*2, T*2), 0); sm = mon.resize((T-70, T-70), Image.LANCZOS)
for (x, y) in [(35, 35), (T+35, 35), (T//2+35, T+35), (-T//2+35, T+35), (T+T//2+35, T+35)]: tile.paste(sm, (x, y), sm)
ta = np.asarray(tile, float)/255; tint(ta, (236, 230, 214), 'crest-tile-white.png')

# 12 BLOOM: Verneuil's coloured thistle study from the Grasset plate
Image.open(CR/'c-grasset-thistle.jpg').convert('RGB').save(A/'bloom-plate.jpg', quality=90)
print('ok')
