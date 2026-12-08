import pya
P={"C1":(13.6,16.3,15.6,17.35),"C2":(15.6,20.7,17.6,21.85)}
keys={"C1":["C1"],"C2":["C2"],"C12":["C1","C2"]}.get(cand.split("_")[0],[])
rev=cand.endswith("_rev")
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
T=ly.create_cell("T")
for n,x in (("NND200",0),("INVR00",15.6)):
    T.insert(pya.CellInstArray(ly.cell(n).cell_index(),pya.Trans(int(round(x*1000)),0)))
T.flatten(-1,True)
l6=ly.layer(6,0); l5=ly.layer(5,0)
for k in keys:
    a,b,c,d=P[k]; box=pya.Box(round(a*1000),round(b*1000),round(c*1000),round(d*1000))
    T.shapes(l6).insert(box)
    if rev:
        r=pya.Region(T.shapes(l5))-pya.Region(box)
        T.shapes(l5).clear(); T.shapes(l5).insert(r)
ly.write(out)
