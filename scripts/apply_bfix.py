import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
nnd=ly.cell("NND200").cell_index(); inv=ly.cell("INVR00").cell_index()
invs=set()
for i in top.each_inst():
    if i.cell_index==inv:
        t=i.trans; invs.add((t.disp.x,t.disp.y,t.rot,t.is_mirror()))
patch=pya.Box(13600,16300,15600,17350)     # NND200 cell coordinates (nm)
l6=ly.layer(6,0); l5=ly.layer(5,0)         # Boron, Boron_rev: must stay identical (rule 5.1.1)
n=0
for i in top.each_inst():
    if i.cell_index!=nnd: continue
    t=i.trans
    if t.rot!=0 or t.is_mirror():
        print("SKIP non-r0 NND200 at",t.disp); continue
    if (t.disp.x+15600,t.disp.y,0,False) in invs:
        b=patch.transformed(t)
        top.shapes(l6).insert(b); top.shapes(l5).insert(b); n+=1
        print("patched NND200 at %.3f,%.3f"%(t.disp.x/1000.0,t.disp.y/1000.0))
print("patched",n)
ly.write("alu32_serial_top_bfix.gds")
