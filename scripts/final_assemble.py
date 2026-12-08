import os
import pya as db
L = db.Layout(); L.read(os.environ["CHIP"])
top = L.top_cell()
print("TOPCELLS:", [c.name for c in L.top_cells()], "bbox:", top.dbbox())
num = os.environ.get("NUM")
if num:
    B = db.Layout(); B.read(os.environ["BLK"])
    bb = B.cell(num).dbbox(); w, h = bb.width(), bb.height()
    d = L.dbu
    Wd, Hd = top.dbbox().width(), top.dbbox().height()
    R = db.Region()
    for i in L.layer_indexes():
        if L.get_info(i).layer != 28: R += db.Region(top.begin_shapes_rec(i))
    R.merge()
    found = None
    die = db.Region(db.Box(int(20/d), int(20/d), int((Wd-20)/d), int((Hd-20)/d)))
    for m in (50.0, 30.0, 15.0):
        free = die - R.sized(int(m/d))
        for rot in (0, 1):
            bw, bh = (w, h) if rot == 0 else (h, w)
            hx, hy = int(bw/d/2) + 1, int(bh/d/2) + 1
            er = free.sized(-hx, -hy, 2)
            if not er.is_empty():
                c = max(er.each(), key=lambda p: p.area()).bbox().center()
                x = round((c.x * d - bw/2) / 5) * 5.0
                y = round((c.y * d - bh/2) / 5) * 5.0
                box = db.Box(int((x-m)/d), int((y-m)/d), int((x+bw+m)/d), int((y+bh+m)/d))
                if (R & db.Region(box)).is_empty():
                    found = (x, y, rot, m); break
        if found: break
    if not found:
        print("NO EMPTY SPOT FOUND anywhere on the die")
    else:
        x, y, rot, m = found
        print("block at (%g, %g) um, rotation %d*90, clear of everything by %g um" % (x, y, rot, m))
        blk = L.create_cell(num + "_idblk")
        blk.copy_tree(B.cell(num))
        disp = db.Point(int(round(x/d)) + (int(round(h/d)) if rot else 0), int(round(y/d)))
        top.insert(db.CellInstArray(blk.cell_index(), db.Trans(rot, False, disp.x, disp.y)))
        top.name = num
        print("final top cell:", top.name, top.dbbox())
        L.write(os.environ["OUT"]); print("wrote", os.environ["OUT"])
