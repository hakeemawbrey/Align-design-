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

R = rays()
# C: orange sunburst, cream sticker edge
bg = ramp(R*.8 + (1 - rad)*.2, [[226, 98, 28], [244, 132, 52], [255, 176, 96]])
save(vignette(place(bg, np.array([255, 246, 228], np.float32))), 'C')
# MR: silver rays on cocoa, silver edge
sil = ramp((xx/W*.6 + yy/H*.4)*2.4 % 1, [[150, 150, 158], [236, 238, 244], [170, 172, 182], [255, 255, 255], [150, 150, 158]])
bg = ramp((1 - rad)*.6, [[34, 18, 10], [74, 38, 18]])*(1 - R[..., None]*.55) + sil*R[..., None]*.55
save(vignette(place(bg, sil)), 'MR')
# GR: gold rays on deep orange-brown, gold edge
gold = ramp((xx/W*.7 + yy/H*.5)*2.2 % 1, [[168, 116, 42], [247, 220, 143], [185, 133, 49], [255, 239, 181], [168, 116, 42]])
bg = ramp((1 - rad), [[90, 30, 8], [190, 82, 22]])*(1 - R[..., None]*.6) + gold*R[..., None]*.6
save(vignette(place(bg, gold, 30)), 'GR')
# UR: pearl, a soft iridescent burst, pearl edge
pearl = ramp(((ang/np.pi + 1)/2*3 + rad*.8) % 1, [[255, 214, 236], [214, 246, 255], [255, 246, 196], [214, 255, 226], [255, 220, 200], [232, 214, 255], [255, 214, 236]])
bg = ramp(R*.6 + (1 - rad)*.4, [[240, 120, 46], [255, 170, 100]])*.55 + pearl*.45
save(vignette(place(bg, pearl, 30), .25), 'UR')
# SR: gold-stamped logo on cream, faint orange rays
def stamp(rgb, a):
    lum = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    g = ramp(np.clip(lum**1.8*.95 + (xx/W)*.12, 0, 1), [[70, 40, 8], [168, 116, 42], [232, 196, 110], [255, 239, 181], [255, 250, 226]])
    return g
bg = ramp(R*.25 + (1 - rad)*.2, [[246, 232, 206], [252, 242, 222], [255, 220, 180]])
save(vignette(place(bg, gold, 22, logo_rgb=stamp, shadow=.25), .18), 'SR')
# menu commons: the orange burst with the item's own accent in the alternate rays
for n, acc in [('beignet', [255, 236, 200]), ('matcha', [128, 176, 92]), ('tapioca', [164, 120, 200]), ('coffee', [110, 62, 34]), ('banhmi', [214, 66, 48]), ('sugar', [255, 255, 255])]:
    bg = np.array([236, 112, 36], np.float32)*(1 - R[..., None]*.55) + np.array(acc, np.float32)*R[..., None]*.55
    bg = bg*(.88 + .12*(1 - rad))[..., None]
    save(vignette(place(bg, np.array([255, 246, 228], np.float32))), n)
