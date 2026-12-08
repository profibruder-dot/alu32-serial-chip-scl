import pya
ly = pya.Layout(); ly.read(src)
top = ly.top_cell()
vc = ly.cell("VIA_M2_M1")
x = float(x); y = float(y); dy = float(dy)
moved = 0
for inst in top.each_inst():
    if inst.cell_index != vc.cell_index():
        continue
    c = inst.bbox().center()
    if abs(c.x/1000.0 - x) < 0.02 and abs(c.y/1000.0 - y) < 0.02:
        inst.transform(pya.Trans(0, int(round(dy*1000))))
        moved += 1
        print("moved VIA_M2_M1 at (%.3f,%.3f) by dy=%.3f um" % (x, y, dy))
print("vias moved:", moved)
ly.write(dst)
