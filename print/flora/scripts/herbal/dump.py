import sys, os
from cx import catmembers
os.makedirs("lists",exist_ok=True)
for cat in sys.argv[1:]:
    fn="lists/"+cat.replace("/","_").replace(" ","_")[:80]+".txt"
    if os.path.exists(fn): continue
    titles=catmembers(cat)
    subs=[t for t in titles if t.startswith("Category:")]
    files=[t for t in titles if t.startswith("File:")]
    for s in subs[:30]:
        try: files += ["%s\t%s"%(t,s) for t in catmembers(s[9:],"file")]
        except Exception as e: print(e)
    open(fn,"w").write("\n".join(files+["#SUB "+s for s in subs]))
    print(cat,len(files),len(subs),flush=True)
