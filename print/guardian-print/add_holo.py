# Reverse holo: foil the whole card except the art window. The foil is a pastel rainbow running diagonally,
# fine diagonal etched lines and a scatter of sparkles, blended in with screen so the text stays readable.
# Art window (from cards.html): 14pt in, 37.5pt down, 152 x 95pt, 5pt corners; at 600 dpi plus the 75 px bleed.
import glob, colorsys, numpy as np, cv2
from PIL import Image
PX = 600 / 72
ax, ay, aw, ah, ar = 75 + 14 * PX, 75 + 37.5 * PX, 152 * PX, 95 * PX, 5 * PX
rng = np.random.default_rng(3)
def holo(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx * 0.5 + yy * 0.866) / 900.0                                  # rainbow bands at 60°
    hue = (u % 1.0)
    hsv = np.stack([hue, np.full_like(hue, 0.42), np.ones_like(hue)], -1)
    rgb = cv2.cvtColor((hsv * [179, 255, 255]).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32) / 255
    lines = 0.5 + 0.5 * np.cos(2 * np.pi * (xx - yy) / 11.0)                # fine etched lines at 45°
    shimmer = 0.55 + 0.45 * np.cos(2 * np.pi * (xx * 0.35 - yy * 0.94) / 1400)  # broad light sweep
    spark = (rng.random((h, w)) > 0.9993).astype(np.float32)
    spark = cv2.GaussianBlur(spark, (0, 0), 1.6) * 40
    a = np.clip((0.55 + 0.45 * lines) * shimmer + spark, 0, 1.4)
    return rgb, a
for f in sorted(glob.glob('cards/*-RHBASE.png')):
    im = np.asarray(Image.open(f).convert('RGB'), np.float32) / 255
    h, w = im.shape[:2]
    mask = np.ones((h, w), np.float32)
    win = np.zeros((h, w), np.uint8)
    x0, y0, x1, y1 = int(ax), int(ay), int(ax + aw), int(ay + ah); r = int(ar)
    cv2.rectangle(win, (x0 + r, y0), (x1 - r, y1), 1, -1); cv2.rectangle(win, (x0, y0 + r), (x1, y1 - r), 1, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(win, (cx, cy), r, 1, -1)
    mask[win > 0] = 0
    rgb, a = holo(h, w)
    screen = 1 - (1 - im) * (1 - rgb)
    # keep the foil off the lettering: light text pixels (and a halo around them) get much less of it
    lum = im.mean(-1); txt = cv2.dilate((lum > 0.62).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    txt = cv2.GaussianBlur(txt, (0, 0), 1.5)
    k = (0.46 * a * mask * (1 - 0.8 * txt))[..., None]
    out = im * (1 - k) + screen * k
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(f.replace('-RHBASE.png', '-RH.png'))
    print(f.split('/')[-1].replace('-RHBASE.png', '-RH.png'))
