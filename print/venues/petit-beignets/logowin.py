# The house frame with their logo centred in the art window: one window per rarity, plus menu commons.
# python3 logowin.py  ->  win/logo-*.png (1269 x 798, the house art window at 600 dpi)
import numpy as np, cv2
from PIL import Image
W, H = 1269, 798
logo = np.asarray(Image.open('art/logo.png').convert('RGBA')).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W/2, H/2
ang = np.arctan2(yy - cy, xx - cx); rad = np.hypot(xx - cx, yy - cy)/np.hypot(cx, cy)

def ramp(t, stops):
    st = np.array(stops, np.float32); x = np.clip(t, 0, 1)*(len(st) - 1); i = np.clip(x.astype(int), 0, len(st) - 2); f = (x - i)[..., None]
    return st[i]*(1 - f) + st[i + 1]*f
def rays(n=28, soft=.18):
    r = (np.sin(ang*n/2)*.5 + .5); return np.clip((r - .5)/soft + .5, 0, 1)
def place(bg, ring, ring_px=26, h=.86, logo_rgb=None, shadow=.45):
    s = H*h/logo.shape[0]; L = cv2.resize(logo, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    lh, lw = L.shape[:2]; ox, oy = int(cx - lw/2), int(cy - lh/2 + H*.01)
    a = np.zeros((H, W), np.float32); a[oy:oy + lh, ox:ox + lw] = L[..., 3]/255
    rgb = np.zeros((H, W, 3), np.float32); rgb[oy:oy + lh, ox:ox + lw] = L[..., :3]
    if logo_rgb is not None: rgb = logo_rgb(rgb, a)
    k = np.ones((ring_px, ring_px), np.uint8)
    halo = cv2.GaussianBlur(cv2.dilate((a > .5).astype(np.uint8), k).astype(np.float32), (0, 0), 1.6)
    sh = cv2.GaussianBlur(halo, (0, 0), 14); sh = np.roll(sh, (14, 6), (0, 1))
    out = bg*(1 - sh[..., None]*shadow)
    ringc = ring if callable(ring) is False else ring()
    out = out*(1 - halo[..., None]) + ringc*halo[..., None]
    out = out*(1 - a[..., None]) + rgb*a[..., None]
    return out
def vignette(img, k=.38): return img*(1 - k*np.clip(rad - .35, 0, 1)[..., None]**1.2)
def save(img, n): Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'win/logo-{n}.png', optimize=True); print('win', n)

rng = np.random.default_rng(5)
def specks(dens=.004, blur=.9, big=.0006):
    f = (rng.random((H, W)) < dens).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), blur)*2.2
    b = cv2.dilate((rng.random((H, W)) < big).astype(np.uint8), np.ones((4, 4), np.uint8)).astype(np.float32)
    return np.clip(f + cv2.GaussianBlur(b, (0, 0), 1.2), 0, 1)
def grain(img, k=6): return img + (rng.random((H, W, 1)).astype(np.float32) - .5)*k
def glow(c0, c1, c2):              # smooth radial light behind the logo
    return ramp(np.clip(1 - rad*1.15, 0, 1)**1.3, [c2, c1, c0])
def sheen(stops, tilt=.35):         # one broad, soft light sweep across foil
    t = np.clip((xx/W + yy/H*tilt)/(1 + tilt), 0, 1)
    return ramp(t, stops)
def dust(img, col=(255, 250, 240), k=.75):
    sp = specks()*np.clip(1.15 - rad, .25, 1); return img*(1 - sp[..., None]*k) + np.array(col, np.float32)*sp[..., None]*k

CREAM = np.array([255, 246, 228], np.float32)
# C: warm orange glow, a dusting of powdered sugar
save(vignette(place(grain(dust(glow([255, 170, 92], [240, 122, 42], [176, 70, 18]))), CREAM), .3), 'C')
# MR: satin silver
sil = sheen([[118, 120, 128], [214, 216, 224], [250, 251, 255], [180, 182, 192], [124, 126, 134]])
bg = grain(sil*(.78 + .22*(1 - rad))[..., None] + specks(.0015)[..., None]*60, 5)
save(vignette(place(bg, sil[::-1, ::-1].copy()), .3), 'MR')
# GR: polished gold
gold = sheen([[150, 98, 30], [226, 180, 92], [255, 236, 170], [196, 144, 56], [132, 84, 22]])
bg = grain(gold*(.8 + .2*(1 - rad))[..., None] + specks(.0018)[..., None]*70, 5)
save(vignette(place(bg, gold[::-1, ::-1].copy(), 30), .3), 'GR')
# UR: pearl, a smooth iridescent wash over warm orange
pearl = ramp(np.clip((xx/W*.8 + yy/H*.5)/1.3, 0, 1), [[255, 206, 182], [255, 222, 236], [222, 236, 255], [236, 255, 236], [255, 240, 204], [255, 200, 170]])
bg = grain(glow([255, 178, 112], [246, 140, 70], [214, 100, 40])*.4 + pearl*.6 + specks(.0015)[..., None]*50, 4)
save(vignette(place(bg, pearl[::-1].copy(), 30), .2), 'UR')
# SR: gold-stamped logo on cream, letterpress paper
def stamp(rgb, a):
    lum = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    return ramp(np.clip(lum**1.8*.95 + (xx/W)*.12, 0, 1), [[70, 40, 8], [168, 116, 42], [232, 196, 110], [255, 239, 181], [255, 250, 226]])
bg = grain(glow([255, 250, 236], [248, 236, 212], [232, 214, 184]), 8)
save(vignette(place(bg, gold, 22, logo_rgb=stamp, shadow=.25), .15), 'SR')
# menu commons: the orange glow, washed from one corner with the item's colour, sugar dusting
for n, acc in [('beignet', [255, 214, 160]), ('matcha', [120, 168, 84]), ('tapioca', [156, 112, 196]), ('coffee', [96, 52, 28]), ('banhmi', [208, 60, 44]), ('sugar', [255, 248, 236])]:
    w = np.clip(1 - np.hypot(xx/W - 1.0, yy/H - 1.0)/1.0, 0, 1)**1.1
    bg = glow([255, 166, 88], [238, 118, 40], [180, 72, 20])
    bg = bg*(1 - w[..., None]*.9) + np.array(acc, np.float32)*w[..., None]*.9
    save(vignette(place(grain(dust(bg)), CREAM), .3), n)

# ---- extra windows for the TCG-study variants ----
def setsize(w, h, gcy=None):
    global W, H, yy, xx, cx, cy, ang, rad
    W, H = w, h; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W/2, (H/2 if gcy is None else gcy)
    ang = np.arctan2(yy - cy, xx - cx); rad = np.hypot(xx - cx, yy - cy)/np.hypot(W/2, H/2)
def cbg(): return grain(dust(glow([255, 170, 92], [240, 122, 42], [176, 70, 18])))
setsize(1269, 798); save(vignette(cbg(), .3), 'bg-C')                        # the window with no logo (frame break)
setsize(1400, 798); save(vignette(place(cbg(), CREAM), .3), 'C-wide')         # extended art
setsize(1367, 1967, 1967*.26); save(vignette(cbg(), .25), 'full')             # full art, the whole panel
