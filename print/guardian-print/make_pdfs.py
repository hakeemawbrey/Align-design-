# Guardian print PDFs, from the 600 dpi card renders in cards/ (each 2.75 x 3.75 in: 2.5 x 3.5 in card + 1/8 in bleed).
#   Pantheon-Guardians-1-each.pdf       one card per page, actual size, crop marks: back, then the 12 fronts
#   Pantheon-Guardians-letter-sheets.pdf  letter landscape, 3 x 2 cards with crop marks; fronts and backs alternate for duplex
import glob, os, io
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

IN = 72
CW, CH, B = 2.5 * IN, 3.5 * IN, 0.125 * IN          # card and bleed
fronts = sorted(glob.glob('cards/[0-9]*.png'))
back = 'cards/back.png'

def jpeg(path):                                    # PNG renders → high-quality JPEG to keep the PDF small
    buf = io.BytesIO(); Image.open(path).convert('RGB').save(buf, 'JPEG', quality=94, dpi=(600, 600)); buf.seek(0)
    return ImageReader(buf)
imgs = {p: jpeg(p) for p in fronts + [back]}

def crop_marks(c, x, y, gap=0.0625 * IN, ln=0.25 * IN):
    # marks at the trim lines, kept outside the bleed so they never print on the card
    c.setLineWidth(0.25); c.setStrokeColorRGB(0, 0, 0)
    for tx in (x, x + CW):
        for (ty, d) in ((y, -1), (y + CH, 1)):
            c.line(tx, ty + d * (B + gap), tx, ty + d * (B + gap + ln))
    for ty in (y, y + CH):
        for (tx, d) in ((x, -1), (x + CW, 1)):
            c.line(tx + d * (B + gap), ty, tx + d * (B + gap + ln), ty)

def place(c, path, x, y):                          # x, y = bottom-left of the trim
    c.drawImage(imgs[path], x - B, y - B, CW + 2 * B, CH + 2 * B)

# 1. one of each, actual size
PW, PH = 3.25 * IN, 4.25 * IN
c = canvas.Canvas('Pantheon-Guardians-1-each.pdf', pagesize=(PW, PH))
c.setTitle('Align Pantheon · Guardians · one of each'); c.setAuthor('Align')
for p in [back] + fronts:
    x, y = (PW - CW) / 2, (PH - CH) / 2
    place(c, p, x, y); crop_marks(c, x, y); c.showPage()
c.save()

# 2. letter sheets, 3 x 2, fronts then backs (backs mirrored left-right so they line up when printed double-sided)
LW, LH = 11 * IN, 8.5 * IN
cols, rows, gx = 3, 2, 0.75 * IN                   # gap between trims leaves room for bleed and marks
gy = 0.5 * IN
tw, th = cols * CW + (cols - 1) * gx, rows * CH + (rows - 1) * gy
ox, oy = (LW - tw) / 2, (LH - th) / 2
c = canvas.Canvas('Pantheon-Guardians-letter-sheets.pdf', pagesize=(LW, LH))
c.setTitle('Align Pantheon · Guardians · letter sheets'); c.setAuthor('Align')
for s in range(0, len(fronts), cols * rows):
    chunk = fronts[s:s + cols * rows]
    for side in ('front', 'back'):
        for i, p in enumerate(chunk):
            col, row = i % cols, i // cols
            if side == 'back': col = cols - 1 - col
            x, y = ox + col * (CW + gx), oy + th - CH - row * (CH + gy)
            place(c, p if side == 'front' else back, x, y); crop_marks(c, x, y, ln=0.15 * IN)  # short marks: clear of the next card's bleed
        c.setFont('Helvetica', 7); c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawString(0.4 * IN, 0.3 * IN, f'Align Pantheon · Guardians · sheet {s // 6 + 1} · {side}s' + (' (print double-sided, flip on long edge)' if side == 'back' else ''))
        c.showPage()
c.save()
for f in ('Pantheon-Guardians-1-each.pdf', 'Pantheon-Guardians-letter-sheets.pdf'):
    print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
