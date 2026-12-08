import re,glob
d=sorted(glob.glob("../../runs/*/results/routing/alu32_scl_rt.def"))[-1]
print("DEF",d)
comp=[]
for l in open(d):
    m=re.match(r"\s*- (\S+) (\S+) .*?\( (-?\d+) (-?\d+) \) (\w+)",l)
    if m: comp.append((m.group(1),m.group(2),int(m.group(3)),int(m.group(4)),m.group(5)))
for (x0,y) in [(1407900,2002650),(315900,1444950),(292500,735150)]:
    print("row y",y)
    for n,c,x,yy,o in sorted(comp,key=lambda t:t[2]):
        if yy==y and x0-20000<=x<=x0+60000: print("  ",x,c,n,o)
