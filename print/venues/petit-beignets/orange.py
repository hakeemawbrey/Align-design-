# Orange round: art layers for the riso menu series, pop, poster, crate, 70s and linocut directions.
# python3 orange.py [name...]   (riso pop cut lino)   reuses the mascot layers from hero.py
import sys
ARGS = sys.argv[1:]; sys.argv = [sys.argv[0], '__layers_only__']
exec(open('hero.py').read().split('# ---------- 1. dust')[0])
WANT = ARGS; want = lambda k: not WANT or k in WANT

def halftone(v, cell, ang):
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, w = (xx*c + yy*s)/cell, (-xx*s + yy*c)/cell
    d = np.hypot(u - np.round(u), w - np.round(w))
    return (d < np.sqrt(np.clip(v, 0, 1))*.62).astype(np.float32)
DOME = np.zeros((H, W), np.float32)
for i in REGS:
    d = cv2.distanceTransform((REG == i).astype(np.uint8), cv2.DIST_L2, 5); DOME = np.maximum(DOME, d/(d.max() + 1e-6))
LINE = OUT | FACE

# riso, two drums: fluorescent orange plus a second ink (line and shade), printed a touch off register
if want('riso'):
    orange = halftone(np.where(A, np.clip(.38 + (1 - LUM)*.9 + BLUSH*.5, 0, 1), 0), 16, 15)*A
    shade = np.clip((.72 - LUM)*1.4 + (1 - DOME)*.25, 0, 1)
    second = np.clip(LINE.astype(np.float32) + halftone(np.where(BODY & ~BLUSH, shade, 0), 12, 75)*BODY, 0, 1)
    second = np.roll(second, (8, -10), (0, 1))
    al = cv2.GaussianBlur(np.clip(orange + second, 0, 1), (0, 0), .6)
    for name, ink, paper in [('beignet', (84, 40, 22), (248, 240, 226)), ('matcha', (38, 122, 72), (248, 240, 226)),
                             ('taro', (104, 58, 160), (248, 240, 226)), ('sugar', (255, 72, 150), (248, 240, 226)),
                             ('coffee', (24, 96, 132), (248, 240, 226))]:
        p = np.array(paper, np.float32); OR = np.array([255, 108, 40], np.float32); I2 = np.array(ink, np.float32)
        c = p*(1 - orange[..., None]*(1 - OR/255)); c = c*(1 - second[..., None]*(1 - I2/255))
        save(pad(np.dstack([c, al*255])), f'o-riso-{name}')

# pop art: flat orange, Ben-Day shade dots, heavy black line, white and black outer rings
if want('pop'):
    c = np.zeros((H, W, 3), np.float32); c[BODY] = (255, 176, 72)
    dots = halftone(np.where(BODY & ~BLUSH, np.clip((.8 - LUM)*1.3 + (1 - DOME)*.35, 0, .9), 0), 26, 45) > 0
    c[dots & BODY] = (236, 70, 40); c[BLUSH] = (232, 40, 60); c[DOTS] = (255, 255, 255)
    ol = cv2.dilate(LINE.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0; c[ol] = (12, 10, 10)
    r1 = cv2.dilate(A.astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
    r2 = cv2.dilate(A.astype(np.uint8), np.ones((55, 55), np.uint8)) > 0
    c[r1 & ~A] = (12, 10, 10); c[r2 & ~r1] = (255, 255, 255)
    save(pad(np.dstack([c, crisp(r2, 1.2)*255]), 120), 'o-pop')

# flat screenprint cut-outs in two colours (body, line); blush in a third
if want('cut'):
    ol = cv2.dilate(LINE.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    for name, body, line, blush in [('cream', (252, 240, 216), (74, 34, 16), (255, 128, 60)), ('navy', (255, 226, 176), (28, 36, 74), (240, 96, 52)),
                                    ('orange', (255, 120, 40), (252, 240, 216), (255, 190, 140)), ('black', (255, 128, 44), (20, 14, 12), (255, 214, 170))]:
        c = np.zeros((H, W, 3), np.float32); c[A] = body; c[BLUSH] = blush; c[ol & A] = line
        if name == 'navy':      # engraved shading, like a crate-label lithograph
            yy = np.mgrid[0:H, 0:W][0]; hatch = ((yy % 14) < 4) & (LUM < .80) & BODY & ~BLUSH & ~ol
            c[hatch] = (236, 150, 80); c[DOTS] = (255, 252, 240)
        save(pad(np.dstack([c, crisp(A, 1.2)*255])), f'o-cut-{name}')

# linocut: one orange ink, the body carved in contour lines that follow its own form, gouge marks around
if want('lino'):
    rng = np.random.default_rng(7)
    wob = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 18); wob = (wob - wob.mean())/wob.std()
    k = DOME*8 + wob*.15
    clear = cv2.dilate((FACE | BLUSH).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
    carve = (np.sin(k*np.pi*2) > .1) & BODY & ~clear
    ink = np.zeros((H, W), np.float32)
    ink[cv2.dilate(LINE.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0] = 1
    ink[carve] = 1; ink[BLUSH] = 1
    ink[cv2.dilate(DOTS.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
    ink[BLUSH & (rng.random((H, W)) < .05)] = 0
    ink *= A
    tex = cv2.GaussianBlur((rng.random((H, W)) > .08).astype(np.float32), (0, 0), 1.2)
    a = cv2.GaussianBlur(ink, (0, 0), 1.4)*np.clip(tex*1.2, 0, 1)
    for nm, cc in [('', (236, 92, 26)), ('-cream', (255, 241, 220))]:
        save(pad(np.dstack([np.broadcast_to(np.array(cc, np.float32), (H, W, 3)), a*255])), 'o-lino' + nm)
    xx = np.mgrid[0:H, 0:W][1].astype(np.float32)/W; yy = np.mgrid[0:H, 0:W][0].astype(np.float32)/H
    t = (xx*.8 + yy*.5)*2.2 % 1; st_ = np.array([[168,116,42],[247,220,143],[185,133,49],[255,239,181],[168,116,42]], np.float32)
    x = t*4; i = np.clip(x.astype(int), 0, 3); f = (x - i)[..., None]; gold = st_[i]*(1 - f) + st_[i + 1]*f
    save(pad(np.dstack([gold, a*255])), 'o-lino-gold')
