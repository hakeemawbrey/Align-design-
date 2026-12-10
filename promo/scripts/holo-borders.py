#!/usr/bin/env python3
"""Holo-border versions of the profile / reveal / match cards (the v13 promo's card look).

The captured cards have one thick pink (or element-coloured) border with a soft outer glow. This keeps every
pixel's brightness and alpha and only re-tints the border band and its glow along the v13 holo ramp:
mint-teal across the top, the left edge through green and gold, the right edge through blue and lavender,
both meeting in pink at the bottom. Nothing inside the card (photo window, chips, type) changes.

  python3 promo/scripts/holo-borders.py      → promo/assets/holo/<same name>.png
"""
import colorsys
from pathlib import Path

import numpy as np
from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
OUT = ASSETS / 'holo'
FILES = [f'card-profile-{i}.png' for i in range(1, 7)] + [
    'card-profile-marcus.png', 'card-reveal.png', 'card-reveal-marcus.png',
    'card-match-me.png', 'card-match-them.png', 'card-match-back.png', 'card-reveal-facedown.png',
]

# hue ramps (degrees) from top (t=0) to bottom (t=1), one per side; blended across x
LEFT = [(0.0, 168), (0.35, 128), (0.62, 48), (1.0, 330)]
RIGHT = [(0.0, 178), (0.35, 212), (0.65, 268), (1.0, 318)]


def ramp(stops, t):
    hs = np.zeros_like(t)
    for (t0, h0), (t1, h1) in zip(stops, stops[1:]):
        if h1 - h0 > 180: h0 += 360
        if h0 - h1 > 180: h1 += 360
        m = (t >= t0) & (t <= t1)
        k = (t[m] - t0) / (t1 - t0)
        hs[m] = (h0 + (h1 - h0) * k) % 360
    return hs


def border_inner(a, rgb):
    """how far in from each edge the bright border ends (px), measured on the middle row / column"""
    h, w = a.shape
    lum = rgb.sum(axis=2)
    bright = (a > 200) & (lum > 300)

    def run_end(line):
        idx = np.nonzero(line)[0]
        if not len(idx): return None
        start = idx[0]
        end = start
        while end + 1 < len(line) and line[end + 1]: end += 1
        return end

    x = run_end(bright[h // 2, : w // 3])
    y = run_end(bright[: h // 3, w // 2])
    return (x or w // 12) + 8, (y or h // 14) + 8


def holo(path, out):
    im = Image.open(path).convert('RGBA')
    px = np.asarray(im).astype(np.float32)
    rgb, a = px[..., :3], px[..., 3]
    h, w = a.shape
    bx, by = border_inner(a, rgb)
    yy, xx = np.mgrid[0:h, 0:w]
    band = (xx < bx) | (xx >= w - bx) | (yy < by) | (yy >= h - by)
    # rounded inner corners: everything outside the inner rect's rounded corner also counts
    r = bx * 1.6
    for cx, cy in ((bx + r, by + r), (w - bx - r, by + r), (bx + r, h - by - r), (w - bx - r, h - by - r)):
        inq = ((xx < bx + r) if cx < w / 2 else (xx > w - bx - r)) & ((yy < by + r) if cy < h / 2 else (yy > h - by - r))
        band |= inq & (np.hypot(xx - cx, yy - cy) > r)

    n = rgb / 255.0
    mx, mn = n.max(axis=2), n.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    sel = band & (a > 4) & (sat > 0.18)

    t = yy / (h - 1)
    hue = ramp(LEFT, t) * (1 - xx / (w - 1)) + ramp(RIGHT, t) * (xx / (w - 1))
    # keep each pixel's value, use a holo-pastel saturation
    v = mx[sel]
    s = np.clip(sat[sel] * 0.82, 0, 0.72)
    hh = hue[sel] / 360.0
    i = np.floor(hh * 6).astype(int) % 6
    f = hh * 6 - np.floor(hh * 6)
    p, q, tt = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r_ = np.choose(i, [v, q, p, p, tt, v]); g_ = np.choose(i, [tt, v, v, q, p, p]); b_ = np.choose(i, [p, p, tt, v, v, q])
    out_rgb = n.copy()
    out_rgb[sel] = np.stack([r_, g_, b_], axis=1)
    res = np.dstack([np.clip(out_rgb * 255, 0, 255), a]).astype(np.uint8)
    Image.fromarray(res, 'RGBA').save(out, optimize=True)
    return bx, by


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for f in FILES:
        if (ASSETS / f).exists():
            print(f, holo(ASSETS / f, OUT / f))
