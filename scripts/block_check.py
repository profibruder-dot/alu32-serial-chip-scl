import pya
b = pya.Layout(); b.read(blk); bt = b.top_cell()
f = pya.Layout(); f.read(gds); fc = f.cell(cellname)
print("block file top:", bt.name, " dbu", b.dbu, "| final cell:", fc.name if fc else None, " dbu", f.dbu)
bad = 0
for li in b.layer_indexes():
    info = b.get_info(li)
    lf = f.find_layer(info.layer, info.datatype)
    Rb = pya.Region(bt.begin_shapes_rec(li))
    Rf = pya.Region(fc.begin_shapes_rec(lf)) if lf is not None else pya.Region()
    x = (Rb ^ Rf).count()
    bad += x
    if not Rb.is_empty() or not Rf.is_empty():
        print("  layer %d/%d: block %d polygons, in final %d, differing %d" % (info.layer, info.datatype, Rb.merged().count(), Rf.merged().count(), x))
print("TOTAL differing polygons:", bad, "(0 = geometry identical)")
