"""Find, review and cut open-licence motion clips for the Align manifesto reels.

  python3 reels/manifesto/library/fetch_video.py search "fireworks" "candle flame" [--sources commons,nasa] [-n 12]
      Commons (filetype:video) and NASA video search. Licence-filtered like sources.commons
      (public domain, CC0, CC BY, CC BY-SA; no NC/ND). Writes cache/motion/candidates.json and
      numbered thumbnail sheets cache/motion/sheet-N.jpg (label: number, seconds, height).
  python3 reels/manifesto/library/fetch_video.py grab 3 7 12
      Downloads the source video (original, or a <=1080p transcode when the original is huge)
      to cache/motion/raw/ and writes cache/motion/strip-N.jpg: 8 frames across the whole file
      with timestamps and the 9:16 centre-crop marked. Prints a suggested start (most
      contrast + motion, no scene cut).
  python3 reels/manifesto/library/fetch_video.py cut 7 --start 12.5 --dur 6 --x 0.4 --tags fire,red --note "..."
      Cuts library/clips/<id>.mp4: 1080x1920, H.264, 30 fps, no audio; --x/--y place the 9:16
      crop window (0..1, default centre). Writes library/clips/<id>.jpg (3 frames tiled) and
      records the clip in library/pools/motion.json. Without --start the suggestion is used.
  python3 reels/manifesto/library/fetch_video.py drop <id>      remove a clip from motion.json
  python3 reels/manifesto/library/fetch_video.py review         tile every kept clip's frames into cache/motion/review-N.jpg

library/clips/ is git-ignored: motion.json holds what is needed to rebuild it (source url, start, dur, crop).
"""
import argparse
import concurrent.futures as cf
import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "signs"))
import sources  # noqa: E402

CACHE = os.path.join(HERE, "cache", "motion")
CLIPS = os.path.join(HERE, "clips")
POOL = os.path.join(HERE, "pools", "motion.json")
MAX_ORIG = 250_000_000  # bytes; above this use a transcode
FONT = "DejaVuSans-Bold.ttf"


def font(n):
    return ImageFont.truetype(FONT, n)


def load_cands():
    p = os.path.join(CACHE, "candidates.json")
    return json.load(open(p)) if os.path.exists(p) else []


def save_cands(c):
    json.dump(c, open(os.path.join(CACHE, "candidates.json"), "w"), indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- search

def commons(q, n):
    params = {"action": "query", "format": "json", "generator": "search",
              "gsrsearch": f"filetype:video {q}", "gsrnamespace": 6, "gsrlimit": n * 3,
              "prop": "videoinfo", "viprop": "url|size|extmetadata|mediatype|derivatives",
              "viurlwidth": 640}
    d = sources._get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    out = []
    pages = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for p in pages:
        ii = (p.get("videoinfo") or p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        low = lic.lower()
        if not low.startswith(sources.OK_LICENSES) or "nc" in low.split("-") or "nd" in low.split("-"):
            continue
        if sources.JUNK.search(p["title"]) or ii.get("mediatype") not in (None, "VIDEO"):
            continue
        dur = ii.get("duration") or 0
        if dur < 3 or (ii.get("height") or 0) < 400:
            continue
        artist = html.unescape(re.sub(r"<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))).strip()
        title = p["title"].removeprefix("File:").rsplit(".", 1)[0]
        derivs = [{"src": x["src"], "w": x.get("width"), "h": x.get("height")}
                  for x in ii.get("derivatives") or [] if "webm" in x.get("type", "")]
        out.append({
            "id": f"wc-{p['pageid']}", "source": "commons", "title": title, "creator": artist[:120],
            "license": lic, "landing": ii.get("descriptionurl"),
            "url": (ii.get("url") or "").split("?")[0], "size": ii.get("size") or 0,
            "w": ii.get("width") or 0, "h": ii.get("height") or 0, "duration": round(dur, 2),
            "thumb": ii.get("thumburl"), "derivatives": derivs,
        })
        if len(out) >= n:
            break
    return out


def nasa(q, n):
    d = sources._get("https://images-api.nasa.gov/search?"
                     + urllib.parse.urlencode({"q": q, "media_type": "video"}))
    out = []
    for it in d.get("collection", {}).get("items", [])[:n]:
        meta = it["data"][0]
        nid = meta["nasa_id"]
        thumb = next((l["href"] for l in it.get("links", []) if l.get("render") == "image"), None)
        out.append({
            "id": f"nasa-{re.sub(r'[^A-Za-z0-9_.-]', '_', nid)}", "source": "nasa",
            "title": meta.get("title") or nid, "creator": meta.get("center") or "NASA",
            "license": "public domain (NASA)",
            "landing": f"https://images.nasa.gov/details/{urllib.parse.quote(nid)}",
            "collection": it.get("href"), "url": None, "w": 0, "h": 0, "duration": 0,
            "thumb": thumb, "nasa_id": nid,
        })
    return out


def cmd_search(a):
    os.makedirs(os.path.join(CACHE, "thumb"), exist_ok=True)
    cands = load_cands()
    seen = {c["id"] for c in cands}
    found = []
    for q in a.queries:
        for src in a.sources.split(","):
            try:
                res = {"commons": commons, "nasa": nasa}[src](q, a.n)
            except Exception as e:
                print(f"  ! {src} {q!r}: {e}", file=sys.stderr)
                continue
            new = [dict(r, query=q) for r in res if r["id"] not in seen]
            seen |= {r["id"] for r in new}
            found += new
            print(f"  {src:8s} {q!r}: {len(res)} ({len(new)} new)")

    def thumb(c):
        p = os.path.join(CACHE, "thumb", c["id"] + ".jpg")
        try:
            data = sources._get(c["thumb"], raw=True, tries=3)
            open(p, "wb").write(data)
            Image.open(p).convert("RGB").save(p, quality=88)
            return c
        except Exception:
            return None

    with cf.ThreadPoolExecutor(6) as ex:
        got = [c for c in ex.map(thumb, [c for c in found if c.get("thumb")]) if c]
    for i, c in enumerate(got, start=len(cands)):
        c["n"] = i
    cands += got
    save_cands(cands)
    sheets = cand_sheets(cands)
    print(f"[motion] +{len(got)} new, {len(cands)} candidates; sheets: {', '.join(sheets)}")


def cand_sheets(cands, per=30, cols=6, tw=320):
    th = 180
    out = []
    for s in range(0, len(cands), per):
        chunk = cands[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, c in enumerate(chunk):
            x, y = (i % cols) * tw, (i // cols) * (th + 22)
            try:
                im = ImageOps.pad(Image.open(os.path.join(CACHE, "thumb", c["id"] + ".jpg")).convert("RGB"),
                                  (tw - 4, th - 4), color=(0, 0, 0))
                sheet.paste(im, (x + 2, y + 2))
            except Exception:
                pass
            cw = (th - 4) * 9 / 16  # centre 9:16 guide
            d.rectangle([x + 2 + (tw - 4 - cw) / 2, y + 2, x + 2 + (tw - 4 + cw) / 2, y + th - 3], outline=(255, 60, 120))
            d.rectangle([x + 2, y + 2, x + 46, y + 26], fill=(0, 0, 0))
            d.text((x + 5, y + 3), str(c["n"]), fill=(255, 220, 80), font=font(19))
            info = f"{c['duration']:.0f}s {c['h']}p " if c["duration"] else "nasa "
            d.text((x + 3, y + th), (info + c["title"])[:40], fill=(220, 220, 220), font=font(13))
        p = os.path.join(CACHE, f"sheet-{s // per + 1}.jpg")
        sheet.save(p, quality=82)
        out.append(p)
    return out


# ---------------------------------------------------------------- grab

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    st = (j.get("streams") or [{}])[0]
    return st.get("width", 0), st.get("height", 0), float((j.get("format") or {}).get("duration") or 0)


def head_size(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": sources.UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return int(r.headers.get("Content-Length") or 0)
    except Exception:
        return 0


def pick_url(c):
    if c["source"] == "nasa":
        assets = sources._get(c["collection"])
        mp4 = [u for u in assets if u.endswith(".mp4")]
        for suf in ("~orig.mp4", "~large.mp4", "~medium.mp4", ""):
            for u in mp4:
                if u.endswith(suf) and (suf != "~orig.mp4" or 0 < head_size(u.replace("http://", "https://")) < MAX_ORIG * 2):
                    return u.replace("http://", "https://")
        raise RuntimeError("no mp4")
    # upload.wikimedia.org rate-limits originals hard (429, retry-after 600 s); the
    # transcodes are served freely, so take the largest one up to 1080p.
    der = sorted([x for x in c.get("derivatives", []) if (x["h"] or 0) <= 1080], key=lambda x: -(x["h"] or 0))
    if der and (der[0]["h"] or 0) >= min(c["h"], 720):
        return der[0]["src"]
    return c["url"] if c["size"] < MAX_ORIG else (der[0]["src"] if der else c["url"])


def download(url, path, tries=3):
    import time
    req = urllib.request.Request(url, headers={"User-Agent": sources.UA})
    tmp = path + ".part"
    for i in range(tries):
        try:
            r = urllib.request.urlopen(req, timeout=120)
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(min(90, 20 * (i + 1)))
    with r, open(tmp, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(tmp, path)


def raw_path(c):
    d = os.path.join(CACHE, "raw")
    for fn in os.listdir(d) if os.path.isdir(d) else []:
        if fn.startswith(c["id"] + "."):
            return os.path.join(d, fn)
    return None


def frame(path, t, vf=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1"]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-f", "image2pipe", "-vcodec", "png", "-"]
    r = subprocess.run(cmd, capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB") if r.stdout else None


def suggest(path, dur_clip, xf=0.5):
    """Best window: most contrast + motion inside the 9:16 crop, with no hard cut."""
    w, h, dur = probe(path)
    if dur <= dur_clip + 0.5:
        return 0.0
    cw = min(w, int(h * 9 / 16))
    x = int((w - cw) * xf)
    W, H = 36, 64
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf",
                        f"fps=4,crop={cw}:{h}:{x}:0,scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    fr = np.frombuffer(r.stdout, np.uint8)
    n = len(fr) // (W * H)
    if n < 4:
        return 0.0
    fr = fr[: n * W * H].reshape(n, H, W).astype(np.float32) / 255
    contrast = fr.std(axis=(1, 2))
    bright = fr.mean(axis=(1, 2))
    diff = np.r_[0, np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))]
    cut = diff > 0.18
    score = contrast + np.clip(diff, 0, 0.08) * 2 + np.clip(bright, 0, 0.3) * 0.3
    win = int(dur_clip * 4)
    best, bt = -1, 0.0
    lo, hi = int(0.5 * 4), n - win - 2
    for s in range(lo, max(lo + 1, hi)):
        if cut[s + 1:s + win].any():
            continue
        v = score[s:s + win].mean()
        if v > best:
            best, bt = v, s / 4
    return bt


def strip(c, path):
    w, h, dur = probe(path)
    ts = [dur * (i + 0.5) / 8 for i in range(8)]
    tw = 300
    th = round(tw * h / w) if w else 170
    sheet = Image.new("RGB", (4 * tw, 2 * (th + 24)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(ts):
        im = frame(path, t, f"scale={tw}:-2")
        x, y = (i % 4) * tw, (i // 4) * (th + 24)
        if im:
            sheet.paste(im.resize((tw - 2, th)), (x + 1, y))
        cw = min(tw, th * 9 / 16)
        d.rectangle([x + (tw - cw) / 2, y, x + (tw + cw) / 2, y + th - 1], outline=(255, 60, 120))
        d.text((x + 4, y + th + 2), f"{t:.1f}s", fill=(255, 220, 80), font=font(16))
    d.text((4, 4), f"#{c['n']} {w}x{h} {dur:.1f}s", fill=(255, 255, 255), font=font(16))
    p = os.path.join(CACHE, f"strip-{c['n']}.jpg")
    sheet.save(p, quality=84)
    return p


def cmd_grab(a):
    os.makedirs(os.path.join(CACHE, "raw"), exist_ok=True)
    cands = {c["n"]: c for c in load_cands()}

    def one(n):
        c = cands[n]
        try:
            p = raw_path(c)
            if not p:
                url = pick_url(c)
                ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".mp4"
                p = os.path.join(CACHE, "raw", c["id"] + ext)
                try:
                    download(url, p)
                except urllib.error.HTTPError as e:
                    der = sorted(c.get("derivatives", []), key=lambda x: -(x["h"] or 0))
                    if e.code != 429 or not der or url == der[0]["src"]:
                        raise
                    url = der[0]["src"]  # original still rate-limited: settle for the best transcode
                    p = os.path.join(CACHE, "raw", c["id"] + ".webm")
                    download(url, p)
                c["src_url"] = url
            w, h, dur = probe(p)
            c["w"], c["h"], c["duration"] = w, h, round(dur, 2)
            sp = strip(c, p)
            s = suggest(p, a.dur)
            c["suggest"] = s
            return f"#{n} {c['id']} {w}x{h} {dur:.1f}s suggest start {s:.1f} -> {sp}"
        except Exception as e:
            return f"#{n} {c['id']} FAILED: {e}"

    with cf.ThreadPoolExecutor(2) as ex:
        for line in ex.map(one, a.nums):
            print(line)
    save_cands(list(cands.values()))


# ---------------------------------------------------------------- cut

def load_pool():
    return json.load(open(POOL)) if os.path.exists(POOL) else {"pool": "motion", "clips": []}


def save_pool(pool):
    json.dump(pool, open(POOL, "w"), indent=1, ensure_ascii=False)


def contact(mp4, out):
    _, _, dur = probe(mp4)
    tiles = [frame(mp4, dur * f, "scale=270:480") for f in (0.15, 0.5, 0.85)]
    sheet = Image.new("RGB", (3 * 272, 480), (20, 20, 20))
    for i, t in enumerate(tiles):
        if t:
            sheet.paste(t, (i * 272, 0))
    sheet.save(out, quality=85)
    return out


def cmd_cut(a):
    os.makedirs(CLIPS, exist_ok=True)
    cands = load_cands()
    c = {x["n"]: x for x in cands}[a.num]
    src = raw_path(c)
    if not src:
        sys.exit("grab it first")
    w, h, dur = probe(src)
    start = a.start if a.start is not None else (c.get("suggest") if a.dur == 6 and "suggest" in c else suggest(src, a.dur, a.x))
    d = min(a.dur, max(1.0, dur - start - 0.05))
    if w / h > 9 / 16:
        ch, cw = h - h % 2, int(h * 9 / 16) // 2 * 2
    else:
        cw, ch = w - w % 2, int(w * 16 / 9) // 2 * 2
    x, y = int((w - cw) * a.x), int((h - ch) * a.y)
    cid = a.id or c["id"]
    out = os.path.join(CLIPS, cid + ".mp4")
    vf = (("yadif," if a.deint else "") + f"crop={cw}:{ch}:{x}:{y},scale=1080:1920:flags=lanczos,fps=30"
          + (f",{a.vf}" if a.vf else "") + ",format=yuv420p")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.2f}", "-i", src, "-t", f"{d:.2f}", "-vf", vf,
           "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    contact(out, os.path.join(CLIPS, cid + ".jpg"))
    pool = load_pool()
    have = {k["id"]: k for k in pool["clips"]}
    rec = have.get(cid) or {}
    rec.update({k: c.get(k) for k in ("source", "title", "creator", "license", "landing")})
    rec.update({"id": cid, "url": c.get("src_url") or c.get("url"), "file": cid + ".mp4",
                "w": 1080, "h": 1920, "src_w": w, "src_h": h,
                "start": round(start, 2), "dur": round(d, 2), "crop": [round(a.x, 3), round(a.y, 3)]})
    rec["tags"] = sorted(set(rec.get("tags", [])) | {t for t in a.tags.split(",") if t})
    if a.note:
        rec["note"] = a.note
    have[cid] = rec
    pool["clips"] = list(have.values())
    save_pool(pool)
    print(f"[motion] {cid} {start:.1f}+{d:.1f}s -> {out} ({len(pool['clips'])} clips)")


def cmd_drop(a):
    pool = load_pool()
    pool["clips"] = [k for k in pool["clips"] if k["id"] not in a.ids]
    save_pool(pool)
    for i in a.ids:
        for ext in (".mp4", ".jpg"):
            p = os.path.join(CLIPS, i + ext)
            if os.path.exists(p):
                os.remove(p)
    print(f"[motion] {len(pool['clips'])} clips")


def cmd_review(a):
    clips = load_pool()["clips"]
    per, cols, tw, th = 12, 4, 408, 240
    for s in range(0, len(clips), per):
        chunk = clips[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 20)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, k in enumerate(chunk):
            x, y = (i % cols) * tw, (i // cols) * (th + 20)
            im = Image.open(os.path.join(CLIPS, k["id"] + ".jpg"))
            sheet.paste(im.resize((tw - 6, th)), (x + 3, y))
            d.text((x + 4, y + th + 1), k["id"][:44], fill=(255, 220, 80), font=font(14))
        p = os.path.join(CACHE, f"review-{s // per + 1}.jpg")
        sheet.save(p, quality=82)
        print(p)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search")
    s.add_argument("queries", nargs="+")
    s.add_argument("--sources", default="commons")
    s.add_argument("-n", type=int, default=10)
    g = sp.add_parser("grab")
    g.add_argument("nums", nargs="+", type=int)
    g.add_argument("--dur", type=float, default=6)
    c = sp.add_parser("cut")
    c.add_argument("num", type=int)
    c.add_argument("--start", type=float)
    c.add_argument("--dur", type=float, default=6)
    c.add_argument("--x", type=float, default=0.5)
    c.add_argument("--y", type=float, default=0.5)
    c.add_argument("--id")
    c.add_argument("--tags", default="")
    c.add_argument("--note")
    c.add_argument("--deint", action="store_true")
    c.add_argument("--vf", help="extra ffmpeg filter after scaling")
    d = sp.add_parser("drop")
    d.add_argument("ids", nargs="+")
    sp.add_parser("review")
    a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    {"search": cmd_search, "grab": cmd_grab, "cut": cmd_cut, "drop": cmd_drop, "review": cmd_review}[a.cmd](a)


if __name__ == "__main__":
    main()
