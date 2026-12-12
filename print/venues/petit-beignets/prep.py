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
