import json, os
from PIL import Image
R='/tmp/claude-0/s/247121058610/scratchpad/plants'; B=f'{R}/board'
os.makedirs(f'{B}/s',exist_ok=True); os.makedirs(f'{B}/L',exist_ok=True)
cat=json.load(open(f'{B}/catalog.json')); CW,CH,N=300,420,10
for f in os.listdir(f'{B}/s'): os.remove(f'{B}/s/{f}')
for si in range(0,len(cat),N*N):
    chunk=cat[si:si+N*N]; sheet=Image.new('RGB',(CW*N,CH*N),(243,239,230))
    for k,e in enumerate(chunk):
        src=f"{R}/img/{e['id']}.jpg"
        im=Image.open(src); im.draft('RGB',(CW*2,CH*2)); im=im.convert('RGB'); im.thumbnail((CW-6,CH-6),Image.LANCZOS)
        sheet.paste(im,((k%N)*CW+(CW-im.width)//2,(k//N)*CH+(CH-im.height)//2))
        e['sp']=si//(N*N); e['k']=k
    sheet.save(f'{B}/s/{si//(N*N)}.jpg','JPEG',quality=72,optimize=True,progressive=True)
json.dump(cat,open(f'{B}/catalog.json','w'),ensure_ascii=False,separators=(',',':'))
lad=json.load(open(f'{B}/ladder.json')); ids={i for v in lad.values() for i in v}
for f in os.listdir(f'{B}/L'): os.remove(f'{B}/L/{f}')
for i in ids:
    im=Image.open(f'{R}/img/{i}.jpg'); im.draft('RGB',(1300,1300)); im=im.convert('RGB'); im.thumbnail((640,820),Image.LANCZOS)
    im.save(f'{B}/L/{i}.jpg','JPEG',quality=78,optimize=True,progressive=True)
print(len(os.listdir(f'{B}/s')),'sheets',len(ids),'ladder files')
