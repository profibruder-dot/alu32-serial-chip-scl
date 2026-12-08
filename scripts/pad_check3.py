import pya
import os
d = 0.001
f = pya.Layout()
f.read("frame4mmx4mm.gds")
ft = f.top_cell()
c = pya.Layout()
c.read("alu32_serial_top_bfix.gds")
ct = c.top_cell()

def show(tag, lay, cell, x1, y1, x2, y2):
    print("== %s window (%g,%g)-(%g,%g) um" % (tag, x1, y1, x2, y2))
    w = pya.Region(pya.Box(round(x1 / d), round(y1 / d), round(x2 / d), round(y2 / d)))
    for ln in (8, 10):
        r = (pya.Region(cell.begin_shapes_rec(lay.layer(ln, 0))) & w).merged()
        for p in r.each():
            b = p.bbox()
            print("   L%d %.2f,%.2f ; %.2f,%.2f" % (ln, b.left * d, b.bottom * d, b.right * d, b.top * d))

print("== frame top-level metal1 shapes")
for s in ft.shapes(f.layer(8, 0)).each():
    if s.is_polygon():
        print("   poly bbox", s.dbbox().to_s(), "hull pts", s.polygon.num_points_hull(), "holes", s.polygon.holes())
    else:
        print("   other bbox", s.dbbox().to_s())
show("left PVDD01", f, ft, 200, 1400, 304.9, 1551.2)
show("left PVSS01", f, ft, 200, 2450, 304.9, 2601.2)
show("bottom PVSS01", f, ft, 1400, 200, 1551.2, 304.9)
show("bottom PVDD01", f, ft, 2450, 200, 2601.2, 304.9)
print("== core long metal2 straps (um, core coords)")
r = pya.Region(ct.begin_shapes_rec(c.layer(10, 0))).merged()
k = 0
for p in r.each():
    b = p.bbox()
    w = b.width() * d
    h = b.height() * d
    if (h > 300 and w < 60) or (w > 300 and h < 60):
        k += 1
        if k <= 40:
            print("   %.2f,%.2f ; %.2f,%.2f" % (b.left * d, b.bottom * d, b.right * d, b.top * d))
print("   total long straps:", k)
g = os.environ.get("GDS")
print("== OTPD02 source:", g)
if g:
    o = pya.Layout()
    o.read(g)
    cell = o.cell("OTPD02")
    if cell is None:
        print("   OTPD02 not found; top cells:", [t.name for t in o.each_top_cell()][:8])
    else:
        print("   bbox um", cell.dbbox().to_s(), "dbu", o.dbu)
        for l in [(8, 7), (10, 7)]:
            for s in cell.shapes(o.layer(*l)).each():
                if s.is_text():
                    print("   label", l, s.text_string, "(%.2f,%.2f)" % (s.text_trans.disp.x * o.dbu, s.text_trans.disp.y * o.dbu))
        show("OTPD02 core-side zone", o, cell, 100, 0, 230, 210)
