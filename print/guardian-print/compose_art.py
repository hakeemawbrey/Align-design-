# Compose each guardian's art window for print, matching the art board's "Print" look:
# 152 x 95 pt window at 600 dpi; the plate fills the middle 75% (zoomed to head and torso,
# kept to the top), fades to the window colour at the sides, then a vignette and film grain.
import sys, numpy as np
from PIL import Image
W, H = round(152 / 72 * 600), round(95 / 72 * 600)        # 1267 x 792
WIN = np.array([7, 6, 10], np.float32)
GODS = ['01-aries-ares','02-taurus-aphrodite','03-gemini-hermes','04-cancer-artemis','05-leo-apollo','06-virgo-demeter',
        '07-libra-athena','08-scorpio-hades','09-sagittarius-zeus','10-capricorn-kronos','11-aquarius-hera','12-pisces-poseidon']
rng = np.random.default_rng(7)
for name in GODS:
    plate = Image.open(f'../guardian-art/plates/{name}.jpg').convert('RGB')
    bw = round(W * 0.75)                                    # the box the plate fills
    sc = bw / plate.width
    ph = round(plate.height * sc)
    plate = plate.resize((bw, ph), Image.LANCZOS)
    top = round(ph * 0.045)                                 # just inside the plate border: heads clear
    plate = np.asarray(plate.crop((0, top, bw, top + H)), np.float32)
    canvas = np.tile(WIN, (H, W, 1))
    x0 = (W - bw) // 2
    # side fade: transparent at the box edge, full by 22% in
    t = np.clip(np.minimum(np.arange(bw), bw - 1 - np.arange(bw)) / (0.22 * bw), 0, 1)
    a = (t * t * (3 - 2 * t))[None, :, None]
    canvas[:, x0:x0 + bw] = canvas[:, x0:x0 + bw] * (1 - a) + plate * a
    # vignette: darker toward the edges and corners
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (0.68 * W)) ** 2 + ((yy - 0.42 * H) / (0.74 * H)) ** 2)
    v = np.clip((d - 0.3) / 0.7, 0, 1) ** 1.2 * 0.9
    canvas = canvas * (1 - v[..., None]) + WIN * v[..., None]
    # film grain (grey, so it darkens and lightens like real grain)
    g = rng.normal(0, 9, (H, W, 1)).astype(np.float32)
    canvas = np.clip(canvas + g, 0, 255)
    god = name.split('-')[-1]
    Image.fromarray(canvas.astype(np.uint8)).save(f'art/{god}.jpg', quality=93, dpi=(600, 600))
    print(god, W, H)
