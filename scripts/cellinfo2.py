import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
def reg(c,a,b): return pya.Region(c.begin_shapes_rec(ly.layer(a,b))).merged()
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
for n in ["NND200","AND200","NOR300","OR2100"]:
    c=ly.cell(n)
    poly=reg(c,4,0); con=reg(c,7,0); m2=reg(c,10,0)
    keep=poly.sized(1750)+con.sized(1950)
    print("CELL",n,"bbox",s(c.bbox()))
    print("  poly:",[s(p.bbox()) for p in poly.each()])
    for sh in c.shapes(ly.layer(10,7)).each():
        if not sh.is_text(): continue
        p=pya.Point(sh.text.x,sh.text.y)
        for q in m2.each():
            if not q.bbox().contains(p): continue
            qr=pya.Region(q)
            strict=qr.sized(-750)-keep
            relax=qr-keep
            print("  PIN",sh.text.string,"M2",s(q.bbox()))
            print("     strict centres:",[s(x.bbox()) for x in strict.each()])
            print("     relaxed centres:",[s(x.bbox()) for x in relax.each()])
top=ly.top_cell()
print("== router and cell M2 near the Metal2 items")
for name,x,y in [("item15",1837.3,900.5),("item16",1377.0,339.0),("item17",965.6,1150.4)]:
    box=pya.Box(int((x-6)*1000),int((y-6)*1000),int((x+6)*1000),int((y+6)*1000))
    print(name)
    for sh in top.shapes(ly.layer(10,0)).each():
        if sh.bbox().touches(box): print("   TOP M2",s(sh.bbox()))
    r=top.begin_shapes_rec_touching(ly.layer(10,0),box)
    while not r.at_end():
        if r.cell_index()!=top.cell_index():
            print("   ",ly.cell(r.cell_index()).name,"M2",s(r.shape().bbox().transformed(r.trans())))
        r.next()
