"""Art for the Myth (Sun Wukong / Aries) directions. Plates: Gakutei 1824 (Met, CC0) and Yoshitoshi 'Goku suimo' (NDL, PD)."""
import numpy as np, cv2, sys
from PIL import Image, ImageFilter
from pathlib import Path
D = Path(__file__).parent; A = D/'art'; A.mkdir(exist_ok=True)
STEP = sys.argv[1:] or ['all']
def want(s): return 'all' in STEP or s in STEP
def load(n): return np.asarray(Image.open(D/'plates'/n).convert('RGB'))
WK = D/'work'; WK.mkdir(exist_ok=True)   # full-resolution intermediates (not committed)
def save(a, n, q=92):
    im = Image.fromarray(a.astype(np.uint8))
    if n in ('gk-cut.png', 'ys-cut.png'): im.save(WK/n)
    if max(im.size) > 2200: im.thumbnail((2200, 2200), Image.LANCZOS)
    (im.save(A/n, quality=q) if n.endswith('.jpg') else im.save(A/n, optimize=True)); return im

# ---------- Gakutei: crop inside the paper border, wipe the poems and signature, cut the figure out ----------
if want('gk'):
    g = load('gakutei-songoku.jpg')
    H, W = g.shape[:2]
    g = g[int(H*.012):int(H*.985), int(W*.016):int(W*.983)].copy(); H, W = g.shape[:2]
    f = g.astype(int); s = f.sum(2); sat = f.max(2) - f.min(2)
    dark = ((s < 300) & (sat < 40)).astype(np.uint8)
    # text: pale strokes on the black, in small connected pieces (the figure is one big blob)
    boxes = [(.69, .00, 1.0, .42), (.10, .35, .52, .76), (.55, .0, .70, .06)]
    box = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in boxes: box[int(y0*H):int(y1*H), int(x0*W):int(x1*W)] = 1
    bright = ((s > 255) | (sat > 45)).astype(np.uint8) & box
    bright = cv2.dilate(bright, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(bright, 8)
    text = np.zeros((H, W), bool)
    for i in range(1, n):
        if st[i, 4] < 60000 and max(st[i, 2], st[i, 3]) < 700: text |= lab == i
    # the seal cartouche (a pale box right of the figure)
    cx0, cy0, cx1, cy1 = int(.900*W), int(.435*H), int(.965*W), int(.595*H)
    car = np.zeros((H, W), bool); car[cy0:cy1, cx0:cx1] = True
    car &= ~(np.arange(W)[None, :] < int(.905*W))
    text |= car
    # leftovers: tall poem columns and the small inscription beside the staff (grey strokes, never the cream staff)
    for x0, y0, x1, y1 in [(.135, .53, .20, .675), (.641, .05, .68, .135), (.905, .24, .945, .29)]:
        r = np.zeros((H, W), bool); r[int(y0*H):int(y1*H), int(x0*W):int(x1*W)] = True
        text |= r & ((s > 250) & (s < 540) | (x0 > .9))
    text = cv2.dilate(text.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    # fill with real paper-black texture tiled from a clean patch, so the grain survives
    pt = g[int(.30*H):int(.30*H)+300, int(.02*W):int(.02*W)+300]
    tile = np.tile(pt, (H//300+1, W//300+1, 1))[:H, :W]
    tile = np.where(np.arange(W)[None, :, None] % 600 >= 300, tile[:, ::-1], tile)
    out = g.copy(); out[text] = tile[text]
    m = cv2.GaussianBlur(text.astype(np.float32), (0, 0), 2)[..., None]
    out = (out*m + g*(1-m)).astype(np.uint8); out[text] = tile[text]
    ink = np.median(g[dark.astype(bool)], 0)
    Image.fromarray(out).save(WK/'gk-clean.jpg', quality=95); save(out, 'gk-clean.jpg')
    print('gk', W, H, ink)

if want('gkcut'):
    g = np.asarray(Image.open(WK/'gk-clean.jpg').convert('RGB')); H, W = g.shape[:2]
    f = g.astype(int); s = f.sum(2); sat = f.max(2) - f.min(2)
    hsv = cv2.cvtColor(g, cv2.COLOR_RGB2HSV); h = hsv[..., 0].astype(int)
    blackg = cv2.medianBlur(((s < 262) & (sat < 17)).astype(np.uint8), 7).astype(bool)
    yy = np.arange(H)[:, None] / H
    greeng = (h >= 23) & (h <= 42) & (sat > 22) & (s > 330)        # the yellow-green ground and the pine
    bg = blackg | (greeng & (yy > .58))
    fg = (~bg).astype(np.uint8)
    body = cv2.morphologyEx(fg, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(body, 8)
    body = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    body = cv2.dilate(body, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) & fg
    keep = body.astype(bool)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), 8)
    for i in range(1, n):   # the hair-clones, top left
        x, y, w, hh, a = st[i]
        if a > 700 and y + hh < .26*H and x + w < .46*W: keep |= lab == i
    keep = keep.astype(np.uint8)
    # fill holes (the green chest medallion)
    ff = keep.copy(); m = np.zeros((H+2, W+2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1); keep = keep | (1 - ff)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    # the staff's lower end runs over the green ground: put it back along its axis
    sc = W/800; staff = np.zeros((H, W), np.uint8)
    cv2.line(staff, (int(712*sc), int(612*sc)), (int(757*sc), int(716*sc)), 1, int(25*sc))
    keep = keep | (staff & ((s > 470) | (sat > 60)).astype(np.uint8))
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    keep = cv2.erode(keep, np.ones((5, 5), np.uint8))
    ff = keep.copy(); m = np.zeros((H+2, W+2), np.uint8); cv2.floodFill(ff, m, (0, 0), 1); keep = keep | (1 - ff)
    a = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.6)
    rgba = np.dstack([g, (a*255).astype(np.uint8)])
    save(rgba, 'gk-cut.png')
    ys, xs = np.nonzero(keep); print('cut bbox', xs.min()/W, ys.min()/H, xs.max()/W, ys.max()/H)

if want('ys'):
    y = load('yoshitoshi-hairs.jpg'); H, W = y.shape[:2]
    y = y[int(.025*H):int(.965*H), int(.012*W):int(.99*W)].copy(); H, W = y.shape[:2]; ysheet = y.copy()
    paper = np.median(y[int(.55*H):int(.75*H), int(.3*W):int(.5*W)].reshape(-1, 3), 0)
    lab = cv2.cvtColor(y, cv2.COLOR_RGB2LAB).astype(int)
    pl = cv2.cvtColor(np.uint8([[paper]]), cv2.COLOR_RGB2LAB)[0, 0].astype(int)
    dist = np.sqrt(((lab - pl)**2).sum(2))
    fg = (cv2.GaussianBlur(dist.astype(np.float32), (0, 0), 1.2) > 22).astype(np.uint8)
    # wipe the title, signature and seal (sc = thumb 900 px wide)
    sc = W/885
    text = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in [(110, 345, 260, 470), (760, 420, 822, 505), (750, 490, 862, 595)]:
        text[int(y0*sc):int(y1*sc), int(x0*sc):int(x1*sc)] = 1
    fgc = fg & (1 - text)
    fgc[:int(.035*H)] = 0; fgc[:, :int(.012*W)] = 0; fgc[:, -int(.012*W):] = 0; fgc[-int(.02*H):] = 0
    # body: the big figure, closed and hole-filled
    cl = cv2.morphologyEx(fgc, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(cl, 8)
    body = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - body, 4)
    for i in range(1, n):
        if st[i, 4] < 60000: body[lb == i] = 1
    # the hair-clones and the blown hairs: raw line art, no closing
    n, lb, st, _ = cv2.connectedComponentsWithStats(fgc, 8)
    lines = np.zeros((H, W), np.uint8)
    for i in range(1, n):
        if st[i, 4] > 120: lines[lb == i] = 1
    lines[int(.45*H):] = 0; lines[:, int(.56*W):] = 0
    hx, hy = int(.497*W), int(.262*H); lines[:hy, :hx] |= body[:hy, :hx]; body[:hy, :hx] = 0     # blown hairs are line art too
    L = lab[..., 0].astype(np.float32); Lp = float(pl[0])
    key = np.clip((Lp - L - 30) / 110, 0, 1)                        # luminance key: ink stays, paper goes
    la = cv2.dilate(lines, np.ones((7, 7), np.uint8)).astype(np.float32) * key
    ba = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.2)
    a = np.maximum(la, ba)
    # line pixels carry ink colour, not paper-tinted colour
    ink = np.array([52, 46, 44], np.float32)
    lw = (la > ba)[..., None]
    y = np.where(lw, (ink*0.85 + y*0.15), y).astype(np.uint8)
    save(np.dstack([y, (a*255).astype(np.uint8)]), 'ys-cut.png')
    y = ysheet
    clean = y.copy()
    pt = y[int(.6*H):int(.6*H)+260, int(.32*W):int(.32*W)+260]
    tile = np.tile(pt, (H//260+1, W//260+1, 1))[:H, :W]
    tm = cv2.dilate((text & fg), np.ones((15, 15), np.uint8)).astype(np.float32)
    tm = cv2.GaussianBlur(tm, (0, 0), 6)[..., None]
    clean = (tile*tm + y*(1-tm)).astype(np.uint8)
    save(clean, 'ys-clean.jpg'); save(y, 'ys-full.jpg')
    print('ys', W, H, paper)

def ysparts():
    c = np.asarray(Image.open(WK/'ys-cut.png')).astype(np.float32)
    rgb, a = c[..., :3], c[..., 3]/255
    lab = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    inkk = np.clip((215 - lab[..., 0]) / 120, 0, 1) * a          # how much ink each pixel holds
    return rgb, a, inkk

def crop_to(a_img, alpha, pad=0.02):
    ys_, xs_ = np.nonzero(alpha > 0.05); H, W = alpha.shape
    p = int(pad*max(H, W))
    return a_img[max(0, ys_.min()-p):ys_.max()+p, max(0, xs_.min()-p):xs_.max()+p]

# ---------- paper cut (jianzhi): the red sheet keeps the ink lines and a solid rim; the rest is cut away ----------
if want('cut'):
    rgb, a, inkk = ysparts(); H, W = a.shape
    m = (a > .5).astype(np.uint8)
    rim = m - cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
    gray = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    solid = ((cv2.GaussianBlur(inkk, (0, 0), 6) > .38).astype(np.uint8) | rim) & m
    # cut lines: the drawing's own edges, sliced into the solid paper
    ed = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 3.2), 30, 80)
    cuts = cv2.dilate(ed, np.ones((5, 5), np.uint8)) // 255 & cv2.erode(solid, np.ones((11, 11), np.uint8))
    paper = solid & (1 - cuts)
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
    face = (((hsv[..., 0] < 10) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 130)).astype(np.uint8)
    face = cv2.morphologyEx(face, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    paper = paper & (1 - cv2.morphologyEx(face, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8)))
    # nothing can be cut smaller than a blade allows: tiny holes stay paper
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - paper, 4)
    for i in range(1, n):
        if st[i, 4] < 1400: paper[lb == i] = 1
    paper = cv2.morphologyEx(paper, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # clones and hairs: solid silhouettes
    clones = ((a > .3) & (np.arange(W)[None, :] < .5*W) & (np.arange(H)[:, None] < .4*H)).astype(np.uint8)
    paper = paper | cv2.dilate(clones, np.ones((7, 7), np.uint8))
    # crescent 'moon-teeth' cuts, the classic jianzhi texture, in the broad solid areas
    inner = cv2.erode(paper, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    inner[:, :int(.5*W)] = 0
    moon = np.zeros((H, W), np.uint8)
    for yy in range(0, H, 34):
        for xx in range((yy // 34 % 2) * 17, W, 34):
            if inner[yy, xx]:
                cv2.circle(moon, (xx, yy), 9, 1, -1); cv2.circle(moon, (xx + 4, yy - 4), 8, 0, -1)
    paper = paper & (1 - moon)
    al = cv2.GaussianBlur(paper.astype(np.float32), (0, 0), 1.0)
    yy = np.linspace(0, 1, H)[:, None, None]; xx = np.linspace(0, 1, W)[None, :, None]
    t = (np.sin((xx*1.3 + yy*.9)*np.pi*3) + 1) / 2
    gold = np.array([150, 104, 30]) * (1-t) + np.array([255, 226, 140]) * t
    for nm, col in [('pc-red.png', np.full((H, W, 3), (196, 30, 36))), ('pc-gold.png', np.broadcast_to(gold, (H, W, 3)))]:
        out = np.dstack([col.astype(np.uint8), (al*255).astype(np.uint8)])
        save(crop_to(out, al), nm)
    print('paper cut', paper.mean())

# ---------- shadow puppet (piying): translucent dyed leather, dark tooled outline, punched holes ----------
if want('puppet'):
    c = np.asarray(Image.open(WK/'gk-cut.png')).astype(np.float32); rgb, a = c[..., :3], c[..., 3]/255
    H, W = a.shape; g8 = rgb.astype(np.uint8)
    hsv = cv2.cvtColor(g8, cv2.COLOR_RGB2HSV).astype(np.float32)
    # dye: push saturation, flatten value -> translucent leather colours
    hsv[..., 1] = np.clip(hsv[..., 1]*2.2 + 30, 0, 255); hsv[..., 2] = np.clip(120 + (hsv[..., 2]-120)*.55 + 70, 0, 255)
    dye = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    lum = cv2.cvtColor(g8, cv2.COLOR_RGB2GRAY).astype(np.float32)
    lines = np.clip((120 - lum) / 60, 0, 1)
    m = (a > .5).astype(np.uint8)
    edge = (m - cv2.erode(m, np.ones((13, 13), np.uint8))).astype(np.float32)
    dark = np.maximum(lines, edge)
    # punched hole pattern on the robe (red) areas
    red = ((hsv[..., 0] < 12) | (hsv[..., 0] > 170)) & (a > .5)
    red = cv2.erode(red.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
    holes = np.zeros((H, W), np.uint8)
    for yy in range(0, H, 46):
        for xx in range((yy // 46 % 2) * 23, W, 46):
            if red[yy, xx]: cv2.circle(holes, (xx, yy), 7, 1, -1)
    out = dye * (1 - dark[..., None]*.92)
    out[holes.astype(bool)] = 255
    out = np.dstack([out, a*255])
    save(crop_to(out, a), 'pup.png')
    print('puppet')

# ---------- porcelain: Yoshitoshi's lines in cobalt, mid-tones as a pale wash ----------
if want('porc'):
    rgb, a, inkk = ysparts(); H, W = a.shape
    lum = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    wash = np.clip((0.92 - lum) / 0.7, 0, 1) * a
    for nm, col in [('porc-blue.png', (28, 52, 140)), ('porc-rose.png', (178, 40, 90))]:
        c = np.array(col, np.float32)
        al = np.clip(wash*.55 + inkk*.9, 0, 1)
        out = np.dstack([np.broadcast_to(c, (H, W, 3)), al*255])
        save(crop_to(out, al), nm)
    print('porcelain')

# ---------- neon: the figure outline and a few inner lines as glowing tubes ----------
if want('neon'):
    c = np.asarray(Image.open(WK/'gk-cut.png')); a = c[..., 3] > 127
    H, W = a.shape; s = 1600 / W
    a = cv2.resize(a.astype(np.uint8), (1600, int(H*s)), interpolation=cv2.INTER_AREA)
    rgb = cv2.resize(c[..., :3], (1600, int(H*s)), interpolation=cv2.INTER_AREA)
    H, W = a.shape
    body = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(body, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    outl = np.zeros((H, W), np.uint8)
    for k in cs:
        if cv2.contourArea(k) > 400: cv2.drawContours(outl, [cv2.approxPolyDP(k, 1.6, True)], -1, 1, 5)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    ed = cv2.Canny(cv2.GaussianBlur(gray, (0, 0), 2.2), 40, 110) > 0
    ed = ed & (cv2.erode(body, np.ones((15, 15), np.uint8)) > 0)
    n, lb, st, _ = cv2.connectedComponentsWithStats(ed.astype(np.uint8), 8)
    inner = np.zeros((H, W), np.uint8)
    for i in range(1, n):
        if st[i, 4] > 90: inner[lb == i] = 1
    inner = cv2.dilate(inner, np.ones((3, 3), np.uint8))
    def tube(mask, col):
        m = mask.astype(np.float32); col = np.array(col, np.float32)/255
        glow = cv2.GaussianBlur(m, (0, 0), 14)*1.6 + cv2.GaussianBlur(m, (0, 0), 4)*1.2
        core = cv2.GaussianBlur(m, (0, 0), 1.0)
        return np.clip(glow[..., None]*col + core[..., None]*(0.55 + 0.45*col), 0, 1)
    img = 1 - (1 - tube(outl, (255, 40, 150))) * (1 - tube(inner, (60, 230, 255))*.85)
    save((img*255), 'neon.png')
    save((tube(outl, (255, 200, 60)) * 255), 'neon-gold.png')
    print('neon', W, H)

# ---------- mahjong: carved tri-colour engraving of the Yoshitoshi lines ----------
if want('mj'):
    rgb, a, inkk = ysparts(); H, W = a.shape
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
    red = (((hsv[..., 0] < 10) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120))
    gold = (hsv[..., 0] > 15) & (hsv[..., 0] < 35) & (hsv[..., 1] > 110)
    col = np.zeros((H, W, 3), np.float32); col[:] = (20, 96, 66)          # carving green
    col[np.arange(W)[None, :].repeat(H, 0) < .5*W] = (24, 40, 110)          # clones in blue
    col[red] = (190, 30, 40); col[gold] = (190, 30, 40)
    al = np.clip(inkk*1.25, 0, 1); al[red | gold] = np.maximum(al[red | gold], a[red | gold])
    save(crop_to(np.dstack([col, al*255]), al), 'mj-ink.png')
    save(crop_to(np.dstack([np.broadcast_to(np.array([236, 196, 104], np.float32), (H, W, 3)), al*255]), al), 'mj-gold.png')
    print('mahjong')

# ---------- silhouettes: the flying figure and each hair-clone on its own, for lanterns ----------
if want('sil'):
    rgb, a, inkk = ysparts(); H, W = a.shape
    body = (a > .5) & (np.arange(W)[None, :] > .49*W)
    sil = np.dstack([np.full((H, W, 3), 30, np.uint8), (cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.2)*255).astype(np.uint8)])
    save(crop_to(sil, body.astype(np.float32)), 'sil-body.png')
    cl = ((inkk > .3) & (np.arange(W)[None, :] < .3*W) & (np.arange(H)[:, None] < .42*H)).astype(np.uint8)
    cl = cv2.morphologyEx(cl, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(cl, 8)
    order = sorted(range(1, n), key=lambda i: -st[i, 4])[:6]
    for j, i in enumerate(order):
        x, y, w, h, ar = st[i]; m = (lb[y:y+h, x:x+w] == i).astype(np.float32)
        m = np.pad(m, 6); m = cv2.GaussianBlur(m, (0, 0), .8)
        save(np.dstack([np.full(m.shape + (3,), 30, np.uint8), (m*255).astype(np.uint8)]), f'sil-clone{j}.png')
    print('silhouettes', len(order), [st[i, 4] for i in order])

# ---------- jade: nephrite texture and an imperial-yellow variant ----------
def fnoise(H, W, seed, oct=6, base=6):
    rng = np.random.default_rng(seed); out = np.zeros((H, W), np.float32); amp = 1
    for o in range(oct):
        n = rng.random((base*2**o + 1, base*2**o + 1)).astype(np.float32)
        out += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp; amp *= .55
    return (out - out.min()) / (out.max() - out.min())
if want('jade'):
    H, W = 1650, 2250
    n1, n2, n3 = fnoise(W, H, 3, base=3), fnoise(W, H, 11, base=5), fnoise(W, H, 17, oct=7, base=12)
    t = cv2.GaussianBlur(np.clip(n1*.75 + n2*.25, 0, 1), (0, 0), 18)
    t = (t - t.min()) / (t.max() - t.min())
    cloud = cv2.GaussianBlur(np.clip((n2 - .62) / .2, 0, 1), (0, 0), 30)        # milky inclusions
    fleck = cv2.GaussianBlur(np.clip((n3 - .86) / .1, 0, 1), (0, 0), 2) * .22                                  # fine dark flecks
    for nm, c0, c1, vc in [('jade.jpg', (16, 70, 50), (96, 160, 112), (205, 228, 200)), ('jade-y.jpg', (146, 98, 18), (232, 190, 84), (255, 242, 200))]:
        c0, c1, vc = [np.array(x, np.float32) for x in (c0, c1, vc)]
        img = c0*(1-t[..., None]) + c1*t[..., None]
        img = img*(1 - cloud[..., None]*.55) + vc*cloud[..., None]*.55
        img = img*(1 - fleck[..., None])
        save(img, nm)
    print('jade')

# ---------- ink-wash mist for the scroll full art ----------
if want('mist'):
    H, W = 2250, 1650
    n = fnoise(H, W, 7, base=4)
    y = np.linspace(0, 1, H)[:, None]
    ridge = []
    out = np.ones((H, W), np.float32)
    rng = np.random.default_rng(5)
    for k, (yb, amp, dark) in enumerate([(.62, .10, .30), (.72, .08, .45), (.84, .06, .65)]):
        xs = np.linspace(0, 1, W)
        prof = yb + amp*np.sin(xs*np.pi*(2+k) + rng.random()*6) * (0.6 + 0.4*np.sin(xs*np.pi*7 + k))
        prof = prof + (fnoise(1, W, 20+k, oct=4, base=5)[0] - .5)*.05
        mt = (y > prof[None, :]).astype(np.float32)
        fade = np.clip((y - prof[None, :]) / .12, 0, 1)
        out *= 1 - mt*dark*(1 - fade*.6)*(.75 + .25*n)
    out = cv2.GaussianBlur(out, (0, 0), 3)
    paper = np.array([238, 228, 205], np.float32); ink = np.array([40, 38, 40], np.float32)
    img = ink + (paper - ink)*out[..., None]
    save(img, 'mist.jpg')
    print('mist')
