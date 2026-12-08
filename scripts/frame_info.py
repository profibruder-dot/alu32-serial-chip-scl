import pya
for fn in ["frame3mmx3mm.gds","frame4mmx4mm.gds"]:
    ly=pya.Layout(); ly.read(fn); top=ly.top_cell()
    print("FILE",fn,"top",top.name,"bbox um",top.dbbox().to_s())
    for i in top.each_inst():
        t=i.trans
        print("  %-10s (%.1f,%.1f) r%d %s"%(ly.cell(i.cell_index).name,t.disp.x*ly.dbu,t.disp.y*ly.dbu,t.rot*90,"M" if t.is_mirror() else ""))
