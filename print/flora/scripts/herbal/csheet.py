# csheet.py name titlesfile [grep] [max] -> review-herbal/name.jpg + name.idx
import sys, io, requests, time, re
from PIL import Image, ImageDraw
from cx import get
UA={"User-Agent":"AlignDesignResearch/1.0 (research script)"}
name,tf=sys.argv[1],sys.argv[2]; pat=sys.argv[3] if len(sys.argv)>3 else ""; mx=int(sys.argv[4]) if len(sys.argv)>4 else 48
titles=[l.split("\t")[0] for l in open(tf).read().splitlines() if l.startswith("File:") and re.search(pat,l,re.I) and not l.lower().split("\t")[0].endswith((".pdf",".djvu",".tif",".tiff"))][:mx]
thumbs={}
for i in range(0,len(titles),40):
    d=get(dict(action="query",titles="|".join(titles[i:i+40]),prop="imageinfo",iiprop="url",iiurlwidth=240))
    norm={n["to"]:n["from"] for n in d["query"].get("normalized",[])}
    for p in d["query"]["pages"].values():
        if "imageinfo" in p: thumbs[norm.get(p["title"],p["title"])]=p["imageinfo"][0]["thumburl"]
W=200;H=270;cols=8;rows=(len(titles)+cols-1)//cols
S=Image.new("RGB",(cols*W,rows*H),"white");dr=ImageDraw.Draw(S)
for i,t in enumerate(titles):
    if t in thumbs:
        try:
            im=Image.open(io.BytesIO(requests.get(thumbs[t],headers=UA,timeout=60).content)).convert("RGB")
            im.thumbnail((W-6,H-22)); S.paste(im,((i%cols)*W+3,(i//cols)*H+20))
        except Exception: pass
        time.sleep(0.2)
    dr.text(((i%cols)*W+3,(i//cols)*H+4),str(i),fill="red")
S.save(f"../review-herbal/{name}.jpg",quality=75)
open(f"../review-herbal/{name}.idx","w").write("\n".join(f"{i}\t{t}" for i,t in enumerate(titles)))
print(len(titles))
