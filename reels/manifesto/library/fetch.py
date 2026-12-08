"""Fetch candidate imagery for one Align manifesto pool and build numbered contact sheets.

  python3 reels/manifesto/library/fetch.py nebula "carina nebula" "pillars of creation" --sources commons,nasa
  python3 reels/manifesto/library/fetch.py atlas "Uranographia Hevelius" --grey

Reuses the open-licence searchers in reels/signs/sources.py (Commons, NASA, AIC, Met, Openverse).
Writes library/cache/<pool>/cand/*.jpg, candidates.json and sheet-N.jpg (tiles cropped 9:16,
the way a vertical reel shows them). Re-running adds to what is there; duplicates skipped.
--grey keeps black-and-white work (engravings, star atlases, old photographs).
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "signs"))
import sources  # noqa: E402

Image.MAX_IMAGE_PIXELS = 400_000_000
PER = {"commons": 14, "aic": 8, "met": 4, "openverse": 10, "nasa": 10}


def ahash(im):
    g = ImageOps.grayscale(im).resize((12, 12))
    px = list(g.tobytes())
    m = sum(px) / len(px)
    return "".join("1" if p > m else "0" for p in px)


def looks_weak(im, grey_ok):
    g = np.asarray(ImageOps.grayscale(im).resize((96, 96)), dtype=np.float32) / 255
    border = np.concatenate([g[:6].ravel(), g[-6:].ravel(), g[:, :6].ravel(), g[:, -6:].ravel()])
    if border.mean() > 0.85 and border.std() < 0.05 and not grey_ok:
        return "object on white"
    if g.std() < 0.05:
        return "flat"
    if not grey_ok:
        rgb = np.asarray(im.resize((64, 64)), dtype=np.float32)
        if np.abs(rgb - rgb.mean(2, keepdims=True)).mean() < 4:
            return "greyscale"
    return None


def normalize(path, grey_ok, min_short=700, max_long=2600):
    try:
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    except Exception:
        return None, "unreadable"
    w, h = im.size
    if min(w, h) < min_short:
        return None, "small"
    if max(w, h) / min(w, h) > 2.6:
        return None, "too long"
    why = looks_weak(im, grey_ok)
    if why:
        return None, why
    s = max_long / max(w, h)
    if s < 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im.save(path, "JPEG", quality=90)
    return im, None


def contact_sheets(pool_dir, cands, per=40, cols=10, tw=180):
    th = round(tw * 16 / 9)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    sheets = []
    for s in range(0, len(cands), per):
        chunk = cands[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, c in enumerate(chunk):
            im = ImageOps.fit(Image.open(os.path.join(pool_dir, "cand", c["file"])), (tw - 4, th - 4), Image.LANCZOS)
            x, y = (i % cols) * tw + 2, (i // cols) * th + 2
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + 50, y + 26], fill=(0, 0, 0))
            d.text((x + 4, y + 2), str(c["n"]), fill=(255, 220, 80), font=font)
        p = os.path.join(pool_dir, f"sheet-{s // per + 1}.jpg")
        sheet.save(p, quality=82)
        sheets.append(p)
    return sheets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pool")
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--sources", default="commons,nasa")
    ap.add_argument("-n", type=int, help="results per query per source")
    ap.add_argument("--grey", action="store_true", help="keep black-and-white work")
    a = ap.parse_args()
    pool_dir = os.path.join(HERE, "cache", a.pool)
    os.makedirs(os.path.join(pool_dir, "cand"), exist_ok=True)
    cpath = os.path.join(pool_dir, "candidates.json")
    old = json.load(open(cpath)) if os.path.exists(cpath) else []
    seen = {c["id"] for c in old}
    hashes = {c["hash"] for c in old}

    found = []
    for q in a.queries:
        for src in a.sources.split(","):
            try:
                res = sources.SOURCES[src](q, a.n or PER[src])
            except Exception as e:
                print(f"  ! {src} {q!r}: {e}", file=sys.stderr)
                continue
            for r in res:
                r["query"] = q
            found += [r for r in res if r["id"] not in seen]
            print(f"  {src:9s} {q!r}: {len(res)}")
    uniq = list({c["id"]: c for c in found}.values())

    def grab(c):
        fn = c["id"].replace("/", "_")[:80] + ".jpg"
        p = os.path.join(pool_dir, "cand", fn)
        if not sources.download(c, p):
            return None
        im, why = normalize(p, a.grey)
        if im is None:
            os.remove(p)
            return None
        c["file"], c["w"], c["h"], c["hash"] = fn, im.size[0], im.size[1], ahash(im)
        return c

    print(f"[{a.pool}] downloading {len(uniq)}")
    new = []
    with cf.ThreadPoolExecutor(6) as ex:
        for c in ex.map(grab, uniq):
            if c and c["hash"] not in hashes:
                hashes.add(c["hash"])
                new.append(c)
    cands = old + new
    for i, c in enumerate(cands):
        c["n"] = i
    json.dump(cands, open(cpath, "w"), indent=1)
    sheets = contact_sheets(pool_dir, cands)
    print(f"[{a.pool}] +{len(new)} new, {len(cands)} candidates; sheets: {', '.join(sheets)}")


if __name__ == "__main__":
    main()
