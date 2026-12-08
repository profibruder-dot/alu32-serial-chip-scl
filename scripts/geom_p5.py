import pya
ly=pya.Layout(); ly.read("5_klayout/lvs_drc/pass5_bfix.gds")
top=ly.top_cell()
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
for x,y in [(1043.25,597.6),(1043.25,496.0)]:
    print("VIA",x,y)
    box=pya.Box(int((x-4)*1000),int((y-9)*1000),int((x+4)*1000),int((y+4)*1000))
    for ln,a,b in [("POLY",4,0),("M1",8,0),("VIA",9,0),("M2",10,0)]:
        out=set()
        r=top.begin_shapes_rec_touching(ly.layer(a,b),box)
        while not r.at_end():
            out.add(ly.cell(r.cell_index()).name+" "+s(r.shape().bbox().transformed(r.trans())))
            r.next()
        print("  ",ln,sorted(out)[:14])
