"""Build page/: the review page for the Petit Beignets venue edition (previews as webp beside index.html)."""
import html, pathlib
from PIL import Image
D = pathlib.Path(__file__).parent; P = D/'page'; (P/'img').mkdir(parents=True, exist_ok=True)
for f in (D/'preview').glob('*.png'):
    im = Image.open(f); im.thumbnail((520, 728)); im.save(P/'img'/(f.stem+'.webp'), quality=86)
b = Image.open(D/'art/badge.png'); b.thumbnail((200, 200)); b.save(P/'img/badge.webp', quality=90)
TN = {'C': 'Common', 'MR': 'Myth rare · silver', 'GR': 'Gold rare', 'UR': 'Ultra rare · pearl', 'SR': 'Secret rare'}
fig = lambda n, cap: f'<figure><img src="img/{n}.webp" alt="{html.escape(cap)}" loading="lazy" width="520" height="728"><figcaption>{html.escape(cap)}</figcaption></figure>'

LADDER = [(f'house-place-{t}', TN[t]) for t in ['C', 'MR', 'GR', 'UR', 'SR']]
MENU = [('house-beignet-C', 'Beignets'), ('house-matcha-C', 'Matcha'), ('house-tapioca-C', 'Tapioca'),
        ('house-coffee-C', 'Cà Phê'), ('house-banhmi-C', 'Bánh Mì'), ('house-matcha-GR', 'Matcha · gold')]
DIRS = [
  ('neon', 'After hours', 'Their mascot as a neon sign over brick, with “beignets” in tube lettering. The tubes are traced from the logo’s own outline, so it is their character, not a lookalike. The gold-rare tubes run warm gold; the secret is the sign at full size.'),
  ('postcard', 'Postcard', 'A 1900s colour photochrom of New Orleans, mailed from Hwy 249. Big letters filled with the photo, their badge as the stamp, a Houston postmark, and the reads written on the message lines. The secret is the photo edge to edge.'),
  ('porc', 'Porcelain', 'A Vietnamese glazed dish in a lotus band, for the Saigon half of the kitchen. Common is cobalt; gold rare switches to the iron-red glaze with a gold rim; the secret is the whole plate.'),
  ('matcha', 'Matcha', 'The tea plant printed in gold leaf on jade green, for the drink people drive across town for. Close cousin of the Celestial jade card.'),
]
TIERS = [('C', 'Common'), ('GR', 'Gold rare'), ('SR', 'Secret rare')]
dirs = ''.join(f'<section><h2>{t}</h2><p>{d}</p><div class="row">{"".join(fig(f"{k}-{x}", n) for x, n in TIERS)}</div></section>' for k, t, d in DIRS)
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Petit Beignets venue edition</title>
<meta name="claude:search" content="Design review of collectible date cards for a Houston café that serves beignets, matcha, boba and bánh mì. Shows the house card frame with a rarity ladder, a menu set, and four alternate card styles: neon sign, vintage postcard, porcelain dish and gold-on-jade matcha, plus a secret powdered-sugar card. Laid out as rows of trading cards on a dark cocoa page with orange accents.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap">
<style>
:root{{color-scheme:dark;--bg:#1d120b;--bg2:#28180e;--ink:#f6ecdf;--mut:#c4ae98;--or:#ef8636}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "EB Garamond",Georgia,serif;overflow-x:clip}}
header{{background:var(--or);color:#2a1408}}
.w{{max-width:1240px;margin:0 auto;padding:0 20px}}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:32px;align-items:center;padding:48px 20px}}
.hero h1{{font:italic 400 clamp(36px,5vw,52px)/1.05 "EB Garamond",Georgia,serif;margin:0 0 12px}}
.hero p{{margin:0 0 10px;max-width:56ch;font-size:18px}}
.hero .fan{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}
.hero .fan img{{width:100%;height:auto;display:block;filter:drop-shadow(0 10px 18px rgba(60,20,0,.4))}}
.hero .fan img:nth-child(2){{transform:translateY(-14px)}}
.badge{{width:56px;height:56px;border-radius:50%;box-shadow:0 0 0 2px #2a1408;margin-bottom:14px}}
main section{{padding:44px 0 8px}}
h2{{font:italic 400 32px/1.1 "EB Garamond",Georgia,serif;margin:0 0 6px}}
section>p{{max-width:70ch;color:var(--mut);margin:0}}
.row{{display:grid;grid-template-columns:repeat(var(--n,3),minmax(0,1fr));gap:18px;margin-top:18px}}
.row.five{{--n:5}} .row.six{{--n:6}}
figure{{margin:0}} figure img{{width:100%;height:auto;display:block;filter:drop-shadow(0 8px 16px rgba(0,0,0,.45))}}
figcaption{{font-size:15px;color:var(--mut);text-align:center;margin-top:8px}}
.band{{background:var(--bg2);margin-top:40px;padding:8px 0 40px}}
.plan{{display:grid;gap:8px;margin-top:16px;max-width:720px}}
.bar{{display:grid;grid-template-columns:9em minmax(0,1fr) 3em;gap:12px;align-items:center}}
.bar i{{display:block;height:14px;border-radius:7px;background:var(--or)}}
.bar b{{text-align:right;font-variant-numeric:tabular-nums}}
ul{{max-width:72ch;color:var(--mut);padding-left:20px}} li{{margin:6px 0}}
a{{color:#ffb36a}}
footer{{color:var(--mut);font-size:15px;padding:24px 0 48px}}
@media(max-width:860px){{.hero{{grid-template-columns:minmax(0,1fr)}}.row.five,.row.six{{--n:3}}}}
@media(max-width:560px){{.row,.row.five,.row.six{{--n:2;gap:12px}}}}
</style></head><body>
<header><div class="w hero"><div><img class="badge" src="img/badge.webp" alt="Petit Beignets badge">
<h1>Petit Beignets venue edition</h1>
<p>Date-spot cards for Petit Beignets &amp; Tapioca on Hwy 249, made in the same family as Flora and Celestial: real archival art in the window, the house frame, and a rarity ladder worth chasing.</p>
<p>Orange leads. Their badge sits where the element orb goes, and “Powdered Sugar” is the secret card.</p></div>
<div class="fan">{"".join(f'<img src="img/{n}.webp" alt="">' for n in ["house-place-GR", "neon-C", "postcard-GR"])}</div></div></header>
<main class="w">
<section><h2>The house frame · rarity ladder</h2><p>The place card, “Petit Beignets · Date spot”, in the exact frame of the beta event card and Flora, with a warm pearl border. Each step up is a different finish on a real archival plate: printed, silver foil, gold foil, pearl, then gold stamped on cream.</p>
<div class="row five">{"".join(fig(n, c) for n, c in LADDER)}</div></section>
<section><h2>The menu set</h2><p>One card for each thing they are known for, each with its own plate: New Orleans for the beignets, the tea plant for matcha, cassava (where tapioca comes from) for the boba, the coffee plant for cà phê, and Vietnamese ceramics for bánh mì.</p>
<div class="row six">{"".join(fig(n, c) for n, c in MENU)}</div></section>
{dirs}
<section><h2>Secret · Powdered Sugar</h2><p>The owner’s special move. Cocoa ground, sugar dusting, the title set in powdered sugar and the sugar cane plate in gold. Two in the run.</p>
<div class="row" style="--n:4">{fig("sugar-SR", "This direction")}{fig("house-sugar-SR", "In the house frame")}</div></section>
</main>
<div class="band"><div class="w"><section><h2>Pilot run · 100 cards</h2><p>The house ladder, weighted so the top tiers stay scarce. Commons spread across the menu set so finishing the set brings people back.</p>
<div class="plan">{"".join(f'<div class="bar"><span>{t}</span><i style="width:{n}%"></i><b>{n}</b></div>' for t, n in [("Common", 60), ("Silver (MR)", 20), ("Gold (GR)", 12), ("Pearl (UR)", 6), ("Secret (SR)", 2)])}</div>
<ul><li>For print we need the shop’s original logo file; the badge here is cut from an Instagram screenshot.</li>
<li>Each card’s back can carry the app QR to redeem; the offer itself is still to be set.</li></ul></section></div></div>
<footer class="w">Venue facts: <a href="https://www.petitbeignets.store">petitbeignets.store</a>, <a href="https://communityimpact.com/houston/spring-klein/dining/2024/08/20/petit-beignets-and-tapioca-now-serving-brunch-drinks-in-north-houston">Community Impact</a>. Badge and mascot from Petit Beignets’ logo; archival plates are public domain or CC0 (list in the repository). A design proposal, not an official Petit Beignets page.</footer>
</body></html>'''
(P/'index.html').write_text(page)
print('page', len(list((P/'img').glob('*.webp'))), 'images')
