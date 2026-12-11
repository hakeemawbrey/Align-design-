import sys, json, time, requests
UA={"User-Agent":"AlignDesignResearch/1.0"}
q=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 40
ids=requests.get("https://collectionapi.metmuseum.org/public/collection/v1.1/search",params=dict(q=q,hasImages="true"),headers=UA).json().get("objectIDs") or []
out=[]
for i in ids[:n]:
    try: o=requests.get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}",headers=UA,timeout=30).json()
    except Exception as e: print(i,e); continue
    time.sleep(0.3)
    if not o.get("isPublicDomain") or not o.get("primaryImage"): continue
    print(i, o["artistDisplayName"][:25],"|",o["title"][:80],"|",o["objectDate"],"|",o["medium"][:40],"|",o["primaryImageSmall"])
