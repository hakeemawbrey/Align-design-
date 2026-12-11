import sys,requests,urllib.parse
q=sys.argv[1]
r=requests.get("https://api.artic.edu/api/v1/artworks/search",params=dict(q=q,limit=60,fields="id,title,artist_title,date_display,is_public_domain,image_id,medium_display"),headers={"User-Agent":"AlignDesignResearch/1.0"}).json()
kw=[k.lower() for k in sys.argv[2:]]
for r in r['data']:
    s=(str(r['artist_title'])+r['title']+str(r['medium_display'])).lower()
    if kw and not any(k in s for k in kw): continue
    print(r['id'],r['is_public_domain'],(r['artist_title'] or '')[:20],'|',r['title'][:90],'|',r['date_display'],'|',(r['medium_display'] or '')[:40],'|',r['image_id'])
