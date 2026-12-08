import pya
import os
d = 0.001
def U(v):
    return int(round(v / d))

FRAME = "frame4mmx4mm.gds"
CORE = "alu32_serial_top_bfix.gds"
PADS = os.environ["PADS_GDS"]
OUT = "alu32_chip_top.gds"
OX, OY = 844.0, 863.5          # core origin in the frame (um)

lay = pya.Layout()
lay.read(FRAME)
frame_top = lay.top_cell()
lay.read(CORE)
core = lay.cell("alu32_serial_top")
pl = pya.Layout()
pl.read(PADS)
src = pl.cell("OTPD02")
print("frame top:", frame_top.name, " core:", core.name, " OTPD02 in pads gds:", src is not None, " dbu pads/main:", pl.dbu, lay.dbu)
print("== debug: instances in frame top by cell name")
cnt = {}
for inst in frame_top.each_inst():
    n = lay.cell(inst.cell_index).name
    cnt[n] = cnt.get(n, 0) + 1
print("  ", cnt)
otpd = lay.create_cell("OTPD02")
otpd.copy_tree(src)
print("OTPD02 copied: bbox um", otpd.dbbox().to_s())

# swap ASPAD00 at (304.9,701.0) for OTPD02 (same placement)
swapped = 0
for inst in list(frame_top.each_inst()):
    t = inst.trans
    nm = lay.cell(inst.cell_index).name
    if nm.startswith("ASPAD00") and abs(t.disp.x * d - 304.9) < 0.05 and abs(t.disp.y * d - 701.0) < 0.05:
        print("  swapping", nm, "at", t.to_s())
        frame_top.erase(inst)
        frame_top.insert(pya.CellInstArray(otpd.cell_index(), t))
        swapped += 1
print("ASPAD00 -> OTPD02 swaps:", swapped)

top = lay.create_cell("alu32_chip")
top.insert(pya.CellInstArray(frame_top.cell_index(), pya.Trans(0, 0)))
ctrans = pya.Trans(U(OX), U(OY))
top.insert(pya.CellInstArray(core.cell_index(), ctrans))

L1 = lay.layer(8, 0)
LV = lay.layer(9, 0)
L2 = lay.layer(10, 0)
frame_m2 = pya.Region(frame_top.begin_shapes_rec(L2)).merged()
core_m2 = pya.Region(core.begin_shapes_rec(L2)).merged().transformed(ctrans)
core_m1 = pya.Region(core.begin_shapes_rec(L1)).merged().transformed(ctrans)

def rect(reg, x1, y1, x2, y2):
    reg.insert(pya.Box(U(x1), U(y1), U(x2), U(y2)))

def path(reg, w, pts):
    h = w / 2.0
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        rect(reg, min(xa, xb) - h, min(ya, yb) - h, max(xa, xb) + h, max(ya, yb) + h)

def vias(reg, cx, cy, n):
    off = [(i - (n - 1) / 2.0) * 3.0 for i in range(n)]
    for ox in off:
        for oy in off:
            rect(reg, cx + ox - 0.75, cy + oy - 0.75, cx + ox + 0.75, cy + oy + 0.75)

W = 2.5
sig = {}
# bottom-row signals: metal2 only
r = pya.Region(); path(r, W, [(OX + 157.95, OY + 1.5), (OX + 157.95, 560), (857.8, 560), (857.8, 299.9)]); sig["shift_en->PAD2"] = (r, "m2")
r = pya.Region(); path(r, W, [(OX + 181.35, OY + 1.5), (OX + 181.35, 640), (1907.8, 640), (1907.8, 299.9)]); sig["rst_n->PAD4"] = (r, "m2")
r = pya.Region(); path(r, W, [(OX + 1070.55, OY + 1.5), (OX + 1070.55, 720), (2957.8, 720), (2957.8, 299.9)]); sig["clk->PAD6"] = (r, "m2")
# left-edge signals: metal1 out of core, via, metal2 to pad
m1 = pya.Region(); vv = pya.Region(); m2 = pya.Region()
path(m1, W, [(OX + 0.85, OY + 136.9), (760, OY + 136.9)]); vias(vv, 760, OY + 136.9, 1)
path(m2, W, [(760, OY + 136.9), (760, 507.8), (300, 507.8)])
sig["sdi->PAD32"] = (m1, "m1", vv, m2)
m1b = pya.Region(); vvb = pya.Region(); m2b = pya.Region()
path(m1b, W, [(OX + 0.85, OY + 240.5), (700, OY + 240.5)]); vias(vvb, 700, OY + 240.5, 1)
path(m2b, W, [(700, OY + 240.5), (700, 881.55), (300, 881.55)])
sig["sdo->PAD31(OTPD02)"] = (m1b, "m1", vvb, m2b)
# power
vdd = pya.Region(); path(vdd, 24, [(300, 1462.9), (885, 1462.9)])
g2a = pya.Region(); g1 = pya.Region(); gv = pya.Region(); g2b = pya.Region()
path(g2a, 24, [(1463.78, 295), (1463.78, 600)])
path(g1, 24, [(1463.78, 600), (920, 600)])
vias(gv, 1463.78, 600, 4); vias(gv, 920, 600, 4)
path(g2b, 20, [(920, 600), (920, 940)])

def put(reg, layer):
    for p in reg.each():
        top.shapes(layer).insert(p)
for k, v in sig.items():
    if v[1] == "m2":
        put(v[0], L2)
    else:
        put(v[0], L1); put(v[2], LV); put(v[3], L2)
put(vdd, L2); put(g2a, L2); put(g1, L1); put(gv, LV); put(g2b, L2)

def ok(a, b):
    return "yes" if not (a & b).is_empty() else "NO"
print("== connectivity sanity (wire touches pad pin / core pin)")
for k, v in sig.items():
    if v[1] == "m2":
        print("  %-22s pad:%s core:%s" % (k, ok(v[0], frame_m2), ok(v[0], core_m2)))
    else:
        print("  %-22s pad:%s core(m1):%s" % (k, ok(v[3], frame_m2), ok(v[0], core_m1)))
print("  VDD bar    pad:%s core:%s" % (ok(vdd, frame_m2), ok(vdd, core_m2)))
print("  GND route  pad:%s core:%s" % (ok(g2a, frame_m2), ok(g2b, core_m2)))
print("top bbox um:", top.dbbox().to_s())
top.write(OUT)
print("wrote", OUT)
