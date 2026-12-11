import sys,io,requests,time
from PIL import Image
ident=sys.argv[1]; out=sys.argv[2]; ns=sys.argv[3:]
strips=[]
for n in ns:
    fn=f"../review-herbal/ia/{ident}_{n}.jpg"
    im=None
    for attempt in range(4):
      try: im=Image.open(fn); im.load(); break
      except Exception:
        import os
        if os.path.exists(fn): os.remove(fn)
        import subprocess
        subprocess.run(["curl","-sL","--retry","5","--retry-all-errors","-A","AlignDesignResearch/1.0","-o",fn,f"https://archive.org/download/{ident}/page/{n}_w1400.jpg"])
        time.sleep(2)
    w,h=im.size
    top=im.crop((0,0,w,int(h*.07))); bot=im.crop((0,int(h*.90),w,h))
    s=Image.new("RGB",(w,top.size[1]+bot.size[1]),"white"); s.paste(top,(0,0)); s.paste(bot,(0,top.size[1])); strips.append(s)
H=sum(s.size[1] for s in strips); W=max(s.size[0] for s in strips)
S=Image.new("RGB",(W,H),"white"); y=0
for s in strips: S.paste(s,(0,y)); y+=s.size[1]
S.save(out,quality=80)
