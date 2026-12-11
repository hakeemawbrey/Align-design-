import json
R='/tmp/claude-0/s/247121058610/scratchpad/plants'
cat=[]
for k in ['folio','herbal','east','ornament']:
    try: cat+=json.load(open(f'{R}/cat/{k}.json'))
    except FileNotFoundError: pass
ids=[e['id'] for e in cat]
def f(p):
    m=[i for i in ids if i.startswith(p)]
    assert m, p
    return m[0]
P={
 'C':['ornament-verneuil-etude-n302','ornament-verneuil-etude-n164','ornament-verneuil-etude-n044','ornament-verneuil-etude-n271','ornament-verneuil-etude-n279','ornament-verneuil-etude-n253','ornament-verneuil-etude-n149','ornament-verneuil-etude-n273','ornament-verneuil-etude-n148','ornament-verneuil-etude-n018','ornament-verneuil-etude-n144','ornament-verneuil-etude-n063'],
 'MR':['folio-hortus-floridus-143','folio-hortus-floridus-69-','folio-hortus-floridus-175','folio-hortus-floridus-67-','folio-hortus-floridus-82-','folio-hortus-floridus-179','folio-hortus-floridus-71-','folio-hortus-floridus-148','folio-hortus-floridus-74-','folio-hortus-floridus-168','folio-hortus-floridus-111','folio-hortus-floridus-5-'],
 'GR':['ornament-crane-shakespeare-34','ornament-crane-shakespeare-18','ornament-crane-shakespeare-12','ornament-crane-shakespeare-09','ornament-crane-shakespeare-15','ornament-crane-shakespeare-30','ornament-crane-shakespeare-28','ornament-crane-shakespeare-02','ornament-crane-shakespeare-16','ornament-crane-shakespeare-21','ornament-crane-shakespeare-06','ornament-crane-shakespeare-19'],
 'UR':['east-hiroshige-roses-sparrow','east-hiroshige-canary-wisteria','east-hiroshige-iris','east-hiroshige-sparrows-poppies','east-hiroshige-peacock-peonies','east-hiroshige-morning-glories','east-hiroshige-kingfisher-hydrang','east-hiroshige-wren-chrysanthemum','east-hiroshige-superb-pinks','east-hiroshige-canary-camellias','east-hiroshige-warbler-plum','east-hiroshige-falcon-narcissus'],
 'SR':['ornament-grandville-t1-chardon','ornament-grandville-t1-rose','ornament-grandville-t1-bleuet','ornament-grandville-t1-nenuphar','ornament-grandville-t1-laurier','ornament-grandville-t1-lin','ornament-grandville-t2-hortensia','ornament-grandville-t1-fleur-de-grena','ornament-grandville-t1-illet','ornament-grandville-t1-pensee','ornament-grandville-t1-primevere','ornament-grandville-t1-narcisse'],
}
out={t:[f(p) for p in v] for t,v in P.items()}
# exact match for 'east-hiroshige-iris' (avoid iris-stream)
out['UR'][2]='east-hiroshige-iris' if 'east-hiroshige-iris' in ids else out['UR'][2]
json.dump(out,open(f'{R}/board/ladder.json','w'),indent=1)
# contact sheet
from PIL import Image, ImageDraw
W,H=180,240; sheet=Image.new('RGB',(W*12,H*5),'white')
for r,t in enumerate(out):
    for c,i in enumerate(out[t]):
        im=Image.open(f'{R}/board/t/{i}.jpg'); im.thumbnail((W-4,H-4)); sheet.paste(im,(c*W+2,r*H+2))
sheet.save(f'{R}/scripts-board/ladder-sheet.jpg',quality=80); print(json.dumps(out)[:200])
