"""Build the review page for the rendered manifesto options.

    python3 reels/manifesto/review.py [--library URL]   # → reels/manifesto/out/review/ (index.html + videos + posters)

Shows every rendered option (out/<id>.json) side by side: the 720p video, what it says beat by beat,
the concept, the music, and the caption. Copies the .web.mp4 and cover into out/review/ so the folder
can be published as it is.
"""
import argparse
import html
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

CONCEPT = {
    "A": "Shot for shot in the reference's grammar. Dating apps are dead: they promised love but made us SWIPE; our dates got REPLACED by GHOSTS; endless matches left us empty. Then the quiet turn: remember why we fell in love, to be KNOWN. A painted collage montage on the drop, the pink wall (MORE DATES LESS APPS / FEEL SEEN AGAIN / SOULMATES NOT MATCHES / CHART FIRST), the invite.",
    "B": "Same grammar, violet, about faces: everyone is a face now; we used to fall for voices, now we just JUDGE; our hearts got LOST in FILTERS; a thousand faces, zero feelings. What if you met the soul first? Face last. ALIGNED. The wall: CHART FIRST FACE LAST / SOULS NOT SELFIES / NEW DECK TONIGHT.",
    "C": "A 15-second cut of A for ads and stories: dating apps are dead, SWIPE, the burning rose, to be KNOWN, the montage, two pages of the pink wall, the invite.",
}


def lines_of(script):
    out = []
    for s in script["shots"]:
        k = s["k"]
        if k in ("words", "paper", "image", "mark", "crack", "veil", "card") and (s.get("words") or s.get("text")) and k != "giant":
            w = s.get("words") or s.get("text", "").split(" ")
            out.append(" ".join(w))
        if k == "image" and s.get("big"):
            b = s["big"]
            out.append((b if isinstance(b, str) else b["text"]))
        if k in ("giant", "wall"):
            out.append(s["text"] + (" ×" + str(s.get("rows", 5)) if k == "wall" else ""))
        if k == "fontcycle":
            out.append(" ".join(x for x in (s.get("pre"), s.get("word"), s.get("post")) if x))
        if k == "montage":
            out.append(f"{s.get('word') or 'montage'}  (+{len(s['imgs'])} pictures on the beat)")
        if k == "stack":
            out += [" / ".join(p["lines"]) for p in s["pages"]]
        if k == "collage" and any(L.get("t") == "word" for L in s.get("layers", [])):
            out.append(next(L["text"] for L in s["layers"] if L.get("t") == "word") + "  (neon, sticker stars)")
        if k == "invite":
            out.append("[Align invite page] YOU'RE INVITED")
        if k == "cta":
            out.append(f"[Align mark] {s.get('line', '')} · {s.get('pill', 'Join the beta')}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", default="")
    a = ap.parse_args()
    rdir = os.path.join(OUT, "review")
    os.makedirs(rdir, exist_ok=True)
    cards = []
    metas = sorted((f for f in os.listdir(OUT) if f.endswith(".json")), key=lambda f: f.replace(".json", "").replace("-s", "~"))
    for f in metas:
        m = json.load(open(os.path.join(OUT, f)))
        rid = m["id"]
        vid = os.path.join(OUT, f"{rid}.web.mp4")
        if not os.path.exists(vid):
            continue
        base = rid.split("-s")[0] if "-s" in rid and rid.rsplit("-s", 1)[1].isdigit() else rid
        sp = os.path.join(HERE, "scripts", f"{base}.json")
        if not os.path.exists(sp) or base.startswith("zz"):
            continue
        script = json.load(open(sp))
        shutil.copy(vid, os.path.join(rdir, f"{rid}.mp4"))
        if os.path.exists(os.path.join(OUT, f"{rid}.cover.jpg")):
            shutil.copy(os.path.join(OUT, f"{rid}.cover.jpg"), os.path.join(rdir, f"{rid}.jpg"))
        opt = script.get("option", "?")
        mus = script.get("music", {})
        lines = "".join(f"<li>{html.escape(x)}</li>" for x in lines_of(script))
        variant = f" · alt pictures {rid.rsplit('-s', 1)[1]}" if rid != base else ""
        cards.append(f"""<article><div class="v"><video src="{rid}.mp4" poster="{rid}.jpg" controls playsinline preload="metadata"></video></div>
<div class="d"><div class="o">Option {html.escape(opt)}{variant}</div><h2>{html.escape(script['title'])}</h2>
<p class="m">{m['seconds']:.0f} s · {script.get('bpm', 126)} bpm · {html.escape(mus.get('key', ''))} {html.escape(mus.get('prog', ''))}</p>
<p>{html.escape(CONCEPT.get(opt, ''))}</p><details><summary>What it says, beat by beat</summary><ol>{lines}</ol></details>
<p class="cap"><span>Caption</span>{html.escape(script.get('caption', ''))}</p><code>{html.escape(rid)}</code></div></article>""")
    lib = f'<p>Every picture comes from the <a href="{html.escape(a.library)}">Align image library</a>.</p>' if a.library else ""
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Align manifesto reels</title><meta name="claude:search" content="A review page of vertical promo reel options for Align, an astrology dating app: kinetic-type manifestos with grainy cosmic and fine-art imagery, each with its video, concept, beat-by-beat copy and caption. Dark indigo page with video players side by side with notes."><style>
:root{{color-scheme:dark;--bg:#0b0620;--raised:#1a1038;--bone:#efe6d6;--muted:#b3a6c4;--gold:#f2c75c;--pink:#ff6ad5}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--bone);font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}}
header,main{{max-width:1180px;margin:auto;padding:0 24px}} header{{padding-top:44px}} h1{{font:italic 500 46px/1.1 Georgia,serif;margin:0 0 10px}}
header p{{color:var(--muted);max-width:780px}} a{{color:var(--gold)}}
article{{display:grid;grid-template-columns:minmax(260px,360px) 1fr;gap:28px;background:var(--raised);border:1px solid rgba(179,166,196,.18);border-radius:22px;padding:20px;margin:26px 0}}
@media (max-width:720px){{article{{grid-template-columns:1fr}}}}
video{{width:100%;aspect-ratio:9/16;border-radius:14px;background:#000;display:block}}
.o{{font:12px/1 ui-monospace,monospace;letter-spacing:.2em;text-transform:uppercase;color:var(--pink)}} h2{{font:italic 500 34px/1.15 Georgia,serif;margin:8px 0 4px}}
.m{{color:var(--muted);font-size:13px;margin:0 0 12px}} details{{margin:12px 0}} summary{{cursor:pointer;color:var(--gold)}} ol{{color:var(--muted);font-size:14px;padding-left:22px}}
.cap{{font-size:14px;color:var(--muted)}} .cap span{{display:block;font:11px ui-monospace,monospace;letter-spacing:.18em;text-transform:uppercase;color:var(--bone);margin-bottom:2px}}
code{{font-size:12px;color:var(--muted)}}
</style></head><body><header><h1>Align manifesto reels</h1>
<p>Round two, rebuilt frame by frame against the reference: its exact rhythm (0.1–0.4 s per hit), plain lowercase copy instead of astrology talk, bulge-warped giant type, dripping words, a stop-motion painted opener, a thermal-scan face, and a montage of painted collages (cut-out mouths on clouds, star-filled silhouettes, flocks on a purple starry sky, roses stacked on a gradient, sticker stars) before the pink wall and an invite page.</p>
<p><b>Start with A.</b> It follows the reference beat for beat. B is the same grammar in violet with a different script, C is the 15-second cut.</p>
<p>The music is original (synthesised for each reel), the type is open-licence, and every picture is public domain or Creative Commons with credits saved next to each video.</p>{lib}</header>
<main>{"".join(cards)}</main></body></html>"""
    open(os.path.join(rdir, "index.html"), "w").write(page)
    print(f"{len(cards)} options → {os.path.relpath(os.path.join(rdir, 'index.html'))}")


if __name__ == "__main__":
    main()
