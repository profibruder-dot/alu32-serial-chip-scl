import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
vc=ly.cell("VIA_M2_M1"); l9=ly.layer(9,0)
rv=pya.Region()
for inst in top.each_inst():
    if inst.cell_index==vc.cell_index():
        for s in vc.shapes(l9).each():
            rv.insert(s.bbox().transformed(inst.trans))
poly=pya.Region(top.begin_shapes_rec(ly.layer(4,0))).merged()
con=pya.Region(top.begin_shapes_rec(ly.layer(7,0))).merged()
over=rv.overlapping(poly)
near=rv.interacting(poly.sized(999))
nc=rv.interacting(con.sized(1199))
print("router via cuts:",rv.count())
print("overlapping poly:",over.count()," within 1.0um of poly (incl. overlap):",near.count()," within 1.2um of contact:",nc.count())
cells=[(ly.cell(i.cell_index).name,i.bbox(),i.trans) for i in top.each_inst()
       if ly.cell(i.cell_index).name!="VIA_M2_M1" and not ly.cell(i.cell_index).name.startswith("FILLER")]
def where(b):
    c=b.center(); out=[]
    for n,bb,t in cells:
        if bb.contains(c): out.append("%s rel(%.2f,%.2f)"%(n,(c.x-t.disp.x)/1000.0,(c.y-t.disp.y)/1000.0))
    return out
print("== offending vias (O = on poly, N = near poly)")
for v in near.each():
    b=v.bbox(); pv=pya.Region(b)
    tag="O" if not (pv&poly).is_empty() else "N"
    print(tag,"%.3f,%.3f"%(b.center().x/1000.0,b.center().y/1000.0),where(b))
print("== vias near contacts")
for v in nc.each():
    b=v.bbox(); print("C","%.3f,%.3f"%(b.center().x/1000.0,b.center().y/1000.0),where(b))
