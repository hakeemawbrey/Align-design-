"""Copy only the CJK font chunks the template uses (fontsource splits CJK fonts by unicode-range) and write fonts/cjk.css."""
import re, shutil
from pathlib import Path
D = Path(__file__).parent
FS = Path('/tmp/claude-0/s/247121058610/scratchpad/fonts/node_modules/@fontsource')
used = {ord(c) for c in (D/'cards.html').read_text() if ord(c) >= 0x2E80}
FONTS = [('Brush', 'ma-shan-zheng', ['400']), ('SerifTC', 'noto-serif-tc', ['400', '700', '900'])]
def covers(rng):
    for part in rng.split(','):
        part = part.strip().replace('U+', '')
        a, b = (part.split('-') + [None])[:2]
        a = int(a, 16); b = int(b, 16) if b else a
        if any(a <= u <= b for u in used): return True
    return False
css = []
for fam, pkg, ws in FONTS:
    for w in ws:
        src = (FS/pkg/f'{w}.css').read_text()
        for block in re.findall(r'@font-face\s*{[^}]*}', src):
            rng = re.search(r'unicode-range:\s*([^;]+);', block)
            url = re.search(r'url\(\./files/([^)]+\.woff2)\)', block)
            if not (rng and url) or not covers(rng.group(1)): continue
            shutil.copy(FS/pkg/'files'/url.group(1), D/'fonts'/url.group(1))
            css.append(f"@font-face {{ font-family:{fam}; font-weight:{w}; src:url({url.group(1)}) format('woff2'); unicode-range:{rng.group(1)}; }}")
(D/'fonts'/'cjk.css').write_text('\n'.join(css) + '\n')
print(len(used), 'CJK chars,', len(css), 'chunks')
