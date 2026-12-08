"""Build the Align manifesto image library as one self-contained page.

    python3 reels/manifesto/library/site.py            # → reels/manifesto/out/library/index.html

Every kept picture from library/pools/*.json, cropped 9:16 the way a reel shows it, with its
title, creator, licence, source link, tags and the ref to paste into a script ("@pool/<id>").
Motion clips show as a three-frame strip. Thumbnails are embedded, so the page is one file.
"""
import base64
import html
import io
import json
import os
import subprocess

from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out", "library")

GROUPS = [
    ("Deep space", ["nebula", "galaxy", "starfield", "moon", "planets"]),
    ("Stars on paper: atlases, zodiac and the occult", ["atlas", "zodiac-art", "mystic", "cosmos-paint"]),
    ("Souls, lovers and light", ["souls", "lovers", "hands-eyes", "angels-light"]),
    ("Fire, auras, red skies and the feed", ["rose-fire", "aura-light", "sky-red", "dead-feeds", "wild"]),
    ("Collage: pieces to cut out and paint", ["collage"]),
    ("Motion", ["motion"]),
]
BLURB = {
    "collage": "Cut-out material for the painted collages: clouds, mouths, silhouettes, birds, horses, eyes, eclipses, fire, roses, hands, fireworks, paint, couples, busts.",
    "nebula": "Nebulae: Heart and Soul, Rosette, Carina, Pillars, Helix.",
    "galaxy": "Galaxies, including pairs and mergers (two becoming one).",
    "starfield": "Night skies, the Milky Way, star trails and auroras.",
    "moon": "The Moon, eclipses, blood moons, Earthrise.",
    "planets": "Venus, Saturn, the Sun and planets lining up.",
    "atlas": "Old star-atlas plates and constellation figures.",
    "zodiac-art": "Medieval and renaissance zodiac imagery.",
    "mystic": "Tarot, alchemy, the Flammarion engraving, astrolabes.",
    "cosmos-paint": "Painted night skies: Van Gogh, Friedrich, af Klint.",
    "souls": "Symbolist art about souls and the beyond.",
    "lovers": "Two figures, embraces and longing.",
    "hands-eyes": "Hands reaching, eyes, veils (face last).",
    "angels-light": "Light breaking through, rose windows, Doré.",
    "rose-fire": "Roses, flames, embers, candles, smoke.",
    "aura-light": "Prisms, iridescence, glow: auras.",
    "sky-red": "Red, pink and violet skies.",
    "dead-feeds": "Screens in the dark, static, wilted roses: the old way.",
    "wild": "Horses, birds, fireworks, waves: freedom.",
    "motion": "Video clips cut to 9:16.",
}


TW, TH = 240, 427
SPRITES = {}  # pool -> list of thumbnails; written as one sprite sheet per pool, so the page is a handful of files


def thumb(path, pool):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = ImageOps.fit(im, (TW, TH), Image.LANCZOS)
    SPRITES.setdefault(pool, []).append(im)
    i = len(SPRITES[pool]) - 1
    return f"sprite-{pool}.jpg", i


def clip_strip(path, w=120):
    frames = []
    for t in (0.5, 2.0, 3.5):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "image2pipe", "-c:v", "mjpeg", "-"],
                           capture_output=True)
        if r.stdout:
            frames.append(Image.open(io.BytesIO(r.stdout)).convert("RGB"))
    if not frames:
        return None
    h = round(w * 16 / 9)
    strip = Image.new("RGB", (w * len(frames), h))
    for i, f in enumerate(frames):
        strip.paste(ImageOps.fit(f, (w, h)), (i * w, 0))
    b = io.BytesIO()
    strip.save(b, "JPEG", quality=68)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    os.makedirs(OUT, exist_ok=True)
    sections = []
    count = 0
    for gname, names in GROUPS:
        pools_html = []
        for name in names:
            p = os.path.join(HERE, "pools", f"{name}.json")
            if not os.path.exists(p):
                continue
            items = json.load(open(p)).get("images") or json.load(open(p)).get("clips") or []
            cards = []
            nexist = sum(1 for im in items if name != "motion" and os.path.exists(os.path.join(HERE, "img", name, im["file"])))
            for im in items:
                if name == "motion":
                    fp = os.path.join(HERE, "clips", im["file"])
                    src = clip_strip(fp) if os.path.exists(fp) else None
                else:
                    fp = os.path.join(HERE, "img", name, im["file"])
                    src = thumb(fp, name) if os.path.exists(fp) else None
                if not src:
                    continue
                count += 1
                tags = " ".join(f"<i>{html.escape(t)}</i>" for t in im.get("tags", []))
                ref = f"@{'clip' if name == 'motion' else name}/{im['id']}"
                note = f"<b>{html.escape(im['note'])}</b>" if im.get("note") else ""
                a = f'<a href="{html.escape(im.get("landing") or "#")}" target="_blank" rel="noopener"'
                if isinstance(src, str):
                    pic = f'{a}><img loading="lazy" src="{src}" alt=""></a>'
                else:
                    rows = max(1, -(-nexist // 10))
                    x = (src[1] % 10) / 9 * 100
                    y = (src[1] // 10) / max(1, rows - 1) * 100
                    pic = f'{a} class="sp" style="background-image:url({src[0]});background-size:1000% {rows * 100}%;background-position:{x:.3f}% {y:.3f}%"></a>'
                cards.append(
                    f'<figure class="{"clip" if name == "motion" else ""}" data-s="{html.escape((im.get("title", "") + " " + im.get("note", "") + " " + " ".join(im.get("tags", []))).lower())}">'
                    + pic +
                    f'<figcaption>{note}<span class="t">{html.escape(im.get("title", "")[:90])}</span>'
                    f'<span class="c">{html.escape((im.get("creator") or "unknown")[:60])} · {html.escape(im.get("license", ""))}</span>'
                    f'<span class="tags">{tags}</span><code>{html.escape(ref)}</code></figcaption></figure>')
            if cards:
                pools_html.append(f'<section id="{name}"><h3>{name} <small>{len(cards)} · {html.escape(BLURB.get(name, ""))}</small></h3><div class="grid">{"".join(cards)}</div></section>')
        if pools_html:
            sections.append(f'<h2>{html.escape(gname)}</h2>' + "".join(pools_html))
    nav = " ".join(f'<a href="#{n}">{n}</a>' for _, ns in GROUPS for n in ns if os.path.exists(os.path.join(HERE, "pools", f"{n}.json")))
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Align image library</title><meta name="claude:search" content="A browsable library of open-licence pictures and video clips for Align reels: nebulae, star atlases, zodiac art, tarot, souls and lovers in painting, auras, roses and fire. Each is shown cropped tall like a reel, with its credit, licence, tags and a ref to paste into a script. Searchable by word."><style>
:root{{color-scheme:dark;--bg:#0b0620;--raised:#1a1038;--bone:#efe6d6;--muted:#b3a6c4;--gold:#f2c75c;--pink:#ff6ad5}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--bone);font:15px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}}
header{{padding:40px 24px 16px;max-width:1400px;margin:auto}} h1{{font:italic 500 44px/1.1 Georgia,serif;margin:0 0 8px}}
header p{{color:var(--muted);max-width:760px;margin:6px 0}} nav{{position:sticky;top:0;z-index:2;background:rgba(11,6,32,.92);backdrop-filter:blur(8px);padding:10px 24px;display:flex;gap:6px;flex-wrap:wrap;align-items:center;border-bottom:1px solid rgba(179,166,196,.18)}}
nav a{{color:var(--bone);text-decoration:none;font-size:13px;padding:4px 10px;border-radius:999px;border:1px solid rgba(179,166,196,.25)}} nav a:hover{{border-color:var(--gold)}}
nav input{{margin-left:auto;background:var(--raised);border:1px solid rgba(179,166,196,.3);color:var(--bone);border-radius:999px;padding:6px 14px;min-width:220px;font-size:14px}}
main{{max-width:1400px;margin:auto;padding:0 24px 80px}} h2{{font:italic 500 32px Georgia,serif;margin:44px 0 4px;color:var(--gold)}}
h3{{font-size:18px;margin:26px 0 12px;font-weight:650}} h3 small{{font-weight:400;color:var(--muted);font-size:13px;margin-left:8px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}}
figure{{margin:0;background:var(--raised);border-radius:14px;overflow:hidden;border:1px solid rgba(179,166,196,.16)}}
figure img,.sp{{display:block;width:100%;aspect-ratio:9/16;object-fit:cover;background-repeat:no-repeat}} figure.clip img{{aspect-ratio:27/16}}
.grid:has(.clip){{grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}}
figcaption{{padding:8px 10px 10px;font-size:11.5px;display:flex;flex-direction:column;gap:3px}} figcaption b{{color:var(--gold);font-weight:600}}
.t{{color:var(--bone)}} .c{{color:var(--muted)}} .tags i{{font-style:normal;font-size:10.5px;color:var(--pink);margin-right:5px}}
code{{font-size:10px;color:var(--muted);user-select:all;word-break:break-all}} .hide{{display:none}}
</style></head><body><header><h1>The Align image library</h1>
<p>{count} pictures and clips for the manifesto reels: zodiac, auras, souls, stars and space. Each is shown cropped 9:16, the way a reel frames it. All are public domain, CC0, CC BY or CC BY-SA. Tap a picture for its source page and full credit. Credit CC BY / BY-SA work in the post caption (the renderer writes the credits file for you).</p>
<p>To use one in a script, paste its ref (e.g. <code>@nebula/…</code>), or ask by pool and tag (<code>@nebula#heart</code>).</p></header>
<nav>{nav}<input id="q" placeholder="Search: rose, veil, leo, gold…"></nav><main>{"".join(sections)}</main>
<script>const q=document.getElementById('q');q.addEventListener('input',()=>{{const v=q.value.trim().toLowerCase();document.querySelectorAll('figure').forEach(f=>f.classList.toggle('hide',!!v&&!f.dataset.s.includes(v)))}})</script>
</body></html>"""
    for pool, ims in SPRITES.items():
        rows = -(-len(ims) // 10)
        sheet = Image.new("RGB", (TW * 10, TH * rows), (11, 6, 32))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % 10) * TW, (i // 10) * TH))
        sheet.save(os.path.join(OUT, f"sprite-{pool}.jpg"), quality=70)
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(page)
    print(f"{count} items → {os.path.relpath(os.path.join(OUT, 'index.html'))} ({os.path.getsize(os.path.join(OUT, 'index.html')) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
