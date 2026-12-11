# Reads entries.py (list ENTRIES of dicts), downloads, verifies, writes cat/herbal.json
import json, os, io, re, time, sys, html, requests
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0,os.path.dirname(__file__))
from cx import get
UA={"User-Agent":"AlignDesignResearch/1.0 (research script)"}
BASE="/tmp/claude-0/s/247121058610/scratchpad/plants"
from entries import ENTRIES
cache_fn=os.path.join(os.path.dirname(__file__),"meta_cache.json")
cache=json.load(open(cache_fn)) if os.path.exists(cache_fn) else {}
def strip(s): return re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>","",s or ""))).strip()
def commons_meta(title):
    if title in cache: return cache[title]
    d=get(dict(action="query",titles=title,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=1280))
    p=list(d["query"]["pages"].values())[0]
    ii=p["imageinfo"][0]; em=ii.get("extmetadata",{})
    w,h=ii["width"],ii["height"]
    if w<=1280: thumb="SMALL:"+ii["url"]
    else: thumb=ii.get("thumburl",ii["url"])
    if w>h and w>1920:
        d=get(dict(action="query",titles=title,prop="imageinfo",iiprop="url",iiurlwidth=1920))
        thumb=list(d["query"]["pages"].values())[0]["imageinfo"][0].get("thumburl",thumb)
    thumb=thumb.split("?")[0]
    m=dict(orig=ii["url"],thumb=thumb,page=ii["descriptionurl"],ow=w,oh=h,
      licence=strip(em.get("LicenseShortName",{}).get("value")),
      usage=strip(em.get("UsageTerms",{}).get("value")),
      artist=strip(em.get("Artist",{}).get("value"))[:200],
      date=strip(em.get("DateTimeOriginal",{}).get("value"))[:100],
      credit=strip(em.get("Credit",{}).get("value"))[:200])
    cache[title]=m; json.dump(cache,open(cache_fn,"w"),indent=0); return m
def fetch(url):
    for i in range(int(__import__("os").environ.get("TRIES","25"))):
        try:
            r=requests.get(url,headers=UA,timeout=120)
            if r.status_code==200: return r.content
            if r.status_code==429: time.sleep(min(int(r.headers.get("retry-after","10") or 10),int(os.environ.get("MAXWAIT","660")))+5); continue
            time.sleep(10)
        except Exception: time.sleep(10)
    raise Exception("fetch fail %s"%url)
out=[];fails=[]
ORDER=sorted(ENTRIES,key=lambda e: e['src'].startswith('File:'))
for e in ORDER:
    e=dict(e); src=e.pop("src"); lic_seen=e.pop("lic_seen",None); alt=e.pop("alt",None)
    try:
        if src.startswith("File:"):
            try:
                m=commons_meta(src)
                if not m: raise Exception("no meta")
            except Exception:
                if not os.path.exists(f"{BASE}/img/{e['id']}.jpg") and not alt: raise
                import urllib.parse
                t=src.replace(" ","_")
                m=dict(orig="https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(t[5:]),thumb=alt,page="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(t),
                       licence=lic_seen or "Public domain (Commons tag seen during research via API; full metadata unavailable at build time)",usage="",artist="",date="",credit="")
            e.setdefault("institution","Wikimedia Commons"+(" (via "+e.pop("via")+")" if "via" in e else ""))
            e.setdefault("licence","Wikimedia Commons: "+m["licence"]+(" — "+m["usage"] if m["usage"] and m["usage"]!=m["licence"] else ""))
            e.setdefault("page_url",m["page"]); e.setdefault("image_url",m["orig"]); dl=m["thumb"]
            if not e.get("date"): e["date"]=m["date"]
            e.setdefault("commons_artist_field",m["artist"])
        else:
            dl=e.pop("dl",src); e.setdefault("image_url",src)
        fn=f"{BASE}/img/{e['id']}.jpg"
        if not os.path.exists(fn):
            if dl and dl.startswith("SMALL:"):
                if os.environ.get("SKIPSMALL"): raise Exception("small original on upload.wikimedia.org rate-limited (retry-after 600) - skipped")
                dl=dl[6:]
            try: im=Image.open(io.BytesIO(fetch(dl))).convert("RGB")
            except Exception:
                if not alt: raise
                im=Image.open(io.BytesIO(fetch(alt))).convert("RGB"); e["image_url_used"]=alt
            if max(im.size)>1400: im.thumbnail((1400,1400),Image.LANCZOS)
            im.save(fn,quality=90)
        im=Image.open(fn); im.load()
        if min(im.size)<300: raise Exception("too small %s"%(im.size,))
        e["w"],e["h"]=im.size; e["local"]=f"img/{e['id']}.jpg"
        out.append(e); print("ok",e["id"],im.size,flush=True)
    except Exception as ex:
        fails.append((e["id"],str(ex))); print("FAIL",e["id"],ex,flush=True)
    time.sleep(15 if src.startswith('File:') else 0.5)
order=["id","series","title","plant","latin","signs","artist","engraver","date","medium","line_art","colour","institution","licence","page_url","image_url","local","w","h","tier_idea","notes"]
out=[{**{k:o.get(k,"") for k in order},**{k:v for k,v in o.items() if k not in order}} for o in out]
json.dump(out,open(f"{BASE}/cat/herbal.json","w"),indent=1,ensure_ascii=False)
print(len(out),"ok;",len(fails),"fails",fails)
