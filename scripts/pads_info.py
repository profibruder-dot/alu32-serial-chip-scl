import pya
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
ly=pya.Layout(); ly.read(frame); top=ly.top_cell()
print("== FRAME ring polygons (M1 8/0, M2 10/0, boundary 28/0): bbox and holes")
for (a,b) in [(8,0),(10,0),(28,0)]:
    r=pya.Region(top.shapes(ly.layer(a,b))).merged()
    for p in r.each():
        hs=[]
        for h in range(p.holes()):
            hs.append(s(pya.Polygon(list(p.each_point_hole(h))).bbox()))
        print(" ",(a,b),"bbox",s(p.bbox()),"holes",hs[:4])
ly2=pya.Layout(); ly2.read(pads)
print("== pad cell shapes (cell coords)")
for n in ["SPAD00","OTPD02","PVDD01","PVSS01"]:
    c=ly2.cell(n)
    print("CELL",n,s(c.bbox()))
    for (a,b) in [(8,0),(10,0)]:
        r=pya.Region(c.begin_shapes_rec(ly2.layer(a,b))).merged()
        print("  ",(a,b),[s(p.bbox()) for p in r.each()][:8])
    for li in ly2.layer_indexes():
        it=c.begin_shapes_rec(li)
        while not it.at_end():
            sh=it.shape()
            if sh.is_text():
                p=it.trans().trans(pya.Point(sh.text.x,sh.text.y))
                print("   TEXT",ly2.get_info(li),sh.text.string,"%.3f,%.3f"%(p.x/1000.0,p.y/1000.0))
            it.next()
ly3=pya.Layout(); ly3.read(core); t3=ly3.top_cell()
print("== CORE",s(t3.bbox()))
for li in ly3.layer_indexes():
    for sh in t3.shapes(li).each():
        if sh.is_text():
            print("  TEXT",ly3.get_info(li),sh.text.string,"%.3f,%.3f"%(sh.text.x/1000.0,sh.text.y/1000.0))
print("== CORE big M1/M2 shapes (>50um)")
n=0
for (a,b) in [(8,0),(10,0)]:
    for sh in t3.shapes(ly3.layer(a,b)).each():
        bb=sh.bbox()
        if (bb.width()>50000 or bb.height()>50000) and n<60:
            print("  ",(a,b),s(bb)); n+=1
