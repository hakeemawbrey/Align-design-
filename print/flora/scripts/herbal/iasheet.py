import sys,subprocess
ident,name,start,stop,step=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6])
urls=[f"https://archive.org/download/{ident}/page/n{i}_w200.jpg" for i in range(start,stop,step)]
open(f"../review-herbal/{name}.idx","w").write("\n".join(f"{k}\tn{i}" for k,i in enumerate(range(start,stop,step))))
subprocess.run(["python3","sheet.py",f"../review-herbal/{name}.jpg"]+urls)
