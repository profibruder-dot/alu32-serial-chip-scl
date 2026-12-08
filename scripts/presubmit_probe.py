import pya
d = 0.001
def s(b): return "(%.3f,%.3f;%.3f,%.3f)" % (b.left*d, b.bottom*d, b.right*d, b.top*d)
ly = pya.Layout(); ly.read(gds); top = ly.top_cell()
print("== chip file:", gds)
print("dbu:", ly.dbu, " top cells:", [c.name for c in ly.top_cells()], " total cells:", ly.cells())
print("top bbox um:", top.dbbox().to_s())
print("== off-grid vertices (not a multiple of 0.005 um) per layer")
tot = 0
for li in ly.layer_indexes():
    info = ly.get_info(li)
    bad = []; n = 0
    for p in pya.Region(top.begin_shapes_rec(li)).each():
        for pt in p.each_point_hull():
            n += 1
            if pt.x % 5 or pt.y % 5:
                bad.append("(%.3f,%.3f)" % (pt.x*d, pt.y*d))
    tot += len(bad)
    if n: print("  layer %d/%d: vertices %d, off-grid %d %s" % (info.layer, info.datatype, n, len(bad), bad[:3]))
print("total off-grid vertices:", tot)
if blk:
    b = pya.Layout(); b.read(blk)
    print("== silicon-number block:", blk)
    print("dbu:", b.dbu, " top cells:", [c.name for c in b.top_cells()], " cells:", b.cells())
    for c in b.top_cells():
        print("  ", c.name, "bbox um:", c.dbbox().to_s())
    print("layers used:", sorted(set("%d/%d" % (b.get_info(i).layer, b.get_info(i).datatype) for i in b.layer_indexes())))
    clash = [c.name for c in b.each_cell() if ly.cell(c.name) is not None]
    print("cell names also present in the chip:", clash)
