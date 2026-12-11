"""Art for the six Flora directions: crops from the plates, plus the pieces we make from them
(silver etching, cyanotype photogram, sun-print ghost, gold-leaf wild man)."""
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance, ImageDraw
from pathlib import Path
D = Path(__file__).parent; PL = D/'../cards/plates'; A = D/'art'; A.mkdir(exist_ok=True)
Image.MAX_IMAGE_PIXELS = None

def crop(name, box, out, maxw=2200, q=90):
    im = Image.open(PL/f'{name}.jpg').convert('RGB'); w, h = im.size
    im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    if im.width > maxw: im = im.resize((maxw, int(im.height*maxw/im.width)), Image.LANCZOS)
    im.save(A/out, quality=q); return im

# 1 WILD: the hand-coloured Gart thistle page (1485) and Master E.S.'s wild man (1460s)
crop('gr-gart-thistle', (0.22, 0.08, 0.82, 0.66), 'wild-gart-plant.jpg')
crop('gr-gart-thistle', (0.04, 0.04, 0.96, 0.90), 'wild-gart-page.jpg')
mes = crop('mes-wildman-thistle', (0.015, 0.015, 0.985, 0.975), 'wild-mes.jpg')
# vellum version: lift the grey plate paper to warm vellum, keep the ink
g = np.asarray(ImageOps.grayscale(mes), float)/255
ink = np.clip((0.82-g)/0.62, 0, 1)**0.9
vel = np.array([239, 226, 196], float); inkc = np.array([38, 26, 18], float)
rgb = vel*(1-ink[..., None]) + inkc*ink[..., None]
Image.fromarray(rgb.astype('uint8')).save(A/'wild-mes-vellum.jpg', quality=90)
WILD_INK = ink

# 2 FLEURS ANIMEES: Grandville's thistle and her donkey suitor (1847)
crop('grandville-chardon', (0.105, 0.075, 0.955, 0.705), 'fleurs-scene.jpg')
crop('grandville-chardon', (0.47, 0.19, 0.86, 0.67), 'fleurs-lady.jpg')

# 3 NOIR: Blery's large thistle (1843) and Redon's saint (1891)
bl = crop('blery-large-thistle', (0.165, 0.155, 0.825, 0.795), 'noir-blery.jpg')
g = np.asarray(ImageOps.grayscale(bl), float)/255
lo, hi = np.percentile(g, 3), np.percentile(g, 92)
a = np.clip((hi-g)/(hi-lo), 0, 1)**0.8
Image.fromarray((a*255).astype('uint8')).save(A/'noir-blery-ink.png')    # silver foil mask: the etched lines
def foil(alpha, stops, out, k=1.0):
    h, w = alpha.shape; y, x = np.mgrid[0:h, 0:w]; t = ((x/w*0.8+y/h*0.6)*k) % 1
    st = np.array(stops, float); pos = np.linspace(0, 1, len(st))
    rgb = np.stack([np.interp(t, pos, st[:, c]) for c in range(3)], -1)
    Image.fromarray(np.dstack([rgb, alpha*255]).astype('uint8'), 'RGBA').save(A/out)
SILVER = [[120, 124, 134], [222, 226, 233], [150, 154, 164], [248, 249, 252], [130, 134, 144], [205, 210, 220], [120, 124, 134]]
GOLD = [[150, 104, 32], [228, 184, 92], [255, 236, 170], [214, 164, 66], [160, 112, 36], [244, 210, 128], [150, 104, 32]]
foil(a, SILVER, 'noir-blery-silver.png', 1.6)
crop('redon-saint-thistle', (0.215, 0.185, 0.795, 0.808), 'noir-redon.jpg')

# 4 WALLPAPER: Milesi's thistle textile plate for Grasset (1896)
crop('milesi-thistle-pattern', (0.125, 0.112, 0.655, 0.566), 'paper-plum.jpg', maxw=2400)
crop('milesi-thistle-pattern', (0.295, 0.582, 0.83, 0.915), 'paper-gold.jpg', maxw=2400)
crop('milesi-thistle-pattern', (0.683, 0.112, 0.838, 0.566), 'paper-strip.jpg', maxw=900)
crop('milesi-thistle-pattern', (0.128, 0.582, 0.282, 0.948), 'paper-red.jpg', maxw=900)

# 5 SUN PRINT: a photogram of Verneuil's milk thistle (1903): the leaf and the flower head as silhouettes
import cv2
def silhouette(box):
    """the leaf alone: blue-grey or dark pixels, largest connected shape, holes filled"""
    im = Image.open(PL/'verneuil-milk-thistle.jpg').convert('RGB'); w, h = im.size
    im = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
    c = np.asarray(im, float); r, g_, b = c[..., 0], c[..., 1], c[..., 2]; lum = c.mean(-1)
    m = (((b-r) > 6) & (lum < 215)) | (lum < 95)
    m = cv2.morphologyEx(m.astype('uint8')*255, cv2.MORPH_CLOSE, np.ones((5, 5), 'uint8'))
    thin = cv2.subtract(m, cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((6, 6), 'uint8')))   # the plate's ruled panel lines
    lines = cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((70, 1), 'uint8')) | cv2.morphologyEx(thin, cv2.MORPH_OPEN, np.ones((1, 70), 'uint8'))
    m = cv2.subtract(m, cv2.dilate(lines, np.ones((7, 7), 'uint8')))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1+np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == k).astype('uint8')*255
    return Image.fromarray(m).filter(ImageFilter.MedianFilter(3))
leaf = silhouette((0.125, 0.105, 0.37, 0.595))
W, H = 2000, 2730
canvas = Image.new('L', (W, H), 0)
def put(scale_h, rot, xy, flip=False):
    l = leaf.transpose(Image.FLIP_LEFT_RIGHT) if flip else leaf
    l = l.resize((int(l.width*scale_h/l.height), scale_h), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
    canvas.paste(255, (xy[0]-l.width//2, xy[1]-l.height//2), l)
put(2500, -10, (1080, 1420))
put(1300, 38, (380, 2200), flip=True)
put(1000, -48, (1720, 480), flip=True)
canvas.save(A/'sun-mask.png')
rng = np.random.default_rng(3)
def cyan(mask, ghost=False):
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(2.2)), float)/255           # light bleeds a little under the leaf edge
    y, x = np.mgrid[0:H, 0:W]
    coat = 0.84+0.16*np.asarray(Image.fromarray((rng.random((H//40, W//40))*255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)), float)/255
    coat = (coat-coat.min())/(coat.max()-coat.min())*0.2+0.8
    edge = np.minimum.reduce([x, y, W-1-x, H-1-y]).astype(float)
    brush = np.clip((edge-30-60*np.asarray(Image.fromarray((rng.random((H//60, 6))*255).astype('uint8')).resize((W, H), Image.BICUBIC), float)/255)/60, 0, 1)
    dens = coat*brush*(1-m*0.93)
    grain = rng.normal(0, 0.035, (H, W))
    blue = np.array([20, 52, 120], float); paper = np.array([244, 240, 228], float)
    if ghost: blue = np.array([228, 226, 222], float)
    dens = np.clip(dens+grain*dens, 0, 1)
    rgb = paper*(1-dens[..., None]) + blue*dens[..., None]
    return Image.fromarray(rgb.astype('uint8'))
cyan(canvas).save(A/'sun-cyan.jpg', quality=90)
cyan(canvas, ghost=True).save(A/'sun-ghost.jpg', quality=90)

# 6 FIELD: Sargent's thistles (1883-89)
im = Image.open(PL/'sargent-thistles.jpg').convert('RGB'); w, h = im.size
tw = int(h*0.733); x0 = int(w*0.30)
im.crop((x0, 0, x0+tw, h)).save(A/'field-tall.jpg', quality=90)
im.save(A/'field-wide.jpg', quality=90)
foil(np.clip(WILD_INK*1.15, 0, 1), GOLD, 'wild-mes-gold.png', 1.3)
print('ok', sorted(p.name for p in A.iterdir()))
