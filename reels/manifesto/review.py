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
    "A": "The closest to the reference. Dating apps are dead: they promised love and made us swipe on faces. Then the turn: remember why you came here, to be known. Ends on the pink wall: chart first, face last.",
    "B": "Cosmic and gold. You are not a profile, you are literally stardust (the iron in your blood came from dying stars, which is true). Star atlases and nebulae. Ends on read the sky, not the bio.",
    "C": "The veil. They judge you in a blink; your laugh and your 3am thoughts go unseen. What if the face came last? The soul first, your moon, your rising, and the veil lifts when you both align.",
    "D": "Auras. Filters and angles hide the real you; you have an aura they never saw (Align's aura photo paints it in your element's colours). Prisms and violet light. More aura, less filter.",
    "E": "Tonight's deck. Late-night scrolling, a thousand faces, zero sparks. What if you got one hand a night? A mystery card is dealt and flips. No endless feed, a new deck every night.",
    "F": "A 15-second cut of A for ads and stories: DEAD, swipe, the burning rose, meet the soul, the pink wall, the end card.",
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
            out.append(f"{s['word']}  (+{len(s['imgs'])} pictures on the beat)")
        if k == "stack":
            out += [" / ".join(p["lines"]) for p in s["pages"]]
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
<p>Options made from the reference video's format: a silent hook, kinetic type that hits on the beat, grainy cinematic pictures, a quiet turn, a montage on the drop and the big stacked-type finale, then an end card. Every one is about Align's core idea: chart first, face last.</p>
<p><b>Start with A and E.</b> Two independent reviews picked A as the closest to the reference and the most cinematic (the burning rose, the eye in the FACES wall), and E as the clearest product story (the mystery card dealt and flipped). The "alt pictures" versions are the same reels with other picks from the library.</p>
<p>The music is original (synthesised for each reel), the type is open-licence, and every picture is public domain or Creative Commons with credits saved next to each video.</p>{lib}</header>
<main>{"".join(cards)}</main></body></html>"""
    open(os.path.join(rdir, "index.html"), "w").write(page)
    print(f"{len(cards)} options → {os.path.relpath(os.path.join(rdir, 'index.html'))}")


if __name__ == "__main__":
    main()
