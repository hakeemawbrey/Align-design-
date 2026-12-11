import sys,re,html
from cx import get
ts=[l.split("\t")[0] for l in sys.stdin.read().splitlines() if l.strip()]
def strip(s): return re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>","",s or ""))).strip()
for i in range(0,len(ts),40):
    d=get(dict(action="query",titles="|".join(ts[i:i+40]),prop="imageinfo",iiprop="size|extmetadata",iiextmetadatafilter="LicenseShortName|DateTimeOriginal"))
    for p in d["query"]["pages"].values():
        if "imageinfo" not in p: print("MISSING",p["title"]); continue
        ii=p["imageinfo"][0];em=ii["extmetadata"]
        print(f'{ii["width"]}x{ii["height"]}\t{strip(em.get("LicenseShortName",{}).get("value"))}\t{strip(em.get("DateTimeOriginal",{}).get("value"))[:20]}\t{p["title"]}')
