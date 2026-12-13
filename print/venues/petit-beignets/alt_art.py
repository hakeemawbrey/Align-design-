# Art for the alternate directions in cards.html: photochrom-tinted New Orleans, the Vietnamese plate cut out
# (cobalt and iron-red), and gold / pearl leaf prints of the tea plant and sugar cane.
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = lambda n: np.asarray(Image.open(f'src/plates/{n}.jpg').convert('RGB'))
def crop(a, f): H, W = a.shape[:2]; x0, y0, x1, y1 = f; return a[int(y0*H):int(y1*H), int(x0*W):int(x1*W)]
def fit(a, m=2200):
    k = m / max(a.shape[:2]); return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else a

# 1. photochrom: a hand-coloured look on the B/W glass negatives. Luminance through a warm ramp, blue in the sky,
#    green in the dark-mid foliage band, a little pink in the brightest walls
def photochrom(a):
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    g = np.clip((g - np.percentile(g, 1)) / (np.percentile(g, 99.5) - np.percentile(g, 1)), 0, 1)
    H, W = g.shape; yy = np.linspace(0, 1, H)[:, None]
    ramp = np.array([[34, 26, 22], [92, 70, 48], [170, 128, 82], [224, 186, 132], [250, 238, 214]], np.float32)
    x = g*4; i = np.clip(x.astype(int), 0, 3); t = (x - i)[..., None]
    col = ramp[i]*(1 - t) + ramp[i + 1]*t
    sky = np.clip((g - .62)/.25, 0, 1) * np.clip((.42 - yy)/.3, 0, 1)
    sky = cv2.GaussianBlur(sky, (0, 0), 6)[..., None]
    col = col*(1 - sky*.85) + np.array([132, 176, 212], np.float32)*sky*.85*(.75 + .35*g[..., None])
    tex = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), 3)
    leaf = np.clip((tex - .02)*18, 0, 1) * np.clip(1 - np.abs(g - .38)/.22, 0, 1) * np.clip((yy - .25)/.2, 0, 1)
    leaf = cv2.GaussianBlur(leaf, (0, 0), 4)[..., None]
    col = col*(1 - leaf*.6) + np.array([86, 118, 62], np.float32)*leaf*.6*(.8 + .6*g[..., None])
    return col.clip(0, 255).astype(np.uint8)
royal = fit(crop(P('nola-royal-street'), (0.06, 0.08, 0.92, 0.80)))
Image.fromarray(photochrom(royal)).save('art/p-nola.jpg', quality=90)
jack = fit(crop(P('nola-jackson-square'), (0.06, 0.10, 0.94, 0.85)))
Image.fromarray(photochrom(jack)).save('art/p-nola-block.jpg', quality=90)

# 2. the Vietnamese peony plate, cut out round; and an iron-red glaze copy (the blue hue turned to rust)
a = P('viet-peony-plate')
cx, cy, r = 1995, 1550, 1195    # measured on the photo: the plate is round and square-on
sq = cv2.resize(a[cy - r:cy + r, cx - r:cx + r], (1800, 1800), interpolation=cv2.INTER_AREA)
Image.fromarray(sq).save('art/p-viet.jpg', quality=90)
hsv = cv2.cvtColor(sq, cv2.COLOR_RGB2HSV).astype(np.int32)
blue = (hsv[..., 0] > 95) & (hsv[..., 0] < 130) & (hsv[..., 1] > 35)
hsv[..., 0] = np.where(blue, 8, hsv[..., 0]); hsv[..., 1] = np.where(blue, np.clip(hsv[..., 1]*1.25, 0, 255), hsv[..., 1])
Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)).save('art/p-viet-red.jpg', quality=90)
print('plate', int(cx), int(cy), int(r))

# 3. leaf prints: the plate's ink lines as gold (or pearl) on transparent
def lines(a, m=2000):
    a = fit(a, m); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    paper = cv2.GaussianBlur(cv2.dilate(g, np.ones((9, 9), np.uint8)), (0, 0), 12)
    d = np.clip((paper - g) / np.maximum(paper, .2), 0, 1); lo, hi = np.percentile(d, [55, 98.5])
    al = np.clip((d - lo)/(hi - lo + 1e-6), 0, 1)**.6
    for (x0, y0, x1, y1) in []: pass
    return al
def leaf(al, stops):
    H, W = al.shape; t = ((np.arange(W)[None, :]*.8 + np.arange(H)[:, None]*.6) / (W*.8 + H*.6))*3 % 1
    st = np.array([s for s in stops], np.float32); x = t*(len(st) - 1); i = np.clip(x.astype(int), 0, len(st) - 2); f = (x - i)[..., None]
    rgb = st[i]*(1 - f) + st[i + 1]*f
    return np.dstack([rgb.clip(0, 255), al*255]).astype(np.uint8)
GOLD = [(168, 123, 38), (226, 180, 80), (255, 240, 189), (232, 189, 90), (181, 134, 46), (246, 215, 132), (255, 247, 214), (208, 158, 60), (168, 123, 38)]
PEARL = [(214, 196, 240), (255, 236, 246), (255, 248, 230), (214, 232, 255), (255, 255, 255), (232, 214, 255), (255, 222, 238), (214, 196, 240)]
def labels_off(al, boxes):
    H, W = al.shape
    for (x0, y0, x1, y1) in boxes: al[int(y0*H):int(y1*H), int(x0*W):int(x1*W)] = 0
    return al
tea = labels_off(lines(crop(P('tea-camellia-thea'), (0.04, 0.03, 0.82, 0.92))), [(0, .93, 1, 1), (.62, 0, 1, .2)])
Image.fromarray(leaf(tea, GOLD)).save('art/g-tea.png', optimize=True)
Image.fromarray(leaf(tea, PEARL)).save('art/g-tea-pearl.png', optimize=True)
cane = lines(crop(P('sugar-cane-bentley'), (0.0, 0.0, 1.0, 1.0)), 2200)
Image.fromarray(leaf(cane, GOLD)).save('art/g-sugar.png', optimize=True)
print('leaf prints')
