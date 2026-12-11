import sys, json, time, requests
UA={"User-Agent":"AlignDesignResearch/1.0 (research script)"}
API="https://commons.wikimedia.org/w/api.php"
def get(params):
    params.update(format="json")
    for i in range(int(__import__("os").environ.get("TRIES","25"))):
        try:
            r=requests.get(API,params=params,headers=UA,timeout=60)
            if r.status_code==429: time.sleep(min(int(r.headers.get("retry-after","10") or 10),30)+3); continue
            if r.status_code!=200: time.sleep(15); continue
            time.sleep(2); return r.json()
        except Exception as e:
            time.sleep(15)
    return {}
def catmembers(cat, typ="file|subcat", limit=500):
    out=[];cont={}
    while True:
        d=get(dict(action="query",list="categorymembers",cmtitle="Category:"+cat,cmtype=typ,cmlimit=limit,**cont))
        out+= [m["title"] for m in d.get("query",{}).get("categorymembers",[])]
        if "continue" in d and len(out)<2000: cont=d["continue"]
        else: break
    return out
def search(q, ns=6, limit=50):
    d=get(dict(action="query",list="search",srsearch=q,srnamespace=ns,srlimit=limit))
    return [m["title"] for m in d.get("query",{}).get("search",[])]
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="cat":
        for t in catmembers(sys.argv[2]): print(t)
    elif mode=="search":
        for t in search(sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 6): print(t)
