# Guardian print PDFs: 12 gods x 50 numbered cards (№ 01/50 to 50/50), from the 600 dpi renders in cards/.
# Rarity by number, the same for every god: 01–02 SR (gold on cream), 03–08 UR (pearl), 09–18 GR (gold),
# 19–30 MR (silver), 31–50 C (print) — 2 / 6 / 10 / 12 / 20 of each god's 50.
# Each card image is 2.75 x 3.75 in: the 2.5 x 3.5 in card plus 1/8 in bleed. Each god's front is embedded once
# and the serial is stamped on top, so the PDFs stay small.
#   Pantheon-Guardians-numbered.pdf       600 fronts, one per page at actual size with crop marks (god order, 01→50)
#   Pantheon-Guardians-back.pdf           the shared back, one page, same size
#   Pantheon-Guardians-proof.pdf         proof: back + every god in every finish (first number of each rarity)
#   Pantheon-Guardians-letter-sheets.pdf  letter, 8 per page (4 x 2), fronts then backs (150 pages)
import glob, os
from PIL import Image
from reportlab.pdfgen import canvas

IN = 72
CW, CH, B = 2.5 * IN, 3.5 * IN, 0.125 * IN
RUN = 50
RAR = ['C', 'MR', 'GR', 'UR', 'SR']
rarity = lambda n: 'SR' if n <= 2 else 'UR' if n <= 8 else 'GR' if n <= 18 else 'MR' if n <= 30 else 'C'
FIRST = {'SR': 1, 'UR': 3, 'GR': 9, 'MR': 19, 'C': 31}
gods = sorted({os.path.basename(f).rsplit('-', 1)[0] for f in glob.glob('cards/[0-9]*.png')})
assert len(gods) == 12, gods

def to_jpg(p):                        # one JPEG per card art; reportlab embeds a repeated image once
    q = 'cards/jpg/' + os.path.basename(p)[:-4] + '.jpg'
    im = Image.open(p).convert('RGB')               # 600 dpi renders → 400 dpi in the PDF (print shops need 300)
    im = im.resize((round(im.width * 2 / 3), round(im.height * 2 / 3)), Image.LANCZOS)
    im.save(q, 'JPEG', quality=88, dpi=(400, 400)); return q
ART = {(g, r): to_jpg(f'cards/{g}-{r}.png') for g in gods for r in RAR}; BACK = to_jpg('cards/back.png')
SER = [f'cards/serial/{n:02d}.png' for n in range(1, RUN + 1)]

def marks(c, x, y, ln=0.25 * IN, gap=0.0625 * IN):
    c.setLineWidth(0.25); c.setStrokeColorRGB(0, 0, 0)
    for tx in (x, x + CW):
        for ty, d in ((y, -1), (y + CH, 1)): c.line(tx, ty + d * (B + gap), tx, ty + d * (B + gap + ln))
    for ty in (y, y + CH):
        for tx, d in ((x, -1), (x + CW, 1)): c.line(tx + d * (B + gap), ty, tx + d * (B + gap + ln), ty)

def card(c, x, y, art, n=None):       # x, y = bottom-left of the trim
    c.drawImage(art, x - B, y - B, CW + 2 * B, CH + 2 * B)
    if n: c.drawImage(SER[n - 1], x - B, y - B, CW + 2 * B, CH + 2 * B, mask='auto')

PW, PH = 3.25 * IN, 4.25 * IN
def single(name, items, title):
    c = canvas.Canvas(name, pagesize=(PW, PH)); c.setTitle(title); c.setAuthor('Align')
    x, y = (PW - CW) / 2, (PH - CH) / 2
    for art, n in items: card(c, x, y, art, n); marks(c, x, y); c.showPage()
    c.save()

single('Pantheon-Guardians-numbered.pdf', [(ART[g, rarity(n)], n) for g in gods for n in range(1, RUN + 1)], 'Align Pantheon · Guardians · 12 x 50 numbered fronts')
single('Pantheon-Guardians-back.pdf', [(BACK, None)], 'Align Pantheon · card back')
single('Pantheon-Guardians-proof.pdf', [(BACK, None)] + [(ART[g, r], FIRST[r]) for g in gods for r in ['C', 'MR', 'GR', 'UR', 'SR']], 'Align Pantheon · Guardians · proof, every god in every finish')

# letter sheets: 8 cards per page on letter paper (11 x 8.5 in, landscape so the cards stay upright for duplex),
# 4 across x 2 down, cards butted trim to trim so neighbours share a cut line. Bleed is kept only on the outer edges
# of the grid. Crop marks sit in the margins, lined up with every cut line (short marks, no lines across the cards).
# Backs mirror the columns so they line up when printed double-sided (flip on the long edge).
LW, LH = 792, 612
COLS, ROWS = 4, 2
GW, GH = COLS * CW, ROWS * CH                                   # 720 x 504 pt of trimmed cards
X0, Y0 = (LW - GW) / 2, (LH - GH) / 2                           # bottom-left of the grid (PDF coordinates)
def sheet_marks(c, L=12, GAP=3):
    c.setLineWidth(0.5); c.setStrokeColorRGB(0, 0, 0)
    for col in range(COLS + 1):
        x = X0 + col * CW
        c.line(x, Y0 - B - GAP, x, Y0 - B - GAP - L); c.line(x, Y0 + GH + B + GAP, x, Y0 + GH + B + GAP + L)
    for row in range(ROWS + 1):
        y = Y0 + row * CH
        c.line(X0 - B - GAP, y, X0 - B - GAP - L, y); c.line(X0 + GW + B + GAP, y, X0 + GW + B + GAP + L, y)
def tile(c, x, y, col, row, art, n):
    # clip to the trim, plus the bleed on whichever sides face the outside of the grid
    l = B if col == 0 else 0; r = B if col == COLS - 1 else 0
    btm = B if row == ROWS - 1 else 0; tp = B if row == 0 else 0
    c.saveState(); pth = c.beginPath(); pth.rect(x - l, y - btm, CW + l + r, CH + btm + tp); c.clipPath(pth, stroke=0, fill=0)
    card(c, x, y, art, n); c.restoreState()
all_fronts = [(ART[g, rarity(n)], n, g.split('-')[-1].capitalize()) for g in gods for n in range(1, RUN + 1)]
PER = COLS * ROWS
c = canvas.Canvas('Pantheon-Guardians-letter-sheets.pdf', pagesize=(LW, LH)); c.setTitle('Align Pantheon · Guardians · letter sheets, 8 per page'); c.setAuthor('Align')
for s in range(0, len(all_fronts), PER):
    chunk = all_fronts[s:s + PER]
    for side in ('fronts', 'backs'):
        for i, (art, n, _) in enumerate(chunk):
            col, row = i % COLS, i // COLS
            if side == 'backs': col = COLS - 1 - col
            x, y = X0 + col * CW, Y0 + GH - (row + 1) * CH
            tile(c, x, y, col, row, art if side == 'fronts' else BACK, n if side == 'fronts' else None)
        sheet_marks(c)
        f0, fl = chunk[0], chunk[-1]
        c.setFont('Courier', 5.5); c.setFillColorRGB(0.533, 0.533, 0.533)
        c.drawCentredString(LW / 2, 14, (f'ALIGN HOUSTON · PANTHEON · SHEET {s // PER + 1} OF {len(all_fronts) // PER} · FRONTS · {f0[2]} {f0[1]:02d} → {fl[2]} {fl[1]:02d}'
                         if side == 'fronts' else f'ALIGN HOUSTON · PANTHEON · SHEET {s // PER + 1} OF {len(all_fronts) // PER} · BACKS (print double-sided, flip on long edge)'))
        c.showPage()
c.save()
for f in sorted(glob.glob('Pantheon-Guardians-*.pdf')): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
