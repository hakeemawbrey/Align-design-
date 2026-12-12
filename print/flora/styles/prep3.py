"""Art for directions 13-18: Emperor (tarot), Stained Glass, Riso, Field Guide, Delft, Sampler."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
from pathlib import Path
D = Path(__file__).parent; PL = D/'../cards/plates'; CR = D/'../cards/crops'; A = D/'art'
Image.MAX_IMAGE_PIXELS = None
rng = np.random.default_rng(7)

# 13 EMPEROR: Walter Crane's Carduus Benedictus (1906) - a crowned, sceptred old king. Tarot IV, The Emperor, is Aries.
im = Image.open(PL/'sr-crane-thistle.jpg').convert('RGB'); w, h = im.size
box = (0.265, 0.205, 0.80, 0.925); c = im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))
paper = tuple(int(v) for v in np.median(np.asarray(c)[:40, -200:].reshape(-1, 3), 0))
cw, ch = c.size; wm = Image.new('L', c.size, 0); d = ImageDraw.Draw(wm)
def wipe(x0, y0, x1, y1):   # page coordinates -> paint the book's lettering out with its own paper, feathered
    d.rectangle(((x0-box[0])/(box[2]-box[0])*cw, (y0-box[1])/(box[3]-box[1])*ch, (x1-box[0])/(box[2]-box[0])*cw, (y1-box[1])/(box[3]-box[1])*ch), fill=255)
wipe(0.265, 0.205, 0.425, 0.372); wipe(0.42, 0.205, 0.447, 0.312); wipe(0.73, 0.32, 0.80, 0.40); wipe(0.265, 0.205, 0.45, 0.228)
fillc = Image.new('RGB', c.size, paper); noise = (rng.normal(0, 3, (ch, cw, 1))).astype('float32')
fillc = Image.fromarray(np.clip(np.asarray(fillc, 'float32')+noise, 0, 255).astype('uint8'))
c = Image.composite(fillc, c, wm.filter(ImageFilter.GaussianBlur(10)))
c.save(A/'emp-crane.jpg', quality=92)

# a plant map from the Ming woodcut: 0 ground, 1 leaf, 2 vein (the white cuts in the black), 3 flower head
ink = np.asarray(Image.open(A/'wood-ink.png').split()[-1], float)/255
Hm, Wm = ink.shape; inkb = (ink > 0.45).astype('uint8')
solid = cv2.morphologyEx(inkb, cv2.MORPH_CLOSE, np.ones((15, 15), 'uint8'))
cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); solid = cv2.drawContours(np.zeros_like(solid), cs, -1, 1, -1)
vein = (solid > 0) & (inkb == 0)
pmap = np.zeros((Hm, Wm), 'uint8'); pmap[solid > 0] = 1; pmap[vein] = 2
ys, xs = np.nonzero(solid); top = ys.min(); hgt = ys.max()-top
n, comp, st, cent = cv2.connectedComponentsWithStats(((pmap == 1)).astype('uint8'))
for i in range(1, n):
    cy = (cent[i, 1]-top)/hgt
    if cy < 0.07 or (cy < 0.33 and st[i, cv2.CC_STAT_AREA] < 0.004*solid.sum()): pmap[comp == i] = 3
np.save(A/'plantmap.npy', pmap)

# 14 STAINED GLASS: leaves in emerald panes, veins as leads, heads in amethyst, diamond quarries behind
H, W = Hm, Wm; yy, xx = np.mgrid[0:H, 0:W]
n, panes = cv2.connectedComponents(((pmap == 1) | (pmap == 3)).astype('uint8'))
GREENS = np.array([(30, 120, 70), (20, 96, 60), (60, 140, 72), (24, 110, 96), (44, 130, 58)], float)
PURPS = np.array([(176, 70, 200), (204, 80, 170), (150, 64, 196)], float)
q = 120; u = ((xx+yy)//q) % 2; v = ((xx-yy)//q) % 2
glass = np.where((u ^ v)[..., None] == 1, np.array([242, 230, 196], float), np.array([210, 226, 228], float))
for i in range(1, n):
    m = panes == i
    if not m.any(): continue
    glass[m] = PURPS[i % 3] if (pmap[m] == 3).mean() > 0.5 else GREENS[i % 5]
edge = cv2.morphologyEx((pmap > 0).astype('uint8'), cv2.MORPH_GRADIENT, np.ones((5, 5), 'uint8')) > 0
lead = (pmap == 2) | edge | ((((xx+yy) % q) < 3) | (((xx-yy) % q) < 3)) & (pmap == 0)
lead = cv2.dilate(lead.astype('uint8'), np.ones((3, 3), 'uint8')) > 0
streak = np.asarray(Image.fromarray((rng.random((H//6+1, W//50+1))*255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)), float)/255
light = 1.2-0.6*np.hypot(xx/W-0.5, yy/H-0.28)
g = glass*(0.78+0.34*streak)[..., None]*light[..., None]
g[lead] = (22, 18, 24)
hi = np.clip(cv2.GaussianBlur((~lead).astype('float32'), (0, 0), 1.6)-cv2.GaussianBlur((~lead).astype('float32'), (0, 0), 4.5), 0, 1)
g = np.clip(g + hi[..., None]*120, 0, 255)
Image.fromarray(g.astype('uint8')).save(A/'glass.jpg', quality=92)

# 15 RISO: Blery's etching as two misregistered riso drums - fluoro pink halftone over a blue one
bl = ImageOps.grayscale(Image.open(A/'noir-blery.jpg')); bl = bl.resize((1800, int(1800*bl.height/bl.width)), Image.LANCZOS)
gv = 1-np.asarray(bl, float)/255
def halftone(v, cell, ang):
    H, W = v.shape; yy, xx = np.mgrid[0:H, 0:W].astype(float); ca, sa = np.cos(ang), np.sin(ang)
    u = (xx*ca+yy*sa)/cell; t = (-xx*sa+yy*ca)/cell
    fu, ft = u-np.floor(u)-0.5, t-np.floor(t)-0.5; r = np.sqrt(fu**2+ft**2)
    vb = cv2.blur(v, (int(cell), int(cell)))
    return (r < np.sqrt(np.clip(vb, 0, 1)/np.pi)*1.05).astype(float)
pink = halftone(np.clip((gv-0.18)*1.6, 0, 1), 9, np.radians(15))
blue = halftone(np.clip((gv-0.25)*1.6, 0, 1), 11, np.radians(75)); blue = np.roll(blue, (6, -9), (0, 1))
paper = np.array([246, 240, 228], float); PINK = np.array([255, 72, 176], float); BLUE = np.array([0, 120, 191], float)
out = paper*np.ones(pink.shape+(3,))
out = out*(1-pink[..., None]*(1-PINK/255))      # riso inks overprint like multiply
out = out*(1-blue[..., None]*(1-BLUE/255))
out += rng.normal(0, 5, out.shape)
Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(A/'riso.jpg', quality=92)
Image.fromarray(np.dstack([np.full(pink.shape+(3,), (255, 72, 176)), pink*255]).astype('uint8'), 'RGBA').save(A/'riso-pink.png')

# 17 DELFT: Fuchs's thistle in cobalt line with a brushed wash, as one tile and as a six-tile panel
fu = np.asarray(Image.open(A/'fuchs-ink.png').split()[-1], float)/255
def delft(alpha, out):
    wash = cv2.GaussianBlur(cv2.dilate(alpha, np.ones((25, 25), 'uint8')), (0, 0), 14)
    wash = np.clip(wash*0.55, 0, 0.55)
    a = np.clip(np.maximum(alpha, wash), 0, 1)
    rgb = np.zeros(alpha.shape+(3,)); rgb[:] = (28, 58, 150)
    rgb = rgb*(alpha[..., None]) + np.array([70, 104, 190])*(1-alpha[..., None])
    Image.fromarray(np.dstack([rgb, a*255]).astype('uint8'), 'RGBA').save(A/out)
delft(fu, 'delft-plant.png')

# 18 SAMPLER: the plant map cross-stitched in a thread palette, ~52 stitches across
THREAD = {1: [(52, 104, 60), (74, 128, 70)], 2: [(150, 178, 110)], 3: [(126, 52, 138), (168, 76, 150)]}
def stitch(cols, out, metallic=False):
    pm = pmap.copy(); pm[cv2.dilate((pmap == 3).astype('uint8'), np.ones((17, 17), 'uint8')) > 0] = 3
    small = cv2.resize(pm, (cols, int(cols*Hm/Wm)), interpolation=cv2.INTER_NEAREST)
    S = 34; Hs, Ws = small.shape; cv = Image.new('RGBA', (Ws*S, Hs*S), (0, 0, 0, 0)); dd = ImageDraw.Draw(cv)
    for y in range(Hs):
        for x in range(Ws):
            k = int(small[y, x])
            if k == 0: continue
            col = THREAD[k][(x*7+y*3) % len(THREAD[k])]
            if metallic and k == 3: col = (214, 172, 82)
            if metallic and k == 2: col = (232, 200, 120)
            hl = tuple(min(255, int(v*1.3+20)) for v in col); x0, y0 = x*S+4, y*S+4; x1, y1 = x0+S-8, y0+S-8
            dd.line((x0, y0, x1, y1), fill=col+(255,), width=9); dd.line((x0, y1, x1, y0), fill=col+(255,), width=9)
            dd.line((x0+3, y1-6, x1-6, y0+3), fill=hl+(255,), width=3)
    sh = Image.new('RGBA', cv.size, (0, 0, 0, 0)); sh.putalpha(cv.split()[-1].point(lambda v: v*90//255))
    base = Image.new('RGBA', cv.size, (0, 0, 0, 0)); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3))); base.alpha_composite(cv)
    base.save(A/out)
stitch(52, 'sampler.png'); stitch(52, 'sampler-gold.png', metallic=True)
print('ok')
