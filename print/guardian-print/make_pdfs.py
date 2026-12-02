# Guardian print PDFs: 12 gods x 50 numbered cards (№ 01/50 to 50/50), from the 600 dpi renders in cards/.
# Each card image is 2.75 x 3.75 in: the 2.5 x 3.5 in card plus 1/8 in bleed. Each god's front is embedded once
# and the serial is stamped on top, so the PDFs stay small.
#   Pantheon-Guardians-numbered.pdf       600 fronts, one per page at actual size with crop marks (god order, 01→50)
#   Pantheon-Guardians-back.pdf           the shared back, one page, same size
#   Pantheon-Guardians-1-each.pdf         proof: back + one of each front (№ 01/50)
#   Pantheon-Guardians-letter-sheets.pdf  letter landscape, 3 x 2, fronts then backs for double-sided printing (200 pages)
import glob, os
from PIL import Image
from reportlab.pdfgen import canvas

IN = 72
CW, CH, B = 2.5 * IN, 3.5 * IN, 0.125 * IN
RUN = 50
fronts = sorted(glob.glob('cards/[0-9]*.png'))
assert len(fronts) == 12, fronts

def to_jpg(p):                        # one JPEG per card art; reportlab embeds a repeated image once
    q = 'cards/jpg/' + os.path.basename(p)[:-4] + '.jpg'
    Image.open(p).convert('RGB').save(q, 'JPEG', quality=94, dpi=(600, 600)); return q
FR = [to_jpg(p) for p in fronts]; BACK = to_jpg('cards/back.png')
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

single('Pantheon-Guardians-numbered.pdf', [(f, n) for f in FR for n in range(1, RUN + 1)], 'Align Pantheon · Guardians · 12 x 50 numbered fronts')
single('Pantheon-Guardians-back.pdf', [(BACK, None)], 'Align Pantheon · card back')
single('Pantheon-Guardians-1-each.pdf', [(BACK, None)] + [(f, 1) for f in FR], 'Align Pantheon · Guardians · proof, one of each')

# letter sheets: 3 x 2 per page, fronts then their backs (mirrored columns, so they line up double-sided)
LW, LH = 11 * IN, 8.5 * IN
cols, rows, gx, gy = 3, 2, 0.75 * IN, 0.5 * IN
tw, th = cols * CW + (cols - 1) * gx, rows * CH + (rows - 1) * gy
ox, oy = (LW - tw) / 2, (LH - th) / 2
all_fronts = [(f, n) for f in FR for n in range(1, RUN + 1)]
c = canvas.Canvas('Pantheon-Guardians-letter-sheets.pdf', pagesize=(LW, LH)); c.setTitle('Align Pantheon · Guardians · letter sheets'); c.setAuthor('Align')
for s in range(0, len(all_fronts), cols * rows):
    chunk = all_fronts[s:s + cols * rows]
    for side in ('fronts', 'backs'):
        for i, (art, n) in enumerate(chunk):
            col, row = i % cols, i // cols
            if side == 'backs': col = cols - 1 - col
            x, y = ox + col * (CW + gx), oy + th - CH - row * (CH + gy)
            card(c, x, y, art if side == 'fronts' else BACK, n if side == 'fronts' else None); marks(c, x, y, ln=0.15 * IN)
        c.setFont('Helvetica', 7); c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawString(0.4 * IN, 0.3 * IN, f'Align Pantheon · Guardians · sheet {s // 6 + 1} of {len(all_fronts) // 6} · {side}' + (' (print double-sided, flip on long edge)' if side == 'backs' else ''))
        c.showPage()
c.save()
for f in sorted(glob.glob('Pantheon-Guardians-*.pdf')): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
