import pya
d = 0.001
f = pya.Layout()
f.read("frame4mmx4mm.gds")
ft = f.top_cell()
print("== instance count by cell")
cnt = {}
for inst in ft.each_inst():
    n = f.cell(inst.cell_index).name
    cnt[n] = cnt.get(n, 0) + 1
for n in sorted(cnt):
    print("  ", n, cnt[n])
print("== non-SPAD/ASPAD instances: cell (x,y) rot mirror bbox um")
for inst in ft.each_inst():
    n = f.cell(inst.cell_index).name
    if n in ("SPAD00", "ASPAD00"):
        continue
    t = inst.trans
    print("  %-8s (%.1f,%.1f) rot=%d mirror=%s bbox=%s" % (n, t.disp.x * d, t.disp.y * d, t.angle, t.is_mirror(), inst.dbbox().to_s()))
def win(name, x1, y1, x2, y2):
    w = pya.Region(pya.Box(round(x1 / d), round(y1 / d), round(x2 / d), round(y2 / d)))
    print("== %s window (%g,%g)-(%g,%g): merged shapes" % (name, x1, y1, x2, y2))
    for ln, lt in [(8, 0), (10, 0)]:
        r = (pya.Region(ft.begin_shapes_rec(f.layer(ln, lt))) & w).merged()
        for p in r.each():
            print("   layer", ln, "bbox", p.bbox().to_s())
win("bottom SPAD00 x0=701", 701, 150, 900, 305)
win("bottom ASPAD00 x0=2100.9", 2100.9, 100, 2300, 305)
print("== frame labels 10/7 and 8/7: text at (x,y) um")
for l in [(10, 7), (8, 7)]:
    for s in ft.shapes(f.layer(*l)).each():
        if s.is_text():
            print("  ", l, s.text_string, "(%.1f,%.1f)" % (s.text_trans.disp.x * d, s.text_trans.disp.y * d))
