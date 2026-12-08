"""Keep chosen candidates from a pool's contact sheets in the curated library.

  python3 reels/manifesto/library/keep.py nebula 3 7 12 19 --tags space,glow --note 12="Carina, gold"
  python3 reels/manifesto/library/keep.py nebula --focus 7=0.5,0.3

Writes library/pools/<pool>.json (credits, licence, landing page, file, focus point, tags)
and copies the image to library/img/<pool>/ (git-ignored: run fetch to rebuild a cache).
"""
import argparse
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pool")
    ap.add_argument("nums", nargs="*", type=int)
    ap.add_argument("--tags", default="")
    ap.add_argument("--note", action="append", default=[], help="N=text")
    ap.add_argument("--focus", action="append", default=[], help="N=x,y (0..1)")
    ap.add_argument("--drop", nargs="*", type=int, default=[])
    a = ap.parse_args()
    cdir = os.path.join(HERE, "cache", a.pool)
    cands = {c["n"]: c for c in json.load(open(os.path.join(cdir, "candidates.json")))}
    ppath = os.path.join(HERE, "pools", f"{a.pool}.json")
    pool = json.load(open(ppath)) if os.path.exists(ppath) else {"pool": a.pool, "images": []}
    have = {im["id"]: im for im in pool["images"]}
    notes = dict(x.split("=", 1) for x in a.note)
    focus = dict(x.split("=", 1) for x in a.focus)
    tags = [t for t in a.tags.split(",") if t]
    os.makedirs(os.path.join(HERE, "img", a.pool), exist_ok=True)
    for n in a.nums + [int(k) for k in focus if int(k) not in a.nums]:
        c = cands[n]
        im = have.get(c["id"]) or {k: c.get(k) for k in
                                    ("id", "source", "title", "creator", "license", "landing", "url", "alt_url", "w", "h", "file")}
        im.setdefault("focus", [0.5, 0.5])
        im.setdefault("tags", [])
        im["tags"] = sorted(set(im["tags"]) | set(tags))
        if str(n) in notes:
            im["note"] = notes[str(n)]
        if str(n) in focus:
            im["focus"] = [float(v) for v in focus[str(n)].split(",")]
        have[c["id"]] = im
        shutil.copy(os.path.join(cdir, "cand", c["file"]), os.path.join(HERE, "img", a.pool, c["file"]))
    for n in a.drop:
        have.pop(cands[n]["id"], None)
    pool["images"] = list(have.values())
    json.dump(pool, open(ppath, "w"), indent=1, ensure_ascii=False)
    print(f"[{a.pool}] {len(pool['images'])} kept")


if __name__ == "__main__":
    main()
