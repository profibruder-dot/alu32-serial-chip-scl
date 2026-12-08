import pya
d = 0.001
def s(b): return "(%.3f,%.3f;%.3f,%.3f)" % (b.left*d, b.bottom*d, b.right*d, b.top*d)
ly = pya.Layout(); ly.read(gds); top = ly.top_cell()
print("== file:", gds)
print("dbu:", ly.dbu, " top cells:", [c.name for c in ly.top_cells()], " cells:", ly.cells())
print("top bbox um:", top.dbbox().to_s())
print("== instances directly under the top cell")
for i in top.each_inst():
    print("  ", ly.cell(i.cell_index).name, i.trans.to_s(), s(i.bbox()))
print("== shapes drawn directly in the top cell, per layer")
for li in ly.layer_indexes():
    n = top.shapes(li).size()
    if n:
        info = ly.get_info(li); print("   %d/%d: %d" % (info.layer, info.datatype, n))
CORE = pya.Box(343950, 363450, 2656050, 2636550)
print("== off-grid vertices (not a multiple of 0.005 um): inside the core window vs elsewhere")
tin = tout = 0
for li in ly.layer_indexes():
    info = ly.get_info(li); a = b = 0; smp = []
    for p in pya.Region(top.begin_shapes_rec(li)).each():
        for pt in p.each_point_hull():
            if pt.x % 5 or pt.y % 5:
                if CORE.contains(pt):
                    a += 1
                    if len(smp) < 3: smp.append("(%.3f,%.3f)" % (pt.x*d, pt.y*d))
                else: b += 1
    tin += a; tout += b
    if a or b: print("   %d/%d: inside core %d %s, elsewhere %d" % (info.layer, info.datatype, a, smp, b))
print("total off-grid: inside core", tin, " elsewhere", tout)
