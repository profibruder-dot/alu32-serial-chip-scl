import pya
d = 0.001
def s(b): return "(%.3f,%.3f;%.3f,%.3f)" % (b.left*d, b.bottom*d, b.right*d, b.top*d)
f = pya.Layout(); f.read(frame); ft = f.top_cell()
print("== frame top-level labels")
n = 0
for li in f.layer_indexes():
    for sh in ft.shapes(li).each():
        if sh.is_text() and n < 70:
            print("  ", f.get_info(li), sh.text.string, "%.3f,%.3f" % (sh.text.x*d, sh.text.y*d)); n += 1
print("   labels listed:", n)
c = pya.Layout(); c.read(core); ct = c.top_cell()
M1, M2, PO, CO = c.layer(8, 0), c.layer(10, 0), c.layer(4, 0), c.layer(7, 0)
def flat(l):
    out = []; it = ct.begin_shapes_rec(l)
    while not it.at_end():
        sh = it.shape()
        if not sh.is_text(): out.append(sh.bbox().transformed(it.trans()))
        it.next()
    return out
m2 = flat(M2); m1 = flat(M1)
print("== core M2 shapes containing the VDD / GROUND labels")
for li in c.layer_indexes():
    for sh in ct.shapes(li).each():
        if sh.is_text() and sh.text.string in ("VDD", "GROUND"):
            p = pya.Point(sh.text.x, sh.text.y)
            print("  ", sh.text.string, [s(b) for b in m2 if b.contains(p)][:4])
print("== core M2 shapes taller than 500 um")
for b in m2:
    if b.height()*d > 500: print("  ", s(b))
print("== core M1 bars (height > 20 um, width > 1000 um)")
for b in m1:
    if b.height()*d > 20 and b.width()*d > 1000: print("  ", s(b))
W = ct.dbbox().right; H = ct.dbbox().top
for nm, l in (("poly", PO), ("contact", CO)):
    R = pya.Region(ct.begin_shapes_rec(l))
    left = R & pya.Region(pya.Box(0, 0, 100000, int(H/d)))
    right = R & pya.Region(pya.Box(int((W-100)/d), 0, int(W/d), int(H/d)))
    print("== %s shapes in the left 100 um: %d, right 100 um: %d" % (nm, left.count(), right.count()))
