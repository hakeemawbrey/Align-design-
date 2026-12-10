# Photo of an object -> line engraving in the style of 16th-century prints.
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]
img = cv2.imread(src)
if len(sys.argv) > 3:   # optional pre-crop x0,y0,x1,y1 as fractions (to drop rulers, labels)
    x0, y0, x1, y1 = map(float, sys.argv[3].split(',')); H0, W0 = img.shape[:2]
    img = img[int(y0 * H0):int(y1 * H0), int(x0 * W0):int(x1 * W0)]
h, w = img.shape[:2]
# 1. cut the object from the studio background (GrabCut seeded with an inset rectangle)
sc = 360 / max(h, w); small = cv2.resize(img, (int(w * sc), int(h * sc)), interpolation=cv2.INTER_AREA)
sh, sw = small.shape[:2]; mask = np.zeros((sh, sw), np.uint8); m = int(min(sh, sw) * 0.04)
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(small, mask, (m, m, sw - 2 * m, sh - 2 * m), bg, fg, 5, cv2.GC_INIT_WITH_RECT)
mask = cv2.resize(mask, (w, h), interpolation=cv2.INTER_NEAREST)
obj = np.where((mask == 1) | (mask == 3), 1, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(obj)
if n > 1: obj = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
obj = cv2.morphologyEx(obj, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
obj = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), max(h, w) / 220) > 0.5
ys, xs = np.where(obj); pad = int(0.08 * max(np.ptp(ys), np.ptp(xs)))
y0, y1 = max(0, ys.min() - pad), min(h, ys.max() + pad); x0, x1 = max(0, xs.min() - pad), min(w, xs.max() + pad)
img, obj = img[y0:y1, x0:x1], obj[y0:y1, x0:x1]; h, w = obj.shape
if max(h, w) < 1100:   # small objects (coins) get upscaled so the line spacing matches
    k = 1100 / max(h, w); img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    obj = cv2.GaussianBlur(cv2.resize(obj.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR), (0, 0), 3) > 0.5; h, w = obj.shape
# 2. tone: luminance, local contrast, smoothed
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
g = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(g)
g = cv2.bilateralFilter(cv2.GaussianBlur(g, (0, 0), 1.6), 9, 30, 9).astype(np.float32) / 255
lo, hi = np.percentile(g[obj], [3, 97]); g = np.clip((g - lo) / (hi - lo + 1e-6), 0, 1)
import os; gam = float(os.environ.get('GAMMA', '1.15'))
dark = np.clip((1 - g) * 0.95 - 0.06, 0, 1) ** gam
# 3. hatching: parallel lines bent by the surface, thickness grows with darkness
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
period = max(6.0, max(h, w) / 150)
warp = cv2.GaussianBlur(g, (0, 0), w / 60) * period * 6
def lines(angle, amount):
    a = np.deg2rad(angle); u = xx * np.sin(a) + yy * np.cos(a) + warp
    v = 0.5 + 0.5 * np.cos(2 * np.pi * u / period)    # 1 at line centre
    return v > 1 - amount
ink = lines(-12, dark * 0.85)
ink |= lines(52, np.clip(dark - 0.45, 0, 1) * 1.4)      # cross-hatch in the shadows
ink |= lines(-70, np.clip(dark - 0.75, 0, 1) * 1.8)     # third pass in the deepest shadow
# 4. contours: outline + strong interior edges
e = cv2.Canny((cv2.GaussianBlur(g, (0, 0), 2.2) * 255).astype(np.uint8), 0.25 * 255, 0.55 * 255)
e = cv2.dilate(e, np.ones((2, 2), np.uint8)) > 0
edge = cv2.morphologyEx(obj.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)) > 0
ink = (ink | e | edge) & obj | edge
# 5. print it: ink on laid paper, slight softness so it reads as printed
paper = np.array([210, 228, 236], np.float32)   # BGR of warm paper
inkc = np.array([34, 36, 42], np.float32)
a = cv2.GaussianBlur(ink.astype(np.float32), (0, 0), 0.7)[..., None]
out = paper * (1 - a) + inkc * a
noise = np.random.default_rng(1).normal(0, 5, (h, w, 1)).astype(np.float32)
cv2.imwrite(dst, np.clip(out + noise, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
