"""Build page/: the review page for the Petit Beignets venue edition (previews as webp beside index.html)."""
import html, pathlib
from PIL import Image
D = pathlib.Path(__file__).parent; P = D/'page'; (P/'img').mkdir(parents=True, exist_ok=True)
for f in (P/'img').glob('*.webp'): f.unlink()
USED = set()
def use(n):
    if n not in USED:
        USED.add(n); im = Image.open(D/'preview'/(n+'.png')); im.thumbnail((520, 728)); im.save(P/'img'/(n+'.webp'), quality=86)
    return n
b = Image.open(D/'art/badge.png'); b.thumbnail((200, 200)); b.save(P/'img/badge.webp', quality=90)
TN = {'C': 'Common', 'MR': 'Myth rare · silver', 'GR': 'Gold rare', 'UR': 'Ultra rare · pearl', 'SR': 'Secret rare'}
fig = lambda n, cap: f'<figure><img src="img/{use(n)}.webp" alt="{html.escape(cap)}" loading="lazy" width="520" height="728"><figcaption>{html.escape(cap)}</figcaption></figure>'

LADDER = [(f'house-place-{t}', TN[t]) for t in ['C', 'MR', 'GR', 'UR', 'SR']]
MENU = [('house-beignet-C', 'Beignets'), ('house-matcha-C', 'Matcha'), ('house-tapioca-C', 'Tapioca'),
        ('house-coffee-C', 'Cà Phê'), ('house-banhmi-C', 'Bánh Mì'), ('house-matcha-GR', 'Matcha · gold')]
TIERS = [('C', 'Common'), ('GR', 'Gold rare'), ('SR', 'Secret rare')]
HERO = [
  ('dust', 'Dusted', 'Powdered Sugar', 'Their mascot made of nothing but sifted sugar on a cocoa ground: the owner’s special move as a card. Each grain is placed, thicker in the middle and thin at the cheeks, so it reads like a stencil someone actually dusted.'),
  ('chrome', 'Chrome', 'Beignets', 'The mascot cast as a polished chrome toy, sugar specks and all. Common is silver on shop orange, gold rare is solid gold on black, and the secret is a prism finish on a rainbow burst.'),
  ('neon', 'After Hours', 'Petit Beignets', 'The mascot as a neon sign over brick, tubes traced from the logo’s own outline. Gold rare runs warm gold tubes; the secret is the sign at full size.'),
  ('glass', 'Cathedral', 'Petit Beignets', 'A stained-glass window with the mascot as the sun. Built from the logo, leaded panes and all.'),
  ('patent', 'Patent No. 249', 'Beignets', '“Beignet, with arms.” A patent drawing with callouts for sugar, smile, blush and the arm for sharing. Blueprint, then orange, then gold line on black.'),
  ('royal', 'Royal St.', 'Beignets', 'The mascot peeking from behind a balcony in a 1901 photo of Royal Street, New Orleans. Sepia, then hand-tinted colour, then the whole street edge to edge.'),
  ('ukiyo', 'Tea Hills', 'Matcha', 'The mascot as a woodblock figure in Hokusai’s tea fields, for the matcha people drive across town for. Name slip and a red PB 249 seal.'),
  ('flash', 'Flash', 'Powdered Sugar', 'A tattoo-shop flash sheet: bold outline, banner, stars. The kind of thing people would actually get inked.'),
  ('riso', 'Riso', 'Bánh Mì', 'Two-ink risograph: orange halftone and brown, under a giant overprinted BEIG/NETS.'),
]
ORANGE = [
  ('riso2', 'Riso menu series', 'Your favourite, made into a series. The giant word is always the orange drum. The mascot is printed in a second ink that changes with the menu item: brown for beignets, green for matcha, purple for boba, fluoro pink for powdered sugar, teal for cà phê. The secret prints on orange paper with the word in cream.'),
  ('pop', 'Pop · “Haha, special move!”', 'A comic panel in orange Ben-Day dots, with the owner’s line in a speech bubble and a POOF! of sugar. Gold rare gets a gold burst; the secret is the mascot at full size.'),
  ('poster', 'Poster · 249', 'A Swiss poster: an orange field and the street number as the picture, with the address set in mono. Gold rare has gold numerals; the secret is orange on black.'),
  ('crate', 'Crate label', 'An old citrus-crate label: orange sunburst, arched name, navy frame, the mascot with engraved shading. Gold rare turns the rays gold.'),
  ('sun', 'Seventies', 'Sunset stripes in brown, rust, orange and mustard behind a flat cream mascot, with “Boba worth the detour” on top.'),
  ('lino', 'Linocut', 'One orange ink, hand-carved: the body is cut in contour lines that follow its own shape. Gold rare prints in gold; the secret flips to cream ink on orange.'),
]
RMENU = [('or-riso2-beignet', 'Beignets · brown'), ('or-riso2-C', 'Matcha · green'), ('or-riso2-tapioca', 'Boba · purple'), ('or-riso2-sugar', 'Sugar · pink'), ('or-riso2-coffee', 'Cà phê · teal')]
POW = [('hero-dust-C', 'Sugar'), ('hero-dust-matcha', 'Matcha'), ('hero-dust-taro', 'Taro'), ('hero-dust-thai', 'Thai tea'), ('hero-dust-cocoa', 'Cocoa')]
LOGO_L = [(f'logo-place-{t}', TN[t]) for t in ['C', 'MR', 'GR', 'UR', 'SR']]
LOGO_M = [('logo-beignet-C', 'Beignets'), ('logo-matcha-C', 'Matcha'), ('logo-tapioca-C', 'Tapioca'), ('logo-coffee-C', 'Cà Phê'), ('logo-banhmi-C', 'Bánh Mì'), ('logo-sugar-C', 'Powdered Sugar')]
logo = f'''<section><h2>The OG card ladder, orange, with their logo</h2><p>Our regular card frame, in Petit Beignets orange, with their logo in the middle of the art window. Each step up the ladder changes the window: a warm orange glow dusted with powdered sugar for common, then satin silver, polished gold, pearl, and a gold-stamped logo on cream for the secret.</p>
<div class="row five">{"".join(fig(n, c) for n, c in LOGO_L)}</div>
<p style="margin-top:22px">The menu set at common: the same orange glow, washed from one corner with each item’s colour.</p>
<div class="row six">{"".join(fig(n, c) for n, c in LOGO_M)}</div></section>'''
EVS = [
  ('Classic event card', 'Direction A from the Sanman Studios cards: a real card frame in the shop’s orange. A name bar with a gold “11·8” coin for their hours (like the “1·9” date coin), the art window, a type line (every card is a Date: “Date — Petit Beignets”, “Date — Fusion”) with their badge as the set symbol, a cream rules box with the invite as card text and a flavour line, and a collector line: 041/100 · PB-249 · ◆ RARE.', [('ev-classic-table', 'Table for Two'), ('ev-classic-special', 'Special Move')]),
  ('Fusion pairs', 'Direction B: each card names its partner, with a thumbnail of it in the rules box. Two holders find each other and claim something sweet at the counter. ATK 11AM / DEF 8PM, their hours.', [('ev-fusion-bite', 'First Bite · fuses with Green Light'), ('ev-fusion-green', 'Green Light · fuses with First Bite'), ('ev-fusion-straws', 'Two Straws · fuses with Slow Drip'), ('ev-fusion-drip', 'Slow Drip · fuses with Two Straws')]),
  ('Full-art secret rare', 'Direction C, and the style the final launch cards used: borderless art with a gold edge, a holo sheen, and the text on frosted glass. ★ SECRET RARE for #1, ★ RARE for the rest.', [('ev-full-rush', 'Sugar Rush · secret rare'), ('ev-full-sweet', 'Table for Two · rare')]),
  ('Poster invite and the shared back', 'The original “now” card, a picture with the invite centred on it, and one shared back for every card: the Align mark, the seed of life and the QR code, in the venue’s orange.', [('ev-invite-table', 'Poster invite'), ('ev-back-table', 'Shared back')]),
]
ev = '<section><h2 style="font-size:40px">Every Sanman Studios style, for Petit Beignets</h2><p>All the directions from the Jan 9 beta party card ideas, rebuilt for the venue.</p></section>' + ''.join(
  f'<section><h2>{t}</h2><p>{d}</p><div class="row" style="--n:{max(3, len(c))};max-width:none">{"".join(fig(n, cap) for n, cap in c)}</div></section>' for t, d, c in EVS)
RULES = [('rules-place-plain', 'Date Spot · common'), ('rules-place-popout', 'Date Spot · frame break'), ('rules-sugar-gold', 'Special Move · gold'), ('rules-place-promo', 'Date Spot · Opening Night promo'),
  ('rules-beignet-holo', 'Beignets · fuses with Matcha'), ('rules-matcha-holo', 'Matcha · fuses with Beignets'), ('rules-tapioca-reverse', 'Tapioca · Two Straws'), ('rules-coffee-etched', 'Cà Phê · After Dark'), ('rules-banhmi-extended', 'Bánh Mì · Two Cultures')]
rules = f'''<section><h2>Card-game rules, like the Sanman Studios cards</h2><p>The body of the card is now played like a game card, the way the Jan 9 beta party cards were. Spark, Clash and Align are gone. Each card gets a type line, and every card’s type is Date (“Date — Petit Beignets”, “Date — Special Move”), a gold coin for a party of two, a rules box written as card text, a flavour line and a playful stat line. Beignets and Matcha are a fusion pair: each names its partner, so two holders find each other and claim something at the counter.</p>
<div class="row five">{"".join(fig(n, c) for n, c in RULES[:5])}</div>
<div class="row" style="--n:4;max-width:none">{"".join(fig(n, c) for n, c in RULES[5:])}</div>
<ul><li><b>Date Spot.</b> “Your table is ready… When this card enters, order for each other.” ATK 11AM / DEF 8PM, their hours.</li>
<li><b>Powdered Sugar, Date — Special Move.</b> “Dust everyone within reach. Every player who laughs draws a beignet.” “Haha, special move.” — the owner. SUGAR ∞ / DIGNITY 0.</li>
<li><b>Tapioca, Date — Two Straws.</b> “Reach the pearls together and you are Aligned.”</li>
<li><b>Cà Phê, Date — After Dark.</b> “Skip your next turn to keep talking. The right one waits.”</li>
<li><b>Bánh Mì, Date — Two Cultures.</b> “Split it in half. Each half counts as a whole.” CRUNCH 3 / CILANTRO ?</li></ul>
<p style="margin-top:10px">All card text is a draft, and the fusion reward is a placeholder until the offer is set.</p></section>'''
TCG = [
  ('tcg-reverse', 'Reverse holo', 'Everything foil except the art. A common upgrade most TCGs use so even “bulk” pulls shine.'),
  ('tcg-holo', 'Holo rare', 'Only the art window is foil, with sugar sparkles. The classic first chase card.'),
  ('tcg-etched', 'Textured foil', 'An embossed lattice of stars and sugar grains you can feel, foil showing through it.'),
  ('tcg-extended', 'Extended art', 'The window runs to the panel’s edges. Same card, more picture.'),
  ('tcg-fullart', 'Full art', 'The orange glow is the whole card; the logo sits big and the text rides on a soft fade.'),
  ('tcg-popout', 'Frame break', 'The mascot climbs out over the frame and the title drops into the window. The card people will show off.'),
  ('tcg-gold', 'Gold', 'Top rarity: the whole card in one metal, the logo stamped in gold. Two in the run.'),
  ('tcg-serial', 'Serialized 1/1', 'The frame break plus foil and a gold “1/1 pilot” plate. Exactly one exists, the grail.'),
  ('tcg-promo', 'Event promo', 'An “Opening Night 2026” foil stamp, only handed out at the launch date night.'),
]
LADDER2 = [('Common', 'Orange glow', 44), ('Reverse holo', 'All but art in foil', 24), ('Holo', 'Foil art', 14), ('Textured', 'Embossed foil', 8), ('Full art / Extended', '', 6), ('Frame break', 'Alt art', 2), ('Gold', '', 1), ('Serialized 1/1', '', 1)]
tcg = f'''<section><h2>Studied from other TCGs</h2><p>The big trading card games build the chase out of finish, not just colour. Their common pattern: plain commons, then foil on the art, foil everywhere but the art, textured foil, art that breaks out of the frame or fills the card, a gold rare, and a tiny numbered run. These are those techniques on our OG card with the Petit Beignets logo. On press, the shimmer here becomes real foil, emboss and spot gloss.</p>
<div class="row five">{"".join(fig(n, t) for n, t, _ in TCG[:5])}</div>
<div class="row" style="--n:4;max-width:none">{"".join(fig(n, t) for n, t, _ in TCG[5:])}</div>
<ul>{"".join(f"<li><b>{t}.</b> {d}</li>" for _, t, d in TCG)}</ul>
<p style="margin-top:14px">A ladder for the 100-card pilot, the way the TCGs weight it:</p>
<div class="plan">{"".join(f'<div class="bar"><span>{t}</span><i style="width:{n*2}%"></i><b>{n}</b></div>' for t, _, n in LADDER2)}</div></section>'''
orange = ''.join(f'<section><h2>{t}</h2><p>{d}</p><div class="row">{"".join(fig(f"or-{k}-{x}", n) for x, n in TIERS)}</div>' + (f'<div class="row five">{"".join(fig(n, c) for n, c in RMENU)}</div>' if k == 'riso2' else '') + '</section>' for k, t, d in ORANGE)
hero = ''.join(f'<section><h2>{t}</h2><p>{d}</p><div class="row">{"".join(fig(f"hero-{k}-{x}", n) for x, n in TIERS)}</div></section>' for k, t, _, d in HERO)
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Petit Beignets venue edition</title>
<meta name="claude:search" content="Design review of collectible date cards for a Houston café that serves beignets, matcha, boba and bánh mì. Leads with the house card frame in orange with the café's logo in the art window at five rarities and six menu commons, then six orange print styles (a riso menu series in five inks, pop art, Swiss poster, crate label, seventies stripes, linocut), then the café's mascot in nine art styles (powdered sugar, chrome, neon, stained glass, patent drawing, vintage photo, woodblock print, tattoo flash, riso), each at common, gold rare and secret rare, plus flavour variants and the earlier round for comparison. Laid out as rows of trading cards on a dark cocoa page with orange accents.">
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
.row{{display:grid;grid-template-columns:repeat(var(--n,3),minmax(0,1fr));gap:18px;margin-top:18px;max-width:920px}}
.row.five,.row.six{{max-width:none}}
.row.five{{--n:5}} .row.six{{--n:6}}
figure{{margin:0}} figure img{{width:100%;height:auto;display:block;filter:drop-shadow(0 8px 16px rgba(0,0,0,.45))}}
figcaption{{font-size:15px;color:var(--mut);text-align:center;margin-top:8px}}
.band{{background:var(--bg2);margin-top:40px;padding:8px 0 40px}}
.plan{{display:grid;gap:8px;margin-top:16px;max-width:720px}}
.bar{{display:grid;grid-template-columns:11em minmax(0,1fr) 3em;gap:12px;align-items:center}}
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
<p>Latest: every style from the Sanman Studios Jan 9 card ideas, rebuilt for Petit Beignets: the classic event card, fusion pairs, the full-art secret rare on frosted glass, the poster invite and a shared back.</p>
<p>Below that: the orange print styles (the riso menu series, pop, poster, crate, seventies, linocut) and round three, the mascot in nine processes.</p></div>
<div class="fan">{"".join(f'<img src="img/{use(n)}.webp" alt="">' for n in ["ev-classic-table", "ev-full-rush", "ev-fusion-bite"])}</div></div></header>
<main class="w">
{ev}
{rules}
{tcg}
{logo}
<section><h2 style="font-size:40px;padding-top:24px">Round four · orange print styles</h2></section>
{orange}
<section><h2 style="font-size:40px;padding-top:24px">Round three · the mascot in nine processes</h2></section>
{hero}
<section><h2>Dusted · the powder set</h2><p>The sugar stencil in the flavours on their menu. These are the commons people trade to complete a row.</p>
<div class="row five">{"".join(fig(n, c) for n, c in POW)}</div></section>
<section><h2>Round two, for reference</h2><p>The house frame with archival plates, which you passed on. Kept here so the comparison is easy.</p>
<div class="row six">{"".join(fig(n, c) for n, c in [("house-place-C", "House · common"), ("house-place-GR", "House · gold"), ("house-place-UR", "House · pearl"), ("neon-GR", "Neon"), ("postcard-GR", "Postcard"), ("porc-GR", "Porcelain")])}</div></section>
</main>
<div class="band"><div class="w"><section><h2>Pilot run · 100 cards</h2><p>Pick three or four of the art processes for the pilot. Commons spread across the menu, gold rares at about one in four, and the secret full-art cards kept very scarce, so the chase brings people back.</p>
<div class="plan">{"".join(f'<div class="bar"><span>{t}</span><i style="width:{n}%"></i><b>{n}</b></div>' for t, n in [("Common", 70), ("Gold rare (GR)", 24), ("Secret rare (SR)", 6)])}</div>
<ul><li>For print we need the shop’s original logo file; the badge here is cut from an Instagram screenshot.</li>
<li>Each card’s back can carry the app QR to redeem; the offer itself is still to be set.</li></ul></section></div></div>
<footer class="w">Venue facts: <a href="https://www.petitbeignets.store">petitbeignets.store</a>, <a href="https://communityimpact.com/houston/spring-klein/dining/2024/08/20/petit-beignets-and-tapioca-now-serving-brunch-drinks-in-north-houston">Community Impact</a>. Badge and mascot from Petit Beignets’ logo; archival plates are public domain or CC0 (list in the repository). A design proposal, not an official Petit Beignets page.</footer>
</body></html>'''
(P/'index.html').write_text(page)
print('page', len(list((P/'img').glob('*.webp'))), 'images')
