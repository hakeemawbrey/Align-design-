# Guardian print PDFs: 12 gods x 50 numbered cards (№ 01/50 to 50/50), from the 600 dpi renders in cards/.
# Rarity by number, the same for every god: 01–02 SR (gold on cream), 03–08 UR (pearl), 09–18 GR (gold),
# 19–30 MR (silver), 31–50 C (print) — 2 / 6 / 10 / 12 / 20 of each god's 50.
# Each card image is 2.75 x 3.75 in: the 2.5 x 3.5 in card plus 1/8 in bleed. Each god's front is embedded once
# and the serial is stamped on top, so the PDFs stay small.
#   Pantheon-Guardians-numbered.pdf       600 fronts, one per page at actual size with crop marks (god order, 01→50)
#   Pantheon-Guardians-back.pdf           the shared back, one page, same size
#   Pantheon-Guardians-1-each.pdf         proof: back + every god in every finish (first number of each rarity)
#   Pantheon-Guardians-letter-sheets.pdf  letter landscape, 3 x 2 like the SF-01 sheets, fronts then backs (200 pages)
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
single('Pantheon-Guardians-1-each.pdf', [(BACK, None)] + [(ART[g, r], FIRST[r]) for g in gods for r in ['C', 'MR', 'GR', 'UR', 'SR']], 'Align Pantheon · Guardians · proof, every god in every finish')

# letter sheets, laid out exactly like the SF-01 sheets (cards.html view=sheet): letter landscape, 3 x 2 cards packed
# edge to edge (each 198 x 270 pt with its bleed), centred; crop marks only in the outer margins, lined up with every
# trim edge (18 pt long, 5 pt from the grid, 0.5 pt); a grey label up the left edge. Backs mirror the columns.
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
LW, LH = 792, 612
COLS, ROWS, CELLW, CELLH = 3, 2, CW + 2 * B, CH + 2 * B
X0, Y0 = (LW - COLS * CELLW) / 2, (LH - ROWS * CELLH) / 2          # from the top-left, as in cards.html
def top(y): return LH - y                                           # cards.html measures from the top; PDF from the bottom
def sheet_marks(c, L=18, GAP=5):
    # cut lines run the full width and height of the page along every trim edge (on top of the cards, so they
    # show exactly where to cut); the margin marks stay as well
    c.setLineWidth(0.3); c.setStrokeColorRGB(0, 0, 0)
    for col in range(COLS):
        for x in (X0 + col * CELLW + B, X0 + col * CELLW + CELLW - B): c.line(x, 0, x, LH)
    for row in range(ROWS):
        for y in (Y0 + row * CELLH + B, Y0 + row * CELLH + CELLH - B): c.line(0, top(y), LW, top(y))
    c.setLineWidth(0.5); c.setStrokeColorRGB(0, 0, 0)
    for col in range(COLS):
        for x in (X0 + col * CELLW + B, X0 + col * CELLW + CELLW - B):
            c.line(x, top(Y0 - GAP - L), x, top(Y0 - GAP))
            c.line(x, top(Y0 + ROWS * CELLH + GAP), x, top(Y0 + ROWS * CELLH + GAP + L))
    for row in range(ROWS):
        for y in (Y0 + row * CELLH + B, Y0 + row * CELLH + CELLH - B):
            c.line(X0 - GAP - L, top(y), X0 - GAP, top(y))
            c.line(X0 + COLS * CELLW + GAP, top(y), X0 + COLS * CELLW + GAP + L, top(y))
def label(c, text):
    c.saveState(); c.setFont('Courier', 5.5); c.setFillColorRGB(0.533, 0.533, 0.533)
    c.translate(30, LH / 2); c.rotate(90); c.drawCentredString(0, -2, text); c.restoreState()
all_fronts = [(ART[g, rarity(n)], n, g.split('-')[-1].capitalize()) for g in gods for n in range(1, RUN + 1)]
c = canvas.Canvas('Pantheon-Guardians-letter-sheets.pdf', pagesize=(LW, LH)); c.setTitle('Align Pantheon · Guardians · letter sheets'); c.setAuthor('Align')
for s in range(0, len(all_fronts), COLS * ROWS):
    chunk = all_fronts[s:s + COLS * ROWS]
    for side in ('fronts', 'backs'):
        for i, (art, n, _) in enumerate(chunk):
            col, row = i % COLS, i // COLS
            if side == 'backs': col = COLS - 1 - col                 # the grid is centred, so backs line up on either flip
            x, y = X0 + col * CELLW + B, top(Y0 + row * CELLH + CELLH - B)   # bottom-left of the trim
            card(c, x, y, art if side == 'fronts' else BACK, n if side == 'fronts' else None)
        sheet_marks(c)
        f0, fl = chunk[0], chunk[-1]
        label(c, f'ALIGN HOUSTON · PANTHEON · FRONTS · {f0[2]} {f0[1]:02d} → {fl[2]} {fl[1]:02d}' if side == 'fronts'
                 else 'ALIGN HOUSTON · PANTHEON · BACKS (print double-sided)')
        c.showPage()
c.save()
for f in sorted(glob.glob('Pantheon-Guardians-*.pdf')): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
