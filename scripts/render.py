try:
    import pya
except ImportError:
    import klayout.db as db, klayout.lay as lay
    pya = type("P", (), {})()
    for n in ("Layout", "Box", "DBox", "RecursiveInstanceIterator"): setattr(pya, n, getattr(db, n))
    pya.LayoutView = lay.LayoutView
g = globals()
src = g["src"]; out = g["out"]
x1 = float(g.get("x1") or 0); y1 = float(g.get("y1") or 0)
x2 = float(g.get("x2") or 5000); y2 = float(g.get("y2") or 5000)
w = int(g.get("w") or 1600)
find = g.get("find")
if find:
    ly = pya.Layout(); ly.read(src); top = ly.top_cell(); d = ly.dbu
    idx = [c.cell_index() for c in ly.each_cell() if c.name.startswith(find)]
    it = pya.RecursiveInstanceIterator(ly, top); it.targets = idx
    bb = pya.Box()
    while not it.at_end():
        inst = it.current_inst_element().inst()
        bb += inst.cell.bbox().transformed(it.trans() * inst.cell_inst.trans)
        it.next()
    print("find", find, "bbox um:", bb.left * d, bb.bottom * d, bb.right * d, bb.top * d)
    mx = (bb.right - bb.left) * d * 0.15; my = (bb.top - bb.bottom) * d * 0.15
    x1, y1, x2, y2 = bb.left * d - mx, bb.bottom * d - my, bb.right * d + mx, bb.top * d + my
lv = pya.LayoutView()
lv.load_layout(src, True)
lv.max_hier()
lv.zoom_box(pya.DBox(x1, y1, x2, y2))
lv.save_image(out, w, int(w * (y2 - y1) / (x2 - x1)))
print("wrote", out)
