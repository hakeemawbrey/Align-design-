# usage: sheet.py out.jpg url1 url2 ... ; labels = index
import sys, io, requests, time
from PIL import Image, ImageDraw
UA={"User-Agent":"AlignDesignResearch/1.0"}
out=sys.argv[1]; urls=sys.argv[2:]
W=int(__import__("os").environ.get("SW",260));H=int(__import__("os").environ.get("SH",340));cols=int(__import__("os").environ.get("SC",6))
rows=(len(urls)+cols-1)//cols
S=Image.new("RGB",(cols*W,rows*H),"white");d=ImageDraw.Draw(S)
for i,u in enumerate(urls):
    try:
        im=Image.open(io.BytesIO(requests.get(u,headers=UA,timeout=60).content)).convert("RGB")
        im.thumbnail((W-10,H-30)); S.paste(im,((i%cols)*W+5,(i//cols)*H+25))
    except Exception as e: pass
    d.text(((i%cols)*W+5,(i//cols)*H+5),str(i),fill="red")
    time.sleep(0.5)
S.save(out,quality=80)
