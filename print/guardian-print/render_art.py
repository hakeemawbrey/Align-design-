# Render each guardian's art window for print with the art board's exact CSS (art-board/index.html),
# so every finish matches the approved artifact: C Print, MR Silver, GR Gold, UR Pearl, SR Gold on cream.
# The window is drawn at the board's own size and scaled up (deviceScaleFactor) to 1267 x 792 px = 152 x 95 pt at 600 dpi,
# using the full-resolution plates and foil masks instead of the board's small previews.
import re, json, subprocess, os, base64
# masks are embedded as data URIs: Chromium refuses CSS mask images from local files
MASK = lambda n: 'data:image/png;base64,' + base64.b64encode(open(f'masks/{n}.png', 'rb').read()).decode()
board = open('../art-board/index.html', encoding='utf-8').read()
css = re.search(r'<style>(.*?)</style>', board, re.S).group(1)
GODS = [('01-aries-ares','aries'),('02-taurus-aphrodite','taurus'),('03-gemini-hermes','gemini'),('04-cancer-artemis','cancer'),
        ('05-leo-apollo','leo'),('06-virgo-demeter','virgo'),('07-libra-athena','libra'),('08-scorpio-hades','scorpio'),
        ('09-sagittarius-zeus','sagittarius'),('10-capricorn-kronos','capricorn'),('11-aquarius-hera','aquarius'),('12-pisces-poseidon','pisces')]
EDGE = { 'aries':'#fbc1b1','taurus':'#d5fbb1','gemini':'#fbdeb1','cancer':'#b1d1fb','leo':'#fbd0b1','virgo':'#fbb1c4','libra':'#eab1fb',
         'scorpio':'#fbb1cc','sagittarius':'#deb1fb','capricorn':'#b1fbec','aquarius':'#b1defb','pisces':'#c5b1fb' }
FX = {'C':'print','MR':'silver','GR':'gold','UR':'pearl','SR':'goldpaper'}
html = ['<!doctype html><meta charset="utf-8"><style>', css,
        'body{margin:0;background:transparent} .card{width:220px;height:308px;position:relative;box-shadow:none;background:none}</style><body>']
for name, sign in GODS:
    for code, fx in FX.items():
        html.append(f'<div class="card fx-{fx}" id="{name}-{code}" style="--edge:{EDGE[sign]}aa"><div class="art">'
                    f'<div class="fi tall" style="--fp:50% 1%"><img src="../guardian-art/plates/{name}.jpg">'
                    f'<div class="foil" style="-webkit-mask-image:url({MASK(name)});mask-image:url({MASK(name)})"></div></div>'
                    f'<div class="grain"></div><div class="edge"></div></div></div>')
open('window.html', 'w', encoding='utf-8').write('\n'.join(html))
