import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
for (x,y) in [(910.65,440.3),(434.85,699.3),(898.95,847.3),(614.25,1302.4)]:
    print("VIA at",x,y)
    box=pya.Box(int((x-4)*1000),int((y-4)*1000),int((x+4)*1000),int((y+4)*1000))
    for name,a,b in [("M1",8,0),("M2",10,0),("POLY",4,0),("VIA",9,0)]:
        r=top.begin_shapes_rec_touching(ly.layer(a,b),box)
        out=[]
        while not r.at_end():
            bb=r.shape().bbox().transformed(r.trans())
            out.append(ly.cell(r.cell_index()).name+" "+s(bb))
            r.next()
        print("  ",name,sorted(set(out))[:10])
