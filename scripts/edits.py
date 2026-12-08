import pya
def load(path):
    l=pya.Layout(); l.read(path); return l, l.top_cell()
la,ca=load("pass7_bfix.gds"); lb,cb=load("alu32_serial_top_final.gds")
names={(5,0):"Boron_rev",(6,0):"Boron",(8,0):"Metal1",(9,0):"Via",(10,0):"Metal2"}
for (l,d),n in names.items():
    ra=pya.Region(ca.begin_shapes_rec(la.layer(l,d))).merged()
    rb=pya.Region(cb.begin_shapes_rec(lb.layer(l,d))).merged()
    for tag,reg in (("removed (only in pass7)",ra-rb),("added (only in final)",rb-ra)):
        for p in reg.each():
            b=p.bbox()
            print("%-9s %-24s (%.2f,%.2f)-(%.2f,%.2f) um  area %.2f"%(n,tag,b.left/1000,b.bottom/1000,b.right/1000,b.top/1000,p.area()/1e6))
