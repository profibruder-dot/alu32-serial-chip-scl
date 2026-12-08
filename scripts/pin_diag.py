import pya
d = 0.001
def U(v): return int(round(v / d))
def s(b): return "(%.3f,%.3f;%.3f,%.3f)" % (b.left*d, b.bottom*d, b.right*d, b.top*d)
ly = pya.Layout(); ly.read(gds)
M2 = ly.layer(10, 0)
for n in ("SPAD00", "OTPD02", "ASPAD00"):
    c = ly.cell(n)
    if c is None: print("CELL", n, "missing"); continue
    r = pya.Region(c.begin_shapes_rec(M2)).merged()
    print("CELL", n, "bbox", s(c.bbox()), "M2 polygons:", [s(p.bbox()) for p in r.each()])
chip = ly.cell("alu32_chip")
wins = {"PAD1 (501.9,250)": (501.9, 250), "PAD2 (857.8,250)": (857.8, 250), "PAD4 (1557.8,250)": (1557.8, 250),
        "PAD24 (250,507.8)": (250, 507.8), "PAD23 (250,881.5)": (250, 881.5)}
for k, (x, y) in wins.items():
    print("==", k, "M2 shapes within 60 um")
    it = chip.begin_shapes_rec_touching(M2, pya.Box(U(x-60), U(y-60), U(x+60), U(y+60)))
    n = 0
    while not it.at_end() and n < 12:
        print("  ", it.cell().name, s(it.shape().bbox().transformed(it.trans()))); it.next(); n += 1
