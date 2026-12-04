# Reverse set: 12 gods x 10 cards, № 01/10–10/10, all with mirrored ink art.
# 01–03 are reverse holo (foil on the card body, code RH); 04–10 are plain mirrored cards (code M).
#   Pantheon-Reverse-numbered.pdf       180 fronts, one per page at actual size with crop marks
#   Pantheon-Reverse-letter-sheets.pdf  letter, 8 per page (4 x 2), fronts then backs, margin crop marks (46 pages)
# The back is the same Pantheon back (Pantheon-Guardians-back.pdf).
import glob, os, importlib.util, sys
from PIL import Image
from reportlab.pdfgen import canvas
IN = 72; CW, CH, B = 2.5 * IN, 3.5 * IN, 0.125 * IN
# RUN and HOLO come from the environment (default 10 and 3); other runs get their own file names
RUN, HOLO = int(os.environ.get('RUN', 10)), int(os.environ.get('HOLO', 3))
TAG = 'Reverse' if RUN == 10 else f'Reverse-{RUN}-per-god'
SERDIR = 'serial-rh' if RUN == 10 else f'serial-rh{RUN}'
os.makedirs('cards/jpg', exist_ok=True)
def to_jpg(p):
    q = 'cards/jpg/' + os.path.basename(p)[:-4] + '.jpg'
    im = Image.open(p).convert('RGB'); im = im.resize((round(im.width * 2 / 3), round(im.height * 2 / 3)), Image.LANCZOS)
    im.save(q, 'JPEG', quality=88, dpi=(400, 400)); return q
gods = sorted(os.path.basename(f)[:-7] for f in glob.glob('cards/[0-9]*-RH.png')); assert len(gods) == 12, gods
ART = {g: to_jpg(f'cards/{g}-RH.png') for g in gods}; PLAIN = {g: to_jpg(f'cards/{g}-RHBASE.png') for g in gods}; BACK = to_jpg('cards/back.png')
art = lambda g, n: ART[g] if n <= HOLO else PLAIN[g]
SER = [f'cards/{SERDIR}/{n:02d}.png' for n in range(1, RUN + 1)]
def card(c, x, y, art, n=None):
    c.drawImage(art, x - B, y - B, CW + 2 * B, CH + 2 * B)
    if n: c.drawImage(SER[n - 1], x - B, y - B, CW + 2 * B, CH + 2 * B, mask='auto')
def marks(c, x, y, ln=0.25 * IN, gap=0.0625 * IN):
    c.setLineWidth(0.25); c.setStrokeColorRGB(0, 0, 0)
    for tx in (x, x + CW):
        for ty, d in ((y, -1), (y + CH, 1)): c.line(tx, ty + d * (B + gap), tx, ty + d * (B + gap + ln))
    for ty in (y, y + CH):
        for tx, d in ((x, -1), (x + CW, 1)): c.line(tx + d * (B + gap), ty, tx + d * (B + gap + ln), ty)
PW, PH = 3.25 * IN, 4.25 * IN
c = canvas.Canvas(f'Pantheon-{TAG}-numbered.pdf', pagesize=(PW, PH)); c.setTitle(f'Align Pantheon · Reverse holo · 12 x {RUN} numbered fronts'); c.setAuthor('Align')
for g in gods:
    for n in range(1, RUN + 1):
        x, y = (PW - CW) / 2, (PH - CH) / 2; card(c, x, y, art(g, n), n); marks(c, x, y); c.showPage()
c.save()
# letter sheets: same layout as the guardian sheets (8 per page, cards butted, margin marks only)
LW, LH = 792, 612; COLS, ROWS = 4, 2; GW, GH = COLS * CW, ROWS * CH; X0, Y0 = (LW - GW) / 2, (LH - GH) / 2
def sheet_marks(c, L=12, GAP=3):
    c.setLineWidth(0.5); c.setStrokeColorRGB(0, 0, 0)
    for col in range(COLS + 1):
        x = X0 + col * CW; c.line(x, Y0 - B - GAP, x, Y0 - B - GAP - L); c.line(x, Y0 + GH + B + GAP, x, Y0 + GH + B + GAP + L)
    for row in range(ROWS + 1):
        y = Y0 + row * CH; c.line(X0 - B - GAP, y, X0 - B - GAP - L, y); c.line(X0 + GW + B + GAP, y, X0 + GW + B + GAP + L, y)
def tile(c, x, y, col, row, art, n):
    l = B if col == 0 else 0; r = B if col == COLS - 1 else 0; btm = B if row == ROWS - 1 else 0; tp = B if row == 0 else 0
    c.saveState(); pth = c.beginPath(); pth.rect(x - l, y - btm, CW + l + r, CH + btm + tp); c.clipPath(pth, stroke=0, fill=0)
    card(c, x, y, art, n); c.restoreState()
fronts = [(art(g, n), n, g.split('-')[-1].capitalize()) for g in gods for n in range(1, RUN + 1)]
PER = COLS * ROWS; pages = (len(fronts) + PER - 1) // PER
c = canvas.Canvas(f'Pantheon-{TAG}-letter-sheets.pdf', pagesize=(LW, LH)); c.setTitle('Align Pantheon · Reverse holo · letter sheets, 8 per page'); c.setAuthor('Align')
for s in range(0, len(fronts), PER):
    chunk = fronts[s:s + PER]
    for side in ('fronts', 'backs'):
        for i, (art, n, _) in enumerate(chunk):
            col, row = i % COLS, i // COLS
            if side == 'backs': col = COLS - 1 - col
            tile(c, X0 + col * CW, Y0 + GH - (row + 1) * CH, col, row, art if side == 'fronts' else BACK, n if side == 'fronts' else None)
        sheet_marks(c)
        f0, fl = chunk[0], chunk[-1]
        c.setFont('Courier', 5.5); c.setFillColorRGB(0.533, 0.533, 0.533)
        c.drawCentredString(LW / 2, 14, f'ALIGN HOUSTON · PANTHEON REVERSE HOLO · SHEET {s // PER + 1} OF {pages} · ' +
                            (f'FRONTS · {f0[2]} {f0[1]:02d} → {fl[2]} {fl[1]:02d}' if side == 'fronts' else 'BACKS (print double-sided, flip on long edge)'))
        c.showPage()
c.save()
for f in sorted(glob.glob(f'Pantheon-{TAG}-*.pdf')): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
