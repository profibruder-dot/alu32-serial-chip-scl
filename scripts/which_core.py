import pya, glob, os
chip_path = globals().get("chip")
pattern = globals().get("cands")
ly = pya.Layout(); ly.read(chip_path)
top = ly.top_cell()
print("chip top cell:", top.name)
best = None
for c in ly.each_cell():
    n = 0
    for inst in c.each_inst():
        if ly.cell(inst.cell_index).name == "DFCL11":
            n += 1
    if n and (best is None or n > best[0]):
        best = (n, c.cell_index())
if best is None:
    raise SystemExit("no cell with DFCL11 flip-flops found in the chip")
core = ly.cell(best[1])
print("core cell found in the chip:", core.name, "with", best[0], "DFCL11 flip-flops")
LAYERS = [(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),(9,0),(10,0)]
def regions(layout, cell):
    out = {}
    for l, d in LAYERS:
        out[(l, d)] = pya.Region(cell.begin_shapes_rec(layout.layer(l, d))).merged()
    return out
ref = regions(ly, core)
rows = []
files = []
for p in pattern.split(","):
    files += glob.glob(p)
for f in sorted(set(files)):
    l2 = pya.Layout(); l2.read(f)
    t2 = l2.top_cell()
    r2 = regions(l2, t2)
    tot = 0.0; bad = []
    for k in LAYERS:
        x = (ref[k] ^ r2[k])
        a = x.area() / 1e6
        if a > 0:
            bad.append("%d/%d:%.1f" % (k[0], k[1], a))
        tot += a
    rows.append((tot, os.path.basename(f), " ".join(bad)))
rows.sort()
print("\nXOR area vs chip core (um^2), best match first:")
for tot, name, bad in rows:
    print("%12.2f  %-40s %s" % (tot, name, bad))
