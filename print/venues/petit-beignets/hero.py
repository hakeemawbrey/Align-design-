# The mascot as the hero: clean high-res layers from the logo cut-out, then each art process the directions use.
# python3 hero.py [name...]   (dust chrome glass patent riso flash royal ukiyo)
import sys, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
WANT = sys.argv[1:]
want = lambda k: not WANT or k in WANT
def save(a, n):
    a = np.clip(a, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(f'art/h-{n}.png' if a.shape[-1] == 4 or a.ndim == 2 else f'art/h-{n}.jpg', **({'optimize': True} if a.shape[-1] == 4 else {'quality': 90}))
    print('saved', n, a.shape)

# ---------- layers (3x the logo cut-out, edges re-thresholded so they stay crisp) ----------
K = 3
src = np.asarray(Image.open('art/mascot.png').convert('RGBA')).astype(np.float32)
src = cv2.resize(src, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
H, W = src.shape[:2]; rgb = src[..., :3].clip(0, 255); A = (cv2.GaussianBlur(src[..., 3], (0, 0), 2) > 127)
crisp = lambda m, s=2.2: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s) > .5
OUT = crisp((rgb.sum(2) < 330) & A)
OUT = cv2.morphologyEx(OUT.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
inner = cv2.erode(A.astype(np.uint8), np.ones((70, 70), np.uint8)) > 0
n, lb, st, _ = cv2.connectedComponentsWithStats((OUT & inner).astype(np.uint8), 8)
FACE = np.zeros((H, W), bool)
for i in range(1, n):
    if st[i, 4] > 600 and st[i, 1] < .6*H: FACE |= lb == i
# the mouth's lighter inside (tongue and teeth) belongs to the face too
hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
BLUSH = crisp((hsv[..., 0] < 16) & (hsv[..., 1] > 105) & (hsv[..., 2] > 150) & A, 4)
BLUSH = cv2.morphologyEx(BLUSH.astype(np.uint8), cv2.MORPH_OPEN, np.ones((21, 21), np.uint8)) > 0
DOTS = (rgb.min(2) > 238) & A & ~OUT
n, lb, st, _ = cv2.connectedComponentsWithStats(DOTS.astype(np.uint8), 8)
DOTS = np.isin(lb, [i for i in range(1, n) if 20 < st[i, 4] < 900])
BODY = A & ~OUT
n, REG, rst, _ = cv2.connectedComponentsWithStats(BODY.astype(np.uint8), 4)
REGS = [i for i in range(1, n) if rst[i, 4] > 3000]
MAIN = max(REGS, key=lambda i: rst[i, 4])
LUM = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)/255
print('layers', W, H, 'regions', len(REGS))
def pad(a, p=90): return np.pad(a, ((p, p), (p, p)) + ((0, 0),)*(a.ndim - 2))

# ---------- 1. dust: the mascot sifted through a stencil in powder, on any dark ground ----------
if want('dust'):
    rng = np.random.default_rng(3)
    dome = np.zeros((H, W), np.float32)
    for i in REGS:
        d = cv2.distanceTransform((REG == i).astype(np.uint8), cv2.DIST_L2, 5); dome = np.maximum(dome, d / (d.max() + 1e-6))
    dens = np.clip(.42 + .75*dome**.6, 0, 1) * BODY
    dens = np.where(BLUSH, dens*.45, dens)             # the cheeks: a thinner sift
    dens = cv2.GaussianBlur(dens, (0, 0), 2.5)
    grain = rng.random((H, W)).astype(np.float32)
    fine = (grain < dens*.8).astype(np.float32)
    clumps = (rng.random((H, W)) > .9965).astype(np.float32) * BODY
    a = np.clip(cv2.GaussianBlur(fine, (0, 0), .9)*1.15 + cv2.GaussianBlur(dens, (0, 0), 6)*.55 + cv2.dilate(clumps, np.ones((5, 5), np.uint8))*.9, 0, 1)
    # a few loose grains blown past the stencil edge
    halo = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 24) * (1 - A) * (grain > .985)
    a = np.clip(a + halo*.8, 0, 1)
    a = pad(a)
    for name, col in [('sugar', (255, 252, 246)), ('matcha', (176, 206, 112)), ('taro', (206, 178, 232)), ('thai', (255, 168, 86)), ('cocoa', (196, 142, 92))]:
        save(np.dstack([np.broadcast_to(np.array(col, np.float32), a.shape + (3,)), a*255]), f'dust-{name}')

# ---------- 2. chrome: a height field from the drawing, lit like polished metal (silver, gold, holo) ----------
if want('chrome'):
    h = np.zeros((H, W), np.float32)
    for i in REGS:
        m = (REG == i).astype(np.float32); sz = np.sqrt(m.sum())
        p = cv2.GaussianBlur(m, (0, 0), sz*.16)*m; h = np.maximum(h, np.sqrt(np.clip(p/(p.max() + 1e-6), 0, 1)))
    h = h - cv2.GaussianBlur(FACE.astype(np.float32), (0, 0), 5)*.22
    h += cv2.GaussianBlur(DOTS.astype(np.float32), (0, 0), 3)*.12
    h = cv2.GaussianBlur(h, (0, 0), 3)
    gy, gx = np.gradient(h*300)
    nz = 1/np.sqrt(gx**2 + gy**2 + 1); nx, ny = -gx*nz, -gy*nz
    ry = ny*2*nz                                       # reflected ray, vertical component
    t = np.clip(.5 + ry*.9 + (np.arange(H)[:, None]/H - .5)*.35, 0, 1)
    def env(stops):
        st_ = np.array(stops, np.float32); x = t*(len(st_) - 1); i = np.clip(x.astype(int), 0, len(st_) - 2); f = (x - i)[..., None]
        return st_[i]*(1 - f) + st_[i + 1]*f
    spec = np.clip(nz, 0, 1)**40 * 255
    edge = cv2.GaussianBlur(OUT.astype(np.float32), (0, 0), 1.5)
    al = np.clip((A | OUT).astype(np.float32), 0, 1)
    def finish(c, name, line=(30, 24, 22)):
        c = c + spec[..., None]*.55
        c = c*(1 - edge[..., None]*.92) + np.array(line, np.float32)*edge[..., None]*.92
        save(pad(np.dstack([c, cv2.GaussianBlur(al, (0, 0), 1)*255])), name)
    SILVER = [(250, 252, 255), (170, 182, 200), (58, 64, 78), (222, 230, 240), (120, 132, 150), (255, 255, 255), (80, 86, 100)]
    GOLD = [(255, 246, 210), (238, 190, 92), (120, 74, 18), (252, 222, 140), (176, 120, 40), (255, 244, 200), (110, 66, 14)]
    finish(env(SILVER), 'chrome')
    finish(env(GOLD), 'chrome-gold', (60, 30, 6))
    ang = (np.arctan2(ny, nx)/np.pi + 1)/2*360 + h*120
    hsvc = np.dstack([(ang % 360)/2, np.full_like(h, 120), np.clip(env(SILVER).mean(2)*1.05, 0, 255)]).astype(np.uint8)
    holo = cv2.cvtColor(hsvc, cv2.COLOR_HSV2RGB).astype(np.float32)*.7 + env(SILVER)*.3
    finish(holo, 'chrome-holo')

# ---------- 3. glass: a stained-glass window, the mascot in amber, leaded, in a cathedral arch ----------
if want('glass'):
    rng = np.random.default_rng(11)
    GW, GH = 1500, 1950; img = np.zeros((GH, GW, 3), np.float32); lead = np.zeros((GH, GW), np.uint8)
    yy, xx = np.mgrid[0:GH, 0:GW]
    # arch: a round-headed window
    cx, top, r = GW/2, 140, GW*.42
    arch = ((np.abs(xx - cx) < r) & (yy > top + r)) | (((xx - cx)**2 + (yy - top - r)**2) < r**2)
    arch &= yy < GH - 90
    # place the mascot in the window
    ms = np.dstack([cv2.resize(x.astype(np.uint8)*255, None, fx=.46, fy=.46, interpolation=cv2.INTER_AREA) for x in (A, OUT, FACE, BLUSH, DOTS)]) > 127
    reg = cv2.resize(REG.astype(np.uint16), (ms.shape[1], ms.shape[0]), interpolation=cv2.INTER_NEAREST)
    oy, ox = int(GH*.40), int((GW - ms.shape[1])/2)
    sl = (slice(oy, oy + ms.shape[0]), slice(ox, ox + ms.shape[1]))
    MA = np.zeros((GH, GW), bool); MA[sl] = ms[..., 0]
    MO = np.zeros((GH, GW), bool); MO[sl] = ms[..., 1] | ms[..., 2]
    MB = np.zeros((GH, GW), bool); MB[sl] = ms[..., 3]
    MR = np.zeros((GH, GW), np.uint16); MR[sl] = reg * ms[..., 0]
    # background cells: a Voronoi of jittered points, jewel blues and violets, with an orange sun behind the mascot
    pts = np.array([(rng.uniform(0, GW), rng.uniform(0, GH)) for _ in range(150)], np.float32)
    sub = cv2.Subdiv2D((0, 0, GW, GH))
    for p in pts: sub.insert((float(p[0]), float(p[1])))
    facets, _ = sub.getVoronoiFacetList([])
    cells = np.zeros((GH, GW), np.int32)
    for k, f in enumerate(facets): cv2.fillConvexPoly(cells, f.astype(np.int32), k + 1)
    pal_bg = [(28, 56, 132), (42, 84, 168), (64, 40, 120), (24, 98, 140), (36, 64, 150), (90, 40, 110)]
    sun_d = np.sqrt((xx - cx)**2 + (yy - (oy + ms.shape[0]*.45))**2)
    for k in range(1, len(facets) + 1):
        m = cells == k; cy_ = yy[m].mean() if m.any() else 0; cx_ = xx[m].mean() if m.any() else 0
        dsun = np.hypot(cx_ - cx, cy_ - (oy + ms.shape[0]*.45))
        if dsun < GW*.36: col = [(246, 150, 52), (236, 120, 36), (252, 184, 84), (224, 100, 30)][k % 4]
        elif dsun < GW*.44: col = (252, 214, 120)
        else: col = pal_bg[k % len(pal_bg)]
        img[m] = col
    lead |= (cv2.morphologyEx(cells.astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0).astype(np.uint8)
    # sun rays: radial leading
    ang = np.arctan2(yy - (oy + ms.shape[0]*.45), xx - cx)
    ray = (np.abs(((ang/np.pi*18) % 1) - .5) < .012) & (sun_d > GW*.36) & (sun_d < GW*.44)
    # the mascot: amber body panes split into a few cells each, rose cheeks
    mp = np.array([(rng.uniform(ox, ox + ms.shape[1]), rng.uniform(oy, oy + ms.shape[0])) for _ in range(34)], np.float32)
    sub2 = cv2.Subdiv2D((0, 0, GW, GH))
    for p in mp: sub2.insert((float(p[0]), float(p[1])))
    f2, _ = sub2.getVoronoiFacetList([])
    mc = np.zeros((GH, GW), np.int32)
    for k, f in enumerate(f2): cv2.fillConvexPoly(mc, f.astype(np.int32), k + 1)
    amb = [(252, 214, 140), (246, 196, 112), (255, 228, 166), (240, 182, 96), (250, 206, 128)]
    body = MA & ~MO
    for k in range(1, len(f2) + 1):
        m = body & (mc == k); img[m] = amb[k % len(amb)]
    img[MB & body] = (232, 110, 104)
    lead2 = (cv2.morphologyEx((mc*body).astype(np.float32), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0) & body
    # glass texture, light falloff, and lead came
    tex = cv2.GaussianBlur(rng.random((GH, GW)).astype(np.float32), (0, 0), 7); tex = (tex - tex.mean())/tex.std()
    seed = cv2.GaussianBlur(rng.random((GH, GW)).astype(np.float32), (0, 0), 1.2); seed = (seed - seed.mean())/seed.std()
    light = np.clip(1.15 - np.hypot((xx - cx)/GW, (yy - GH*.5)/GH)*.9, .55, 1.2)
    img = img*(1 + tex[..., None]*.07 + seed[..., None]*.025)*light[..., None]
    L = lead.astype(bool) | ray | lead2 | MO
    L = cv2.dilate(L.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    L |= cv2.dilate(MO.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    img[L] = (22, 18, 20)
    # stone tracery around the arch
    frame = cv2.dilate(arch.astype(np.uint8), np.ones((70, 70), np.uint8)) > 0
    out = np.zeros((GH, GW, 3), np.float32) + (40, 26, 20)
    stone = (frame & ~arch)
    out[stone] = (196, 170, 140); out[stone] *= (1 + tex[stone][:, None]*.05)
    out[arch] = img[arch]
    edge = (cv2.morphologyEx(arch.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((9, 9), np.uint8)) > 0)
    out[edge] = (60, 40, 30)
    glow = cv2.GaussianBlur(np.where(arch[..., None], img, 0), (0, 0), 30)*.35
    save(np.clip(out + glow*(~arch)[..., None], 0, 255), 'glass')

# ---------- 4. patent: the drawing as a technical figure, white lines (double-line outline, hatching) ----------
if want('patent'):
    o = OUT.astype(np.uint8); f = FACE.astype(np.uint8)
    lines = (cv2.morphologyEx(o, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)) > 0) | (cv2.morphologyEx(f, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)) > 0)
    lines |= cv2.morphologyEx(BLUSH.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    yy, xx = np.mgrid[0:H, 0:W]
    shade = (LUM < .80) & BODY & ~BLUSH
    hatch = (((xx + yy) % 22) < 3) & shade
    dots = cv2.morphologyEx(DOTS.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    a = np.clip(cv2.GaussianBlur((lines | dots).astype(np.float32), (0, 0), .8)*1.4 + cv2.GaussianBlur(hatch.astype(np.float32), (0, 0), .7)*.55, 0, 1)
    save(pad(np.dstack([np.full((H, W, 3), 255, np.float32), a*255])), 'patent')

# ---------- 5. riso: two drums, fluorescent orange and brown, halftone, a little off register ----------
if want('riso'):
    S = 1.0; ang_or, ang_br = 15, 75
    def halftone(v, cell, ang):
        c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, w = (xx*c + yy*s)/cell, (-xx*s + yy*c)/cell
        d = np.hypot(u - np.round(u), w - np.round(w))
        return (d < np.sqrt(np.clip(v, 0, 1))*.62).astype(np.float32)
    orange = halftone(np.where(A, np.clip(.12 + (1 - LUM)*.85 + BLUSH*.45, 0, 1), 0), 16, ang_or) * A
    orange = np.maximum(orange, BLUSH.astype(np.float32)*.0)
    brown = np.clip(OUT.astype(np.float32) + halftone(np.where(BODY, np.clip((.70 - LUM)*1.5, 0, 1), 0), 12, ang_br)*BODY, 0, 1)
    brown = np.roll(brown, (7, -9), (0, 1))
    al = np.clip(orange + brown, 0, 1)
    paper = np.array([248, 240, 226], np.float32)
    ORc, BRc = np.array([255, 108, 40], np.float32), np.array([84, 40, 22], np.float32)
    c = paper*(1 - orange[..., None]*(1 - ORc/255))
    c = c*(1 - brown[..., None]*(1 - BRc/255))
    save(pad(np.dstack([c, cv2.GaussianBlur(al, (0, 0), .6)*255])), 'riso')

# ---------- 6. flash: American-traditional tattoo colours, heavy black line ----------
if want('flash'):
    c = np.zeros((H, W, 3), np.float32)
    shade = (LUM < .76) & BODY
    c[BODY] = (247, 196, 72); c[shade] = (232, 146, 44)
    c[BLUSH] = (214, 48, 40); c[DOTS] = (255, 252, 240)
    ol = cv2.dilate((OUT | FACE).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    outer = cv2.dilate(A.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    c[ol] = (16, 14, 14)
    ring = outer & ~cv2.dilate(A.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    c[ring] = (16, 14, 14)
    save(pad(np.dstack([c, crisp(outer, 1.2)*255])), 'flash')

# ---------- 7. royal: the mascot, hand-tinted like the photochrom, standing at the end of Royal Street ----------
if want('royal'):
    ph = np.asarray(Image.open('art/p-nola.jpg').convert('RGB')).astype(np.float32); PH, PW = ph.shape[:2]
    s = PW*.56/W; m = cv2.resize(src, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    mh, mw = m.shape[:2]; ox, oy = int(PW*.37), int(PH*.83) - mh
    g = cv2.cvtColor(m[..., :3].clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    ramp = np.array([[52, 32, 20], [140, 96, 58], [220, 170, 110], [246, 222, 180], [252, 244, 228]], np.float32)
    x = g*4; i = np.clip(x.astype(int), 0, 3); t = (x - i)[..., None]; tint = ramp[i]*(1 - t) + ramp[i + 1]*t
    tint = tint*.55 + m[..., :3]*.45
    tint = cv2.GaussianBlur(tint, (0, 0), 1.1)
    a = (cv2.GaussianBlur(m[..., 3], (0, 0), 1.2)/255)[..., None]
    out = ph.copy(); y1, x1 = min(PH, oy + mh), min(PW, ox + mw)
    reg = out[oy:y1, ox:x1]; tt = tint[:y1 - oy, :x1 - ox]; aa = a[:y1 - oy, :x1 - ox]
    haze = np.array([214, 200, 176], np.float32)
    tt = tt*.95 + haze*.05
    out[oy:y1, ox:x1] = reg*(1 - aa) + tt*aa
    # the wires and the near balconies go back in front: thin dark lines in the sky, and the right-hand building
    gph = cv2.cvtColor(ph.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    bh = cv2.morphologyEx(gph, cv2.MORPH_BLACKHAT, np.ones((9, 9), np.uint8)).astype(np.float32)
    sky = cv2.erode((cv2.GaussianBlur(gph, (0, 0), 6) > 168).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    wires = np.clip((bh - 14)/30, 0, 1)*cv2.dilate(sky, np.ones((7, 7), np.uint8)); wires[int(PH*.62):] = 0
    front = np.zeros((PH, PW), np.float32); front[:, int(PW*.765):] = 1; front[:, :int(PW*.13)] = 1
    front = cv2.GaussianBlur(front, (0, 0), 2)
    keep = np.maximum(wires, front)[..., None]
    out = out*(1 - keep) + ph*keep
    save(out, 'royal')

# ---------- 8. ukiyo: the mascot cut as a woodblock (flat inks, indigo key line), on Hokusai's tea hills ----------
if want('ukiyo'):
    bg = np.asarray(Image.open('src/plates/tea-hokusai-katakura.jpg').convert('RGB')).astype(np.float32)
    bg = cv2.resize(bg, (2400, int(2400*bg.shape[0]/bg.shape[1])), interpolation=cv2.INTER_AREA); BH, BW = bg.shape[:2]
    c = np.zeros((H, W, 3), np.float32)
    shade = (LUM < .76) & BODY
    c[BODY] = (240, 214, 162); c[shade] = (224, 176, 110); c[BLUSH] = (222, 120, 96); c[DOTS] = (250, 244, 228)
    yy = np.arange(H)[:, None]/H
    c = c*(1 - (np.clip(.35 - yy, 0, 1)*.5)[..., None]) + np.array([214, 132, 70], np.float32)*(np.clip(.35 - yy, 0, 1)*.5)[..., None]
    key = cv2.dilate((OUT | FACE).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    c[key] = (36, 44, 72)
    s = BW*.40/W; m = cv2.resize(np.dstack([c, A.astype(np.float32)*255]), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    mh, mw = m.shape[:2]; ox, oy = int(BW*.36), int(BH*.37)
    paper = cv2.GaussianBlur(np.random.default_rng(2).random((mh, mw)).astype(np.float32), (0, 0), 1.5)
    m[..., :3] *= (0.97 + paper[..., None]*.06)
    a = (m[..., 3]/255)[..., None]; out = bg.copy()
    out[oy:oy + mh, ox:ox + mw] = out[oy:oy + mh, ox:ox + mw]*(1 - a) + m[..., :3]*a*.96 + out[oy:oy + mh, ox:ox + mw]*a*.04
    save(out, 'ukiyo')
