import re,sys,os
t=open(sys.argv[1]).read()
for c in ["SPAD00","ASPAD00","OTPD02","IPPU00","IPPD00","PVDD01","PVSS01"]:
    m=re.search(r"MACRO %s\b.*?END %s\b"%(c,c),t,re.S)
    if not m: print("==",c,"not found"); continue
    b=m.group(0)
    print("==",c,re.search(r"SIZE[^;]*",b).group(0))
    for p in re.finditer(r"PIN (\S+)(.*?)END \1",b,re.S):
        d=re.search(r"DIRECTION (\w+)",p.group(2))
        by={}
        cur=None
        for l in p.group(2).split("\n"):
            l=l.strip()
            if l.startswith("LAYER"): cur=l.split()[1]
            elif l.startswith("RECT"):
                v=list(map(float,l.replace(";","").split()[1:5]))
                o=by.setdefault(cur,[1e9,1e9,-1e9,-1e9])
                o[0]=min(o[0],v[0]);o[1]=min(o[1],v[1]);o[2]=max(o[2],v[2]);o[3]=max(o[3],v[3])
        print("  PIN",p.group(1),d.group(1) if d else "",{k:[round(x,1) for x in v] for k,v in by.items()})
