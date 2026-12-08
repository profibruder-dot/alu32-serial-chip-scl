import pya
ly = pya.Layout(); ly.read(g)
top = ly.top_cell()
print("top:", top.name, " layers:", sorted(str(i) for i in ly.layer_infos()))
l999 = ly.find_layer(999, 0)
if l999 is None:
    print("layer 999/0 (deck's DRC-ignore layer): not present")
else:
    r = pya.Region(top.begin_shapes_rec(l999))
    print("layer 999/0 shapes:", r.count(), "bbox", r.bbox())
def reg(a, b):
    li = ly.find_layer(a, b)
    return pya.Region(top.begin_shapes_rec(li)).merged() if li is not None else pya.Region()
via = reg(9, 0); poly = reg(4, 0); con = reg(7, 0)
print("via shapes:", via.count(), " poly:", poly.count(), " contact:", con.count())
over = via.overlapping(poly)
near = via.interacting(poly.sized(999))
nc = via.interacting(con.sized(1199))
print("vias overlapping poly:", over.count(), " within 1.0um of poly:", near.count(), " within 1.2um of contact:", nc.count())
insts = [(ly.cell(i.cell_index).name, i.bbox()) for i in top.each_inst()]
def where(v):
    c = v.bbox().center()
    for n, b in insts:
        if b.contains(c): return n
    return top.name + " (own shapes)"
from collections import Counter
for lab, rr in (("near/over poly", near), ("near contact", nc)):
    cnt = Counter(where(v) for v in rr.each())
    print(lab, "by top-level cell:", dict(cnt))
cl = pya.Layout(); cl.read(core)
ct = cl.top_cell(); cc = ly.cell(ct.name)
if cc is None:
    print("core cell", ct.name, "not found in chip gds")
else:
    bad = 0; n = 0
    for info in cl.layer_infos():
        a = cl.find_layer(info); b = ly.find_layer(info)
        ra = pya.Region(ct.begin_shapes_rec(a)).merged()
        rb = pya.Region(cc.begin_shapes_rec(b)).merged() if b is not None else pya.Region()
        n += 1
        x = (ra ^ rb)
        if not x.is_empty():
            bad += 1; print("  core differs on layer", info, "xor area um2", x.area()/1e6)
    print("core cell vs final core: layers compared", n, " layers differing", bad)
