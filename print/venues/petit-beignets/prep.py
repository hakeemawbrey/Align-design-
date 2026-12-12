"""Logo art for the Petit Beignets venue cards, lifted from the shop's Instagram post (src/ig-post.png).
For print, swap in the shop's original logo file; these cut-outs are for the design round."""
import numpy as np, cv2
from PIL import Image
im = np.asarray(Image.open('src/ig-post.png').convert('RGB'))[540:1660, 120:1200].copy()
H, W = im.shape[:2]
f = im.astype(int); lum = f.mean(2); sat = f.max(2) - f.min(2)
# 1. whole logo: key out only the cream ground connected to the edge
cream = ((lum > 236) & (sat < 22)).astype(np.uint8)
ff = cream.copy(); m = np.zeros((H+2, W+2), np.uint8); cv2.floodFill(ff, m, (2, 2), 2)
bg = (ff == 2).astype(np.float32)
bg = cv2.GaussianBlur(cv2.erode(bg, np.ones((3, 3))), (0, 0), 1.0)
Image.fromarray(np.dstack([im, ((1-bg)*255).astype(np.uint8)])).save('art/logo.png', optimize=True)
# 2. the mascot alone: everything inside its dark-brown outline, above the lettering
dark = ((lum < 120) & (f[..., 0] > f[..., 2])).astype(np.uint8)
dark[int(.60*H):] = 0
dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
inv = 1 - dark; n, lb, st, _ = cv2.connectedComponentsWithStats(inv, 4)
outside = lb == lb[2, 2]
body = (~outside).astype(np.uint8)
n, lb, st, _ = cv2.connectedComponentsWithStats(body, 8)
body = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
a = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.0)
ys, xs = np.nonzero(body)
cut = np.dstack([im, (a*255).astype(np.uint8)])[ys.min()-6:ys.max()+6, xs.min()-6:xs.max()+6]
Image.fromarray(cut).save('art/mascot.png', optimize=True)
print('logo', W, H, 'mascot', cut.shape)

# 3. the round avatar badge (cream disc), from the profile screenshot
av = np.asarray(Image.open('src/ig-avatar.png').convert('RGB'))
cx, cy, r = 659, 1297, 432
crop = av[cy-r:cy+r, cx-r:cx+r].copy()
yy, xx = np.mgrid[-r:r, -r:r]
a = np.clip(r - 3 - np.sqrt(xx**2 + yy**2), 0, 1.5) / 1.5
Image.fromarray(np.dstack([crop, (a*255).astype(np.uint8)])).save('art/badge.png', optimize=True)

# 4. powdered sugar: a settling drift (heavier toward the bottom, in soft clumps) and a puff
def dust(W, H, n, rmax, seed, burst=False):
    rng = np.random.default_rng(seed); img = np.zeros((H, W), np.float32)
    clump = cv2.GaussianBlur(rng.random((H//40, W//40)).astype(np.float32), (0, 0), 1.2)
    clump = cv2.resize((clump-clump.min())/(np.ptp(clump)+1e-6), (W, H))
    k = 0
    while k < n:
        if burst:
            ang = rng.random()*2*np.pi; d = rng.exponential(.16)
            x, y = W*.5 + np.cos(ang)*d*W, H*.4 + np.sin(ang)*d*W*.9
            p = 1.0
        else:
            x, y = rng.random()*W, rng.random()*H
            p = (y/H)**1.8 * .85 + .15
        if not (0 <= x < W and 0 <= y < H): continue
        if rng.random() > p * (.35 + .65*clump[int(y), int(x)]): continue
        rr = max(1, int(rng.random()**4 * rmax)); cv2.circle(img, (int(x), int(y)), rr, float(.45 + .55*rng.random()), -1, cv2.LINE_AA)
        k += 1
    haze = cv2.GaussianBlur(img, (0, 0), 30)
    img = np.clip(cv2.GaussianBlur(img, (0, 0), .9) + haze*1.6, 0, 1)
    return np.dstack([np.full((H, W, 3), 255, np.uint8), (img*255).astype(np.uint8)])
Image.fromarray(dust(1650, 2250, 6000, 8, 1)).save('art/sugar.png', optimize=True)
Image.fromarray(dust(1650, 2250, 16000, 11, 2, burst=True)).save('art/sugar-burst.png', optimize=True)
print('badge, sugar')

# 5. v2 textures: a grainy sugar fill for type, a heavy all-over dusting, and a spill that settles at the bottom
def grain_fill(W, H, seed):
    rng = np.random.default_rng(seed)
    base = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.0)
    base = (base - base.min()) / np.ptp(base)
    a = np.clip(.72 + .38*base, 0, 1)
    specks = (rng.random((H, W)) > .985).astype(np.float32)
    a = np.clip(a + cv2.GaussianBlur(specks, (0, 0), .8)*2, 0, 1)
    rgb = np.dstack([np.full((H, W), 255), np.full((H, W), 252), np.full((H, W), 246)]).astype(np.uint8)
    return np.dstack([rgb, (a*255).astype(np.uint8)])
Image.fromarray(grain_fill(900, 900, 7)).save('art/sugar-fill.png', optimize=True)
def heavy(W, H, seed, spill=False):
    rng = np.random.default_rng(seed)
    n = cv2.resize(cv2.GaussianBlur(rng.random((H//30, W//30)).astype(np.float32), (0, 0), 1.4), (W, H))
    n = (n - n.min())/np.ptp(n)
    yy = np.linspace(0, 1, H)[:, None]
    dens = (np.clip((yy - .62)/.38, 0, 1)**1.6 * (.6 + .6*n)) if spill else (.55 + .45*n)
    fine = rng.random((H, W)).astype(np.float32)
    a = np.clip(cv2.GaussianBlur((fine < dens*.55).astype(np.float32), (0, 0), .9)*1.3 + cv2.GaussianBlur(dens.astype(np.float32), (0, 0), 20)*.55, 0, 1)
    rgb = np.dstack([np.full((H, W), 255), np.full((H, W), 252), np.full((H, W), 247)]).astype(np.uint8)
    return np.dstack([rgb, (a*255).astype(np.uint8)])
Image.fromarray(heavy(1650, 2250, 8)).save('art/sugar-heavy.png', optimize=True)
Image.fromarray(heavy(1650, 2250, 9, spill=True)).save('art/sugar-spill.png', optimize=True)
print('v2 textures')

# 6. neon: the mascot's own brown outline traced as glass tubes (orange body, cream face), like the Celestial neon card
c = np.asarray(Image.open('art/mascot.png').convert('RGBA')).astype(np.float32)
s = 1500 / c.shape[1]; c = cv2.resize(c, (1500, int(c.shape[0]*s)), interpolation=cv2.INTER_AREA)
H, W = c.shape[:2]; rgb = c[..., :3]; al = c[..., 3] > 127
dark = (rgb.sum(2) < 330) & al                       # the drawn brown outline
dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
sk = cv2.ximgproc.thinning(dark*255) > 0 if hasattr(cv2, 'ximgproc') else None
body = cv2.morphologyEx(al.astype(np.uint8), cv2.MORPH_OPEN, np.ones((11, 11), np.uint8))
body = (cv2.GaussianBlur(body.astype(np.float32), (0, 0), 6) > .5).astype(np.uint8)
cs, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
outl = np.zeros((H, W), np.uint8)
for k in cs:
    if cv2.contourArea(k) > 2000: cv2.drawContours(outl, [cv2.approxPolyDP(k, 1.4, True)], -1, 1, 6)
inner = dark & (cv2.erode(body, np.ones((75, 75), np.uint8)) > 0)
n, lb, st, _ = cv2.connectedComponentsWithStats(inner.astype(np.uint8), 8)
face = np.zeros((H, W), np.uint8)
for i in range(1, n):
    if st[i, 4] > 120 and st[i, 1] < .74*H: face[lb == i] = 1
if sk is not None: face = (cv2.dilate((sk & (face > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)))
hsv = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
blush = ((hsv[..., 0] < 16) & (hsv[..., 1] > 110) & (hsv[..., 2] > 150) & al).astype(np.uint8)
blush = cv2.morphologyEx(blush, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
blush = (cv2.GaussianBlur(blush.astype(np.float32), (0, 0), 7) > .5).astype(np.uint8)
def tube(mask, col, soft=1.0):
    m = mask.astype(np.float32); col = np.array(col, np.float32)/255
    glow = cv2.GaussianBlur(m, (0, 0), 18)*1.1 + cv2.GaussianBlur(m, (0, 0), 6)*.9
    glass = cv2.GaussianBlur(m, (0, 0), soft*1.4)
    hot = cv2.GaussianBlur(cv2.erode(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .9)
    return np.clip(1 - np.exp(-(glow*.9 + glass*1.6)[..., None]*col*2.0) + hot[..., None]*.32, 0, 1)
pad = 60
def P(x): return np.pad(x, ((pad, pad), (pad, pad)) + ((0, 0),)*(x.ndim - 2))
o, f, b = P(outl), P(face), P(blush)
img = 1 - (1 - tube(o, (255, 110, 30))) * (1 - tube(cv2.erode(f, np.ones((5, 5), np.uint8)), (255, 190, 120))*.9) * (1 - tube(cv2.morphologyEx(b, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8)), (255, 80, 140))*.9)
Image.fromarray((img*255).astype(np.uint8)).save('art/neon.png', optimize=True)
img2 = 1 - (1 - tube(o, (255, 205, 90))) * (1 - tube(f, (255, 246, 220))*.95)
Image.fromarray((img2*255).astype(np.uint8)).save('art/neon-gold.png', optimize=True)
print('neon', img.shape, 'skeleton' if sk is not None else 'no-skeleton')
