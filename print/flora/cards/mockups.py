"""Physical mockups for the Flora Aries finals: clear card over a plant, SR with a seed-paper tab, gilded-edge stack."""
import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from pathlib import Path
D = Path(__file__).parent; O = D/'out'; M = D/'mock'
B = 75  # 9pt bleed at 600 dpi
def trim(name, r=95):
    im = Image.open(O/f'{name}.png').convert('RGBA'); im = im.crop((B, B, im.width-B, im.height-B))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255)
    a = np.minimum(np.array(im.split()[-1]), np.array(m)); im.putalpha(Image.fromarray(a)); return im
def shadow(canvas, im, xy, blur=40, off=(18, 28), op=150):
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[-1].point(lambda v: v*op//255))
    pad = blur*3; big = Image.new('RGBA', (im.width+2*pad, im.height+2*pad), (0, 0, 0, 0)); big.paste(s, (pad, pad))
    canvas.alpha_composite(big.filter(ImageFilter.GaussianBlur(blur)), (xy[0]-pad+off[0], xy[1]-pad+off[1])); canvas.alpha_composite(im, xy)
F = D/'../../houston-cards/fonts'
def font(sz, mono=False):
    for f in ([F/'space-mono-latin-400-normal.woff2', '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf'] if mono else [F/'eb-garamond-latin-400-italic.woff2', '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf']):
        try: return ImageFont.truetype(f, sz)
        except OSError: pass
    return ImageFont.load_default()

# 1. clear card laid on the plant it shows: the plate shows through everywhere the ink doesn't cover
bg = Image.open(D/'crops/ur-seder-thistle.jpg').convert('RGB')
W, H = 2600, 3000; k = max(W/bg.width, H/bg.height); bg = bg.resize((int(bg.width*k)+1, int(bg.height*k)+1)).crop((0, 0, W, H))
bg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(0.8)).enhance(0.42).convert('RGBA')
c = trim('aries-clear'); c = c.rotate(-6, expand=True, resample=Image.BICUBIC)
sheen = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sheen)
for i in range(0, c.width+c.height, 6):
    a = int(40*max(0, 1-abs(i-(c.width+c.height)*0.38)/260)); d.line((i, 0, i-c.height, c.height), fill=(255, 255, 255, a), width=6)
sheen.putalpha(Image.fromarray(np.minimum(np.array(sheen.split()[-1]), np.array(c.split()[-1]))))
c.alpha_composite(sheen); shadow(bg, c, ((W-c.width)//2, (H-c.height)//2), blur=30, off=(10, 18), op=90)
bg.convert('RGB').save(M/'clear-on-plant.jpg', quality=90)

# 2. SR card with a perforated seed-paper tab: tear it off, plant it
card = trim('aries-SR', r=0); cw, ch = card.size; tab = 560
W, H = cw+500, ch+tab+500; bg = Image.new('RGBA', (W, H), (34, 44, 36, 255))
paper = Image.new('RGBA', (cw, ch+tab), (236, 228, 208, 255)); rnd = random.Random(7); d = ImageDraw.Draw(paper)
for _ in range(1800):  # seed-paper flecks: petals, fibres, seeds
    x, y = rnd.randrange(cw), ch+rnd.randrange(tab)
    if 0.2*tab < y-ch < 0.88*tab and rnd.random() < .85: continue  # keep the type readable
    r = rnd.choice([2, 3, 4, 6]); col = rnd.choice([(150, 110, 170), (120, 140, 90), (90, 70, 50), (200, 180, 150), (170, 90, 110)])
    if rnd.random() < .3: d.line((x, y, x+rnd.randint(-14, 14), y+rnd.randint(-14, 14)), fill=col+(200,), width=2)
    else: d.ellipse((x-r, y-r, x+r, y+r), fill=col+(rnd.randint(120, 230),))
paper.paste(card, (0, 0))
for x in range(30, cw-20, 34): d.ellipse((x-7, ch-7, x+7, ch+7), fill=(34, 44, 36, 255))
f1, f2 = font(120), font(34, True)
d.text((cw//2, ch+tab*0.36), 'Plant me.', font=f1, fill=(70, 40, 30, 255), anchor='mm')
d.text((cw//2, ch+tab*0.62), 'BLESSED THISTLE · SEED PAPER · SOW MAR 21 – APR 19', font=f2, fill=(90, 55, 40, 255), anchor='mm')
d.text((cw//2, ch+tab*0.78), 'TEAR AT THE LINE · SOAK 1 HR · 1/4 IN DEEP · FULL SUN', font=f2, fill=(90, 55, 40, 255), anchor='mm')
m = Image.new('L', paper.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *paper.size), 95, fill=255)
paper.putalpha(m); shadow(bg, paper, (250, 250)); bg.convert('RGB').save(M/'seed-tab.jpg', quality=90)

# 3. the five tiers fanned, each with its own edge: plain, silver, gold, pearl, red-gilt
tiers = [('aries-C', [(250, 246, 238)]), ('aries-MR', [(150, 155, 165), (235, 238, 242), (130, 135, 145)]),
         ('aries-GR', [(168, 123, 38), (255, 230, 150), (181, 134, 46)]), ('aries-UR', [(220, 200, 255), (200, 255, 240), (255, 220, 240), (210, 220, 255)]),
         ('aries-SR', [(120, 20, 25), (230, 190, 90), (120, 20, 25)])]
W, H = 6000, 3700; bg = Image.new('RGBA', (W, H), (27, 22, 46, 255))
for i, (name, cols) in enumerate(tiers):
    im = trim(name); e = 26; big = Image.new('RGBA', (im.width+2*e, im.height+2*e), (0, 0, 0, 0))
    y = np.linspace(0, 1, big.height)[:, None]*np.ones((1, big.width)); x = np.linspace(0, 1, big.width)[None, :]*np.ones((big.height, 1)); t = ((x+y)/2*len(cols)*1.5) % 1
    stops = np.array(cols+[cols[0]], float); pos = np.linspace(0, 1, len(stops)); rgb = np.stack([np.interp(t, pos, stops[:, k]) for k in range(3)], -1)
    edge = Image.fromarray(rgb.astype('uint8')).convert('RGBA'); m = Image.new('L', big.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *big.size), 95+e, fill=255); edge.putalpha(m)
    edge.alpha_composite(im, (e, e)); r = edge.rotate((i-2)*-11, expand=True, resample=Image.BICUBIC)
    shadow(bg, r, (W//2-r.width//2+(i-2)*820, H//2-r.height//2+abs(i-2)*150+60), blur=36)
d = ImageDraw.Draw(bg); f = font(46, True)
for i, t in enumerate(['C · PLAIN EDGE', 'MR · SILVER EDGE', 'GR · GOLD EDGE', 'UR · PEARL EDGE', 'SR · RED GILT']):
    d.text((W//2+(i-2)*900, H-120), t, font=f, fill=(225, 215, 245, 255), anchor='mm')
bg.convert('RGB').save(M/'edge-stack.jpg', quality=88)
print('ok')
