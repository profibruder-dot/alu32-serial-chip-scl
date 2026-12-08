import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
def reg(c,a,b): return pya.Region(c.begin_shapes_rec(ly.layer(a,b))).merged()
print("== legal via-centre windows per pin (cell coords, dbu=0.001um)")
for n in ["NND200","AND200","NOR300","OR2100"]:
    c=ly.cell(n); poly=reg(c,4,0); con=reg(c,7,0); m1=reg(c,8,0); m2=reg(c,10,0)
    legal=(m1.sized(-1250)&m2.sized(-1250))-poly.sized(1750)-con.sized(1950)
    print("CELL",n,"bbox",c.bbox())
    for s in c.shapes(ly.layer(10,7)).each():
        if not s.is_text(): continue
        p=pya.Point(s.text.x,s.text.y)
        pm=[q.bbox() for q in m2.each() if q.bbox().contains(p)]
        w=pya.Region(pya.Box(p.x-4000,p.y-4000,p.x+4000,p.y+4000))
        lw=[q.bbox() for q in (legal&w).each()]
        print("  PIN",s.text.string,"label",p,"m2",pm,"legal",lw)
print("== NND200 + INVR00 (dx 15.6) overlap by layer, um2")
A=ly.cell("NND200"); B=ly.cell("INVR00")
for (a,b) in [(1,0),(2,0),(4,0),(6,0),(8,0),(10,0)]:
    print("  layer",a,b,(reg(A,a,b)&reg(B,a,b).moved(15600,0)).area()/1e6)
bor=(reg(A,6,0)|reg(B,6,0).moved(15600,0)).merged()
win=pya.Region(pya.Box(12000,14000,20000,24000))
for p in bor.interacting(win).each():
    print("  BORON poly",p.num_points(),p.bbox(),[str(q) for q in p.each_point_hull()][:14])
