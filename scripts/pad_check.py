import pya
d=0.001
f=pya.Layout(); f.read("frame4mmx4mm.gds"); ft=f.top_cell()
print("== frame top-level shapes (layer,dtype,count,bbox)")
for li in f.layer_indexes():
    s=ft.shapes(li)
    if s.size(): i=f.get_info(li); print(" ",i.layer,i.datatype,s.size(),s.bbox().to_s())
m2=pya.Region(ft.begin_shapes_rec(f.layer(10,0)))
print("== pad pin boxes (um) and metal2 overlap")
for i in ft.each_inst():
    n=f.cell(i.cell_index).name
    if n=="SPAD00": pin=(142.8,0,170.9,123.0)
    elif n=="ASPAD00": pin=(176.4,0,184.7,196.6)
    else: continue
    b=pya.Box(*[round(v/d) for v in pin]).transformed(i.trans)
    fr=(m2&pya.Region(b)).area()/b.area()
    print(" %-8s at (%.1f,%.1f) box %s overlap %.2f"%(n,i.trans.disp.x*d,i.trans.disp.y*d,b.to_s(),fr))
c=pya.Layout(); c.read("alu32_serial_top_bfix.gds"); ct=c.top_cell()
print("== core",ct.name,"bbox um",ct.dbbox().to_s())
for l in [(8,7),(10,7)]:
    for s in ct.shapes(c.layer(*l)).each():
        if s.is_text(): print(" label",l,s.text_string,s.text_trans.disp.to_s())


exit

^T
exit

