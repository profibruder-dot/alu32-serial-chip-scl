import pya
ly=pya.Layout(); ly.read(g)
top=ly.top_cell()
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
for name,x,y in [("BADVIA",750.75,496.0),("DFCL11_stub",965.6,1150.4),("M2sp_2159",2159.4,996.0)]:
    print(name,x,y)
    box=pya.Box(int((x-4)*1000),int((y-4)*1000),int((x+4)*1000),int((y+4)*1000))
    for ln,a,b in [("POLY",4,0),("CONTACT",7,0),("M1",8,0),("VIA",9,0),("M2",10,0)]:
        out=set()
        r=top.begin_shapes_rec_touching(ly.layer(a,b),box)
        while not r.at_end():
            out.add(ly.cell(r.cell_index()).name+" "+s(r.shape().bbox().transformed(r.trans())))
            r.next()
        print("  ",ln,sorted(out)[:12])
