# Compose each guardian's art window for print in all five finishes, matching the art board:
#   C  Print          the engraving in ink, sides fading into the dark window
#   MR Silver foil    the engraving's lines in silver on deep violet
#   GR Gold foil      the lines in gold on deep violet
#   UR Pearl foil     the lines in Align's pearl gradient on deep violet
#   SR Gold on cream  deep gold lines pressed into cream cotton stock, inside a blind plate mark
# Window: 152 x 95 pt at 600 dpi. The plate fills the middle 75%, framed from just inside its border (heads clear),
# fading out at the sides. Foil colours are printed inks here; real foil needs a separate foil layer.
import numpy as np, cv2
from PIL import Image
W, H = round(152 / 72 * 600), round(95 / 72 * 600)        # 1267 x 792
GODS = ['01-aries-ares','02-taurus-aphrodite','03-gemini-hermes','04-cancer-artemis','05-leo-apollo','06-virgo-demeter',
        '07-libra-athena','08-scorpio-hades','09-sagittarius-zeus','10-capricorn-kronos','11-aquarius-hera','12-pisces-poseidon']
rng = np.random.default_rng(7)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def gradient(stops, angle=120, scale=2.6, offset=0.3):
    # a CSS-like linear gradient stretched 2.6x the window (background-size 260%), shifted to show its middle
    a = np.deg2rad(angle - 90)
    u = (xx * np.cos(a) + yy * np.sin(a)) / (np.hypot(W, H) * scale) + offset
    u = np.clip(u, 0, 1)
    pos = np.linspace(0, 1, len(stops)); cols = np.stack([hx(c) for c in stops])
    return np.stack([np.interp(u, pos, cols[:, k]) for k in range(3)], -1)

GOLD = ['#a87b26','#e2b450','#fff0bd','#e8bd5a','#b5862e','#f6d784','#fff7d6','#d09e3c','#a87b26']
SILVER = ['#8a919c','#c9d0d9','#ffffff','#a3abb6','#9aa2ad','#e8edf3','#ffffff','#b8c0ca','#8a919c']
PEARL = ['#b9a0ee','#e8d2ff','#ffc4e2','#ffe7c9','#bcd6ff','#f4ecff','#d9c2ff','#ffc9e6','#ffe9cf','#b8d2ff','#b49deb']
GOLD_RICH = ['#4a2e06','#8a5a14','#c08a2c','#f2d27e','#b07a22','#74490e','#5a3808','#9c6a1c','#d9aa4a','#fbe6a6','#b4802a','#7a4e10','#4a2e06']

def vignette(img, col, strength):
    d = np.sqrt(((xx - W / 2) / (0.68 * W)) ** 2 + ((yy - 0.42 * H) / (0.74 * H)) ** 2)
    v = np.clip((d - 0.3) / 0.7, 0, 1) ** 1.2 * strength
    return img * (1 - v[..., None]) + col * v[..., None]

for name in GODS:
    god = name.split('-')[-1]
    plate = Image.open(f'../guardian-art/plates/{name}.jpg').convert('RGB')
    bw = round(W * 0.75); ph = round(plate.height * bw / plate.width)
    plate = plate.resize((bw, ph), Image.LANCZOS); top = round(ph * 0.045)
    plate = np.asarray(plate.crop((0, top, bw, top + H)), np.float32)
    x0 = (W - bw) // 2
    t = np.clip(np.minimum(np.arange(bw), bw - 1 - np.arange(bw)) / (0.22 * bw), 0, 1)
    side = np.zeros(W, np.float32); side[x0:x0 + bw] = t * t * (3 - 2 * t)          # 0 outside the plate, fading in
    grain = rng.normal(0, 1, (H, W, 1)).astype(np.float32)

    # ink lines of the engraving (as in tools/linemask.py): darker than the local paper
    full = np.zeros((H, W), np.float32) + 1; full[:, x0:x0 + bw] = cv2.cvtColor(plate.astype(np.uint8), cv2.COLOR_RGB2GRAY) / 255
    paper = cv2.GaussianBlur(cv2.dilate(full, np.ones((9, 9), np.uint8)), (0, 0), 12)
    dk = np.clip((paper - full) / np.maximum(paper, 0.2), 0, 1)
    lo, hi = np.percentile(dk[:, x0:x0 + bw], [50, 98.5]); lines = np.clip((dk - lo) / (hi - lo + 1e-6), 0, 1) ** 0.6
    lines *= side[None, :]

    out = {}
    # C · Print
    win = hx('#07060a'); img = np.tile(win, (H, W, 1)); img[:, x0:x0 + bw] = plate
    a = side[None, :, None]; img = np.tile(win, (H, W, 1)) * (1 - a) + img * a
    out['C'] = vignette(img, win, 0.9) + grain * 9
    # MR / GR / UR · foil lines on deep violet
    for code, stops, sc, off in (('MR', SILVER, 2.0, 0.25), ('GR', GOLD, 1.6, 0.25), ('UR', PEARL, 1.1, 0.0)):
        bg = hx('#170c36'); foil = gradient(stops, scale=sc, offset=off)
        img = np.tile(bg, (H, W, 1)) * (1 - lines[..., None]) + foil * lines[..., None]
        out[code] = vignette(img, hx('#0e0722'), 0.85) + grain * 5
    # SR · gold on cream: cotton stock, a blind plate mark, deep gold lines pressed in
    cream = gradient(['#f1e6cd', '#eadcbc', '#dfcda8'], angle=160, scale=1.0, offset=0.0)
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=40, sigmaY=1.5)
    cream = cream * (1 - 0.022 * np.clip(fib / (fib.std() + 1e-6), -2, 2)[..., None])
    # plate mark: a panel 7% / 4.6% in, slightly shaded along its top and left, lit along its bottom and right
    px0, px1, py0, py1 = int(W * 0.046), int(W * 0.954), int(H * 0.07), int(H * 0.93)
    pm = np.zeros((H, W), np.float32); pm[py0:py1, px0:px1] = 1
    soft = cv2.GaussianBlur(pm, (0, 0), 6)
    shade = np.clip(np.roll(soft, 7, 0) - soft, 0, 1) + 0.5 * np.clip(np.roll(soft, 7, 1) - soft, 0, 1)
    light = np.clip(np.roll(soft, -5, 0) - soft, 0, 1) + 0.5 * np.clip(np.roll(soft, -5, 1) - soft, 0, 1)
    cream = cream * (1 - 0.5 * shade[..., None]) + 255 * 0.6 * light[..., None] * (1 - 0.0)
    gold = gradient(GOLD_RICH, angle=118, scale=2.2, offset=0.32) * 1.0
    L = np.clip(lines * 1.1, 0, 1)
    hi_ = np.roll(L, 4, 0); lo_ = np.roll(L, -3, 0)                                  # emboss: light below, shadow above
    img = cream * (1 - 0.35 * lo_[..., None]) 
    img = img * (1 - 0.0) + (255 - img) * 0.55 * np.clip(hi_ - L, 0, 1)[..., None]
    img = img * (1 - L[..., None]) + gold * L[..., None]
    out['SR'] = vignette(img, hx('#604216'), 0.4) + grain * 4

    for code, im in out.items():
        Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(f'art/{god}-{code}.jpg', quality=93, dpi=(600, 600))
    print(god, 'done')
