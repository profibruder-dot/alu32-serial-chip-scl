import re,sys
src,dst=sys.argv[1],sys.argv[2]
pts=[(2396.55,2366.90),(2642.25,2216.30),(1979.25,2823.10)]
t=open(src,errors="ignore").read()
m=re.search(r"(?m)^NETS\s+\d+\s*;(.*?)^END NETS",t,re.S)
ents=m.group(1).split(";")
def vias(route):
    tok=route.replace("("," ( ").replace(")"," ) ").split()
    cur=(0.0,0.0); out=[]; k=0
    while k<len(tok):
        if tok[k]=="(":
            j=tok.index(")",k); v=tok[k+1:j]; k=j+1
            x=cur[0] if v[0]=="*" else int(v[0])/1000.0
            y=cur[1] if v[1]=="*" else int(v[1])/1000.0
            cur=(x,y)
        else:
            if "VIA" in tok[k].upper(): out.append(cur)
            k+=1
    return out
hit={}
for i,e in enumerate(ents):
    if "ROUTED" not in e: continue
    name=re.match(r"\s*-\s+(\S+)",e)
    if not name: continue
    for (x,y) in vias(re.split(r"\+\s+ROUTED",e,1)[1]):
        for p in pts:
            if abs(x-p[0])<0.3 and abs(y-p[1])<0.3: hit.setdefault(p,set()).add((i,name.group(1)))
bad=False
for p in pts:
    print("via",p,"->",sorted(n for _,n in hit.get(p,[])))
    if len(hit.get(p,[]))!=1: bad=True
if bad: sys.exit("each via must match exactly one net - not writing")
idx={i for s in hit.values() for i,_ in s}
for i in idx:
    parts=re.split(r"\+\s+ROUTED",ents[i],1)
    tail=re.split(r"(\+\s+(?:USE|SOURCE|WEIGHT|ORIGINAL|PROPERTY|FIXED|COVER|SHIELD))",parts[1],1)
    ents[i]=parts[0]+(" "+"".join(tail[1:]) if len(tail)>1 else "")
open(dst,"w").write(t[:m.start(1)]+";".join(ents)+t[m.end(1):])
print("ROUTED before/after:",t.count("+ ROUTED"),open(dst).read().count("+ ROUTED"))
