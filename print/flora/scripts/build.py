import json, os, re
R='/tmp/claude-0/s/247121058610/scratchpad/plants'
FAM={'folio':'Botanical books','herbal':'Herbals and nature prints','east':'Japan and China','ornament':'Decorative art'}
cat=[]
for k in FAM:
    p=f'{R}/cat/{k}.json'
    if not os.path.exists(p): continue
    for e in json.load(open(p)):
        if not os.path.exists(f"{R}/board/t/{e['id']}.jpg"): continue
        n=(e.get('notes') or '')
        flag=bool(re.search(r'FLAG|SENSITIVE|CC BY|no rights|borderline|unverified|believed not',n+' '+(e.get('licence') or ''),re.I))
        cat.append(dict(id=e['id'],f=k,s=e.get('series',''),t=e.get('title',''),p=e.get('plant',''),l=e.get('latin') or '',
          sg=e.get('signs') or [],a=e.get('artist') or '',d=str(e.get('date') or ''),m=e.get('medium') or '',
          la=bool(e.get('line_art')),c=bool(e.get('colour')),i=e.get('institution') or '',lic=e.get('licence') or '',
          u=e.get('page_url') or '',iu=e.get('image_url') or '',w=e.get('w'),h=e.get('h'),ti=e.get('tier_idea') or '',n=n,fl=flag))
json.dump(cat,open(f'{R}/board/catalog.json','w'),ensure_ascii=False,separators=(',',':'))
L=json.load(open(f'{R}/cat/lore.json'))
signs=[]
for s in L['signs']:
    pr=s['primary']; q=pr['sources'][0] if pr.get('sources') else {}
    signs.append(dict(sign=s['sign'],dates=s['dates'],ruler=s['ruler'],plant=pr['plant'],latin=pr.get('latin',''),
      quote=q.get('quote',''),qsrc=q.get('source',''),qcite=q.get('citation',''),qurl=q.get('url',''),
      meaning=(pr.get('floriography') or {}).get('meaning',''),line=pr.get('align_line',''),why=pr.get('note',''),
      alts=[dict(p=a['plant'],line=a.get('align_line',''),m=(a.get('floriography') or {}).get('meaning','')) for a in s['alternates']],
      cross=s.get('cross_tradition',{}),pan=s.get('pantheon_pairing',''),ladder=s.get('rarity_ladder',[])))
json.dump(dict(signs=signs,ladder=json.load(open(f'{R}/board/ladder.json'))),open(f'{R}/board/lore.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(cat),'items', sum(x['fl'] for x in cat),'flagged', os.path.getsize(f'{R}/board/catalog.json')//1024,'KB')
