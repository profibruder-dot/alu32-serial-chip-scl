import pya
R="/home/echiphub/my_dtech_cp8d/Open_Source_SCL_0.8micron_PDK_digital/open_source_scl_cp8d/open_pdks/scl_cp8d/libs.ref/digital_cp8d/gds/pads_cp8d.gds"
F="/opt/pdks/SCL_0.8_µm_PDK/SCL_CP8D_PDK_v1/PadFrame_cp8d/Padframe_database/pad_frame_gds/frame3mmx3mm.gds"
ly=pya.Layout(); ly.read(F)
top=ly.top_cell()
print("== frame top-level shapes per layer")
for li in ly.layer_indexes():
    r=pya.Region(top.shapes(li)).merged()
    if r.count():
        print(ly.get_info(li),"polys",r.count(),"bbox",r.bbox())
        for i,p in enumerate(r.each()):
            if i<8: print("   ",p.bbox())
ly2=pya.Layout(); ly2.read(R)
for name in ["OTPD02","SPAD00","ASPAD00","PVDD01","PVSS01"]:
    c=ly2.cell(name)
    if c is None:
        print("MISSING",name); continue
    print("== CELL",name,"bbox",c.bbox(),"dbu",ly2.dbu)
    for li in ly2.layer_indexes():
        it=c.begin_shapes_rec(li)
        while not it.at_end():
            s=it.shape()
            if s.is_text():
                print("  TEXT",ly2.get_info(li),s.text.string,it.trans().trans(pya.Point(s.text.x,s.text.y)))
            it.next()
        info=ly2.get_info(li)
        if info.layer in (8,9,10):
            r=pya.Region(c.begin_shapes_rec(li)).merged()
            print("  LAYER",info,"polys",r.count(),"bbox",r.bbox())
