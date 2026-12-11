import json, os, sys
from PIL import Image
R='/tmp/claude-0/s/247121058610/scratchpad/plants'
out=f'{R}/board/t'; n=0; miss=[]
for k in ['folio','herbal','east','ornament']:
    p=f'{R}/cat/{k}.json'
    if not os.path.exists(p): continue
    for e in json.load(open(p)):
        src=f"{R}/{e.get('local') or 'img/'+e['id']+'.jpg'}"
        dst=f"{out}/{e['id']}.jpg"
        if os.path.exists(dst): continue
        try:
            im=Image.open(src); im.draft('RGB',(900,900)); im=im.convert('RGB')
            im.thumbnail((440,560), Image.LANCZOS); im.save(dst,'JPEG',quality=74,optimize=True,progressive=True); n+=1
        except Exception as ex: miss.append((e['id'],str(ex)[:60]))
print('made',n,'missing',len(miss)); print(miss[:10])
