"""Turn the venue (feet) into Minecraft blocks. 1 block = 2 ft.
Grid: x 0..22 west->east, z 0..56 north->south, y 0 = first block above the floor.
Writes build commands relative to the executor: the street door ends up just north of where you stand."""
import math, json, re, sys
from collections import Counter

S = 2.0
def b(ft): return math.floor(ft / S + 0.5)

V = {}
def fill(x0, y0, z0, x1, y1, z1, blk):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if blk == 'air': V.pop((x, y, z), None)
                else: V[(x, y, z)] = blk
def put(x, y, z, blk): fill(x, y, z, x, y, z, blk)

WALL, BRICK = 'white_concrete', 'bricks'
# ---------- floors ----------
fill(0, -1, 0, 22, -1, 56, 'light_gray_concrete')
fill(1, -1, 19, 21, -1, 46, 'gray_concrete')          # studio
fill(7, -1, 8, 21, -1, 18, 'gray_concrete')           # break room
fill(4, -1, 47, 21, -1, 55, 'spruce_planks')          # coffee rooms

# ---------- walls ----------
OPEN = []  # (axis, line, a_ft, b_ft, open_height_ft, sill_ft, glass)
def W(x1, z1, x2, z2, h, y0=0, blk=WALL):
    yb, yt = b(y0), b(y0 + h) - 1
    if z1 == z2: fill(b(x1), yb, b(z1), b(x2), yt, b(z1), blk)
    else: fill(b(x1), yb, b(z1), b(x1), yt, b(z2), blk)
def hdr(x1, z1, x2, z2, bot, top):  # wall with an opening below `bot`
    W(x1, z1, x2, z2, top)
    OPEN.append((x1, z1, x2, z2, bot, 0, None))
def win(x1, z, x2):
    W(x1, z, x2, z, 14); OPEN.append((x1, z, x2, z, 8.5, 3, 'glass_pane'))

W(0, 0, 44, 0, 14); W(0, 0, 0, 112, 14); W(44, 0, 44, 37, 14); W(44, 37, 44, 93, 14, blk=BRICK); W(44, 93, 44, 112, 14)
W(0, 112, 44, 112, 14); hdr(1.5, 112, 4.5, 112, 7.5, 14); win(12, 112, 16); win(20, 112, 25); hdr(33.5, 112, 39.5, 112, 8, 14)
W(0, 37, 44, 37, 14); hdr(32.5, 37, 38.5, 37, 8.5, 14)
W(0, 93, 44, 93, 14); hdr(0.5, 93, 6.5, 93, 9, 14); hdr(27.5, 93, 30.5, 93, 7.5, 14)
W(6.5, 93, 6.5, 112, 14); W(27.3, 93, 27.3, 112, 10); OPEN.append((27.3, 103.5, 27.3, 107, 7.5, 0, None))
W(15.25, 0, 15.25, 14.5, 10); W(0, 14.5, 31.3, 14.5, 10); OPEN.append((11.7, 14.5, 14.7, 14.5, 7, 0, None))
W(31.3, 0, 31.3, 14.5, 10); OPEN.append((31.3, 9.5, 31.3, 12.5, 7, 0, None))
W(31.3, 7, 44, 7, 10); OPEN.append((33, 7, 36, 7, 7, 0, None))
W(36, 7, 36, 14.5, 10); W(36, 14.5, 44, 14.5, 10)
W(0, 17, 12.5, 17, 9); W(12.5, 17, 12.5, 37, 9); W(0, 27.5, 12.5, 27.5, 9)
OPEN.append((12.5, 24, 12.5, 27, 7, 0, None)); OPEN.append((12.5, 30, 12.5, 33.5, 7, 0, None))

def carve():
    for x1, z1, x2, z2, bot, sill, glass in OPEN:
        if z1 == z2: a, c, line, horiz = x1, x2, b(z1), True
        else: a, c, line, horiz = z1, z2, b(x1), False
        cells = list(range(math.floor(a / S) + 1, math.ceil(c / S)))
        if not cells: cells = [b((a + c) / 2)]
        top = max(2, b(bot)) - 1
        for i in cells:
            for y in range(b(sill), top + 1):
                x, z = (i, line) if horiz else (line, i)
                if glass: put(x, y, z, glass)
                else: V.pop((x, y, z), None)

# ---------- roof: barrel vault, fluorescent tubes, skylights ----------
R = 43.333; CY = 14 - math.sqrt(R * R - 22 * 22)
def roofY(xft): return CY + math.sqrt(R * R - (xft - 22) ** 2)
RY = {x: max(7, b(roofY(x * S))) for x in range(0, 23)}
for x in range(0, 23):
    fill(x, RY[x] - 1, 0, x, RY[x], 56, 'white_concrete')
    fill(x, 7, 0, x, RY[x], 0, WALL); fill(x, 7, 56, x, RY[x], 56, WALL)   # gable ends
for zs, k in [([48, 62, 76, 88], 0), ([22, 30], 1), ([102], 2)]:
    for z in zs:
        for xf in [9, 22, 35]:
            if k == 1 and xf < 16: continue
            x = b(xf); fill(x, RY[x] - 1, b(z - 3.5), x, RY[x] - 1, b(z + 3.5), 'sea_lantern')
for xf, zf in [(7, 24), (38, 24), (22, 52), (22, 80)]:
    for x in range(b(xf - 2), b(xf + 2)):
        fill(x, RY[x] - 1, b(zf - 4), x, RY[x], b(zf + 4), 'glass')

# ---------- cyc wall ----------
fill(1, -1, 19, 7, -1, 33, 'smooth_quartz')
fill(0, 0, 19, 0, 6, 33, 'smooth_quartz'); fill(0, 0, 19, 7, 6, 19, 'smooth_quartz')

# ---------- kitchen run, fridge, range ----------
fill(21, 0, 8, 21, 0, 17, 'smooth_stone'); put(21, 0, 10, 'cauldron'); put(21, 0, 12, 'furnace')
fill(21, 0, 18, 21, 2, 18, 'iron_block')
# backdrop paper rolls on the front studio wall
cols = ['black', 'gray', 'purple', 'blue', 'orange', 'red', 'magenta', 'green', 'lime', 'light_blue', 'cyan', 'light_gray']
for i, c in enumerate(['black', 'purple', 'orange', 'red', 'green']):
    fill(15 + i, 0, 45, 16 + i, 3, 45, f'{c}_wool')

# ---------- mezzanine, red stair, spiral, loft ----------
fill(0, 4, 9, 7, 4, 18, 'oak_planks')
fill(8, 5, 9, 8, 5, 16, 'nether_brick_fence'); fill(1, 5, 9, 7, 5, 9, 'nether_brick_fence')
for i, x in enumerate([11, 10, 9, 8]):
    fill(x, 0, 17, x, i, 18, 'red_concrete')
fill(13, 0, 10, 13, 6, 10, 'yellow_concrete')
for y, (x, z) in enumerate([(14, 10), (14, 11), (13, 11), (12, 11), (12, 10), (12, 9)]):
    put(x, y, z, 'yellow_concrete')
fill(8, 5, 1, 15, 5, 8, 'oak_planks'); fill(8, 6, 8, 11, 6, 8, 'oak_fence'); fill(13, 6, 8, 15, 6, 8, 'oak_fence')

# ---------- layout ----------
html = open(sys.argv[1]).read()
D = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r"\{t:'(\w+)',n:'[^']*',c:'[^']*',(?:hide:1,)?w:([\d.]+),d:([\d.]+)", html)}
PI = math.pi
sample_src = re.search(r"const SAMPLE=(\[.*?\]\]);", html, re.S).group(1)
js = sample_src.replace("PI/2", str(PI / 2)).replace("PI", str(PI)).replace("'", '"')
SAMPLE = json.loads(js)
items = [dict(t=s[0], x=s[1], z=s[2], r=s[3], label=(s[4] if len(s) > 4 else ''), c=(s[5] if len(s) > 5 else '')) for s in SAMPLE]
if len(sys.argv) > 3:   # a pasted layout from the Layout tab
    items = json.load(open(sys.argv[3]))['items']

COL = {'#e8392b': 'red', '#f2c230': 'yellow', '#2f6fed': 'blue', '#9b5de5': 'purple', '#1fb38a': 'lime', '#ff7ab6': 'pink', '#f4f4f2': 'white', '#3a3a3e': 'gray'}
def rect(it, pad=0):
    w, d = D[it['t']]
    if abs(math.sin(it.get('r') or 0)) > .7: w, d = d, w
    x0, x1 = b(it['x'] - w / 2), b(it['x'] + w / 2) - 1
    z0, z1 = b(it['z'] - d / 2), b(it['z'] + d / 2) - 1
    if x1 < x0: x0 = x1 = math.floor(it['x'] / S)
    if z1 < z0: z0 = z1 = math.floor(it['z'] / S)
    return x0, z0, x1, z1
def front(it):
    r = it.get('r') or 0; return round(math.sin(r)), round(math.cos(r))
def back_cells(it):
    x0, z0, x1, z1 = rect(it); fx, fz = front(it)
    if fz == 1: return x0, z0, x1, z0
    if fz == -1: return x0, z1, x1, z1
    if fx == 1: return x0, z0, x0, z1
    return x1, z0, x1, z1

order = {'rug': 0, 'dance': 0, 'zone': 0}
for it in sorted(items, key=lambda i: order.get(i['t'], 1)):
    t = it['t']
    if t not in D: continue
    y = 5 if (it.get('y') or 0) > 5 else 0
    x0, z0, x1, z1 = rect(it); cx, cz = math.floor(it['x'] / S), math.floor(it['z'] / S)
    col = COL.get(it.get('c') or '', None)
    F = lambda yy0, yy1, blk, r=(x0, z0, x1, z1): fill(r[0], y + yy0, r[1], r[2], y + yy1, r[3], blk)
    if t == 'cocktail': put(cx, y, cz, 'oak_fence'); put(cx, y + 1, cz, 'white_carpet')
    elif t in ('round60', 'banq6', 'banq8', 'food', 'vtable'):
        F(0, 0, 'oak_fence'); F(1, 1, 'white_carpet')
    elif t in ('chair', 'row10'): F(0, 0, 'spruce_trapdoor')
    elif t == 'sofa': F(0, 0, 'gray_wool'); bx0, bz0, bx1, bz1 = back_cells(it); fill(bx0, y + 1, bz0, bx1, y + 1, bz1, 'gray_wool')
    elif t == 'arm': F(0, 0, 'light_gray_wool')
    elif t == 'coffee': F(0, 0, 'dark_oak_trapdoor')
    elif t == 'bar':
        F(0, 0, 'black_concrete'); F(1, 1, 'smooth_quartz')
        fx, fz = front(it); bx0, bz0, bx1, bz1 = back_cells(it)
        cl = lambda v, lo, hi: max(lo, min(hi, v)); fill(cl(bx0 - fx, 1, 21), y, bz0 - fz, cl(bx1 - fx, 1, 21), y + 1, bz1 - fz, 'barrel')
    elif t == 'checkin': F(0, 0, 'black_concrete'); F(1, 1, 'white_carpet')
    elif t == 'trash': put(cx, y, cz, 'cauldron')
    elif t == 'dj': F(0, 0, 'black_concrete'); put(cx, y + 1, cz, 'jukebox'); F(1, 1, 'black_carpet'); put(cx, y + 1, cz, 'jukebox')
    elif t == 'speaker': fill(cx, y, cz, cx, y + 1, cz, 'black_wool'); put(cx, y + 2, cz, 'black_wool')
    elif t == 'sub': put(cx, y, cz, 'black_wool')
    elif t == 'dance':
        pal = ['magenta', 'light_blue', 'yellow', 'lime', 'orange', 'pink']
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                put(x, y - 1, z, 'sea_lantern' if (x + z) % 2 else f'{pal[(x // 2 + z // 2) % len(pal)]}_concrete')
    elif t in ('riser', 'stage'): F(0, 0, 'dark_oak_planks')
    elif t == 'uplight': put(cx, y - 1, cz, 'glowstone'); put(cx, y, cz, f'{col or "white"}_stained_glass')
    elif t == 'strings':
        for x in range(x0, x1 + 1, 2): put(x, 6, cz, 'end_rod')
    elif t == 'backdrop': F(0, 3, 'red_concrete')
    elif t == 'booth':
        fx, fz = front(it); fill(cx + fx, y, cz + fz, cx + fx, y + 2, cz + fz, 'white_concrete')
        bx0, bz0, bx1, bz1 = back_cells(it); fill(bx0, y, bz0, bx1, y + 3, bz1, 'gold_block')
    elif t == 'screen': F(0, 0, 'black_concrete'); F(1, 4, 'white_wool')
    elif t == 'tv': F(0, 0, 'dark_oak_planks'); put(cx, y + 1, cz, 'black_concrete')
    elif t == 'sign': F(4, 4, 'pearlescent_froglight')
    elif t == 'balloon': F(1, 2, f'{col or "pink"}_wool')
    elif t == 'plant': put(cx, y, cz, 'flowering_azalea')
    elif t == 'rug': F(0, 0, f'{col or "light_gray"}_carpet')
    elif t == 'drape': F(0, 4, 'black_wool')
    elif t == 'rack': F(0, 1, 'oak_fence')
    elif t == 'zone':
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1): put(x, y - 1, z, 'yellow_concrete')
    elif t == 'vbooth':
        F(-1, -1, 'purple_concrete'); bx0, bz0, bx1, bz1 = back_cells(it); fill(bx0, y, bz0, bx1, y + 3, bz1, 'white_concrete')
    elif t == 'vspot': F(-1, -1, 'lime_concrete')
    # person: real players are the people

carve()

# ---------- emit: greedy boxes ----------
def boxes():
    left = dict(V); out = []
    for key in sorted(left):
        if key not in left: continue
        blk = left[key]; x, y, z = key
        z2 = z
        while left.get((x, y, z2 + 1)) == blk: z2 += 1
        x2 = x
        while all(left.get((x2 + 1, y, zz)) == blk for zz in range(z, z2 + 1)): x2 += 1
        y2 = y
        while all(left.get((xx, y2 + 1, zz)) == blk for xx in range(x, x2 + 1) for zz in range(z, z2 + 1)): y2 += 1
        for xx in range(x, x2 + 1):
            for yy in range(y, y2 + 1):
                for zz in range(z, z2 + 1): del left[(xx, yy, zz)]
        out.append((x, y, z, x2, y2, z2, blk))
    return out

OX, OZ = -11, -33   # you end up in the middle of the studio
BEDROCK = {'bricks': 'brick_block', 'spruce_trapdoor': 'spruce_trapdoor', 'dark_oak_trapdoor': 'dark_oak_trapdoor'}
def cmds(edition):
    L = []
    rel = lambda v: f'~{v}' if v else '~'
    L.append(f'fill {rel(OX-3)} ~-1 {rel(OZ-3)} {rel(OX+25)} ~12 {rel(OZ+59)} air')
    L.append(f'fill {rel(OX-3)} ~13 {rel(OZ-3)} {rel(OX+25)} ~14 {rel(OZ+59)} air')
    L.append(f'fill {rel(OX-3)} ~-1 {rel(OZ-3)} {rel(OX+25)} ~-1 {rel(OZ+59)} grass_block')
    for x, y, z, x2, y2, z2, blk in boxes():
        if edition == 'bedrock': blk = BEDROCK.get(blk, blk)
        L.append(f'fill {rel(x+OX)} {rel(y)} {rel(z+OZ)} {rel(x2+OX)} {rel(y2)} {rel(z2+OZ)} {blk}')
    return L

if __name__ == '__main__':
    out = sys.argv[2]
    for ed in ('java', 'bedrock'):
        open(f'{out}/build_{ed}.mcfunction', 'w').write('\n'.join(cmds(ed)) + '\n')
    json.dump({f'{k[0]},{k[1]},{k[2]}': v for k, v in V.items()}, open(f'{out}/voxels.json', 'w'))
    print(len(V), 'blocks', len(boxes()), 'commands', Counter(V.values()).most_common(8))
