import re,sys,collections
src,dst=sys.argv[1],sys.argv[2]
pts=[(2396.55,2366.90),(2642.25,2216.30),(1979.25,2823.10)]
t=open(src,errors="ignore").read()
m=re.search(r"(?m)^NETS\s+\d+\s*;(.*?)^END NETS",t,re.S)
ents=m.group(1).split(";")
LAYERS={"metal1","metal2"}
def vias(route):
    tok=route.replace("("," ( ").replace(")"," ) ").split()
    cur=(0.0,0.0); out=[]; k=0
    while k<len(tok):
        if tok[k]=="(":
            j=tok.index(")",k); v=tok[k+1:j]; k=j+1
            if len(v)>=2:
                x=cur[0] if v[0]=="*" else int(v[0])/1000.0
                y=cur[1] if v[1]=="*" else int(v[1])/1000.0
                cur=(x,y)
            nxt=tok[k] if k<len(tok) else ""
            if nxt and nxt not in LAYERS and nxt not in ("NEW","(",")","RECT","MASK") and not nxt.startswith("+") and not re.match(r"^[\d*-]",nxt):
                out.append((cur,nxt))
        else:
            k+=1
    return out
hit={}; seen=collections.Counter(); allv=[]
for i,e in enumerate(ents):
    if "ROUTED" not in e: continue
    nm=re.match(r"\s*-\s+(\S+)",e)
    if not nm: continue
    for (c,vn) in vias(re.split(r"\+\s+ROUTED",e,1)[1]):
        seen[vn]+=1; allv.append((c,vn,nm.group(1),i))
        for p in pts:
            if abs(c[0]-p[0])<0.3 and abs(c[1]-p[1])<0.3: hit.setdefault(p,set()).add((i,nm.group(1),vn))
print("via names in DEF:",dict(seen.most_common(6)))
bad=False
for p in pts:
    print("via",p,"->",sorted((n,v) for _,n,v in hit.get(p,[])))
    if len(hit.get(p,[]))!=1:
        bad=True
        near=sorted(allv,key=lambda a:(a[0][0]-p[0])**2+(a[0][1]-p[1])**2)[:3]
        print("   nearest vias:",[(a[0],a[1],a[2]) for a in near])
if bad: sys.exit("each via must match exactly one net - not writing")
for i in {i for s in hit.values() for i,_,_ in s}:
    parts=re.split(r"\+\s+ROUTED",ents[i],1)
    tail=re.split(r"(\+\s+(?:USE|SOURCE|WEIGHT|ORIGINAL|PROPERTY|FIXED|COVER|SHIELD))",parts[1],1)
    ents[i]=parts[0]+(" "+"".join(tail[1:]) if len(tail)>1 else "")
open(dst,"w").write(t[:m.start(1)]+";".join(ents)+t[m.end(1):])
print("ROUTED before/after:",t.count("+ ROUTED"),open(dst).read().count("+ ROUTED"))
