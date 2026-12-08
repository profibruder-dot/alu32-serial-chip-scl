import pya
d = 0.001
def U(v): return int(round(v / d))
def box(x1, y1, x2, y2): return pya.Box(U(x1), U(y1), U(x2), U(y2))

TOP = "alu32_chip"
OX, OY = 343.950, 363.450          # core origin: centres the core in the 3 mm frame window

opt = pya.LoadLayoutOptions()
opt.cell_conflict_resolution = pya.LoadLayoutOptions.CellConflictResolution.SkipNewCell
ly = pya.Layout()
ly.read(frame, opt); ftop = ly.top_cell()
ly.read(pads, opt)
ly.read(core, opt)
core_cell = ly.cell("alu32_serial_top")
assert core_cell is not None and ly.cell("OTPD02") is not None and ly.cell("SPAD00") is not None, "missing cell"
assert abs(ly.dbu - d) < 1e-9, "unexpected dbu"

# 1. pad swaps in the frame (same footprint): bottom PAD1 ASPAD00 -> SPAD00, left PAD23 ASPAD00 -> OTPD02
def swap(x, y, old, new):
    todo = [i for i in ftop.each_inst()
            if ly.cell(i.cell_index).name == old
            and abs(i.trans.disp.x * d - x) < 0.01 and abs(i.trans.disp.y * d - y) < 0.01]
    for i in todo:
        i.cell_index = ly.cell(new).cell_index()
    print("swap %s -> %s at (%.2f,%.2f): %d" % (old, new, x, y, len(todo)))
    return len(todo)
ok = swap(350.95, 304.90, "ASPAD00", "SPAD00") + swap(304.90, 700.95, "ASPAD00", "OTPD02")
assert ok == 2, "pad swap failed"

# 2. top cell: frame at (0,0) + core
chip = ly.create_cell(TOP)
chip.insert(pya.CellInstArray(ftop.cell_index(), pya.Trans(0, 0)))
chip.insert(pya.CellInstArray(core_cell.cell_index(), pya.Trans(U(OX), U(OY))))
M1, VIA, M2 = ly.layer(8, 0), ly.layer(9, 0), ly.layer(10, 0)
def add(l, x1, y1, x2, y2): chip.shapes(l).insert(box(x1, y1, x2, y2))

# 3. signal wires (all coordinates in um, global). Pad pins are 2.5 um stems at the pad's far edge.
# shift_en -> PAD1 (bottom, stem x 519.35-521.85)
add(M2, 500.4, 333.5, 503.4, 364.45); add(M2, 500.4, 333.5, 521.85, 336.5); add(M2, 519.35, 290.0, 521.85, 336.5)
# rst_n -> PAD2 (bottom, stem x 869.35-871.85), jog one level higher
add(M2, 523.8, 343.5, 526.8, 364.45); add(M2, 523.8, 343.5, 871.85, 346.5); add(M2, 869.35, 290.0, 871.85, 346.5)
# clk -> PAD4 (bottom, stem x 1569.35-1571.85)
add(M2, 1413.0, 333.5, 1416.0, 364.45); add(M2, 1413.0, 333.5, 1571.85, 336.5); add(M2, 1569.35, 290.0, 1571.85, 336.5)
# sdi -> PAD24 (left, stem y 519.35-521.85): M1 from core pin, via, M2 north, stub into the stem
add(M1, 308.5, 499.35, 344.8, 501.35); add(M1, 308.5, 498.85, 311.5, 501.85)
add(VIA, 309.25, 499.6, 310.75, 501.1)
add(M2, 308.5, 498.85, 311.5, 521.85); add(M2, 295.0, 519.35, 311.5, 521.85)
# sdo -> PAD23 (left OTPD02, IN1 stem y 883.15-885.65): M1 from core pin, via, M2 north, stub into the stem
add(M1, 308.5, 602.95, 344.8, 604.95); add(M1, 308.5, 602.45, 311.5, 605.45)
add(VIA, 309.25, 603.2, 310.75, 604.7)
add(M2, 308.5, 602.45, 311.5, 885.65); add(M2, 295.0, 883.15, 311.5, 885.65)

# 4. connectivity pre-check (endpoints only; DRC/LVS decide the rest)
def region(l): return pya.Region(chip.begin_shapes_rec(l)).merged()
R1, R2 = region(M1), region(M2)
def at(R, x, y):
    return R.interacting(pya.Region(box(x - 0.1, y - 0.1, x + 0.1, y + 0.1)))
def conn(R, a, b):
    A, B = at(R, *a), at(R, *b)
    return (not A.is_empty()) and (not B.is_empty()) and not (A & B).is_empty()
def has(R, p): return not at(R, *p).is_empty()
print("core pins present: shift_en %s rst_n %s clk %s sdi %s sdo %s" % (
    has(R2, (501.9, 364.45)), has(R2, (525.3, 364.45)), has(R2, (1414.5, 364.45)),
    has(R1, (344.8, 500.35)), has(R1, (344.8, 603.95))))
print("pad pin stems present: PAD1 %s PAD2 %s PAD4 %s PAD24 %s PAD23 %s" % (
    has(R2, (520.6, 250.0)), has(R2, (870.6, 250.0)), has(R2, (1570.6, 250.0)),
    has(R2, (250.0, 520.6)), has(R2, (250.0, 884.4))))
print("shift_en M2 :", conn(R2, (501.9, 364.45), (520.6, 250.0)))
print("rst_n   M2 :", conn(R2, (525.3, 364.45), (870.6, 250.0)))
print("clk     M2 :", conn(R2, (1414.5, 364.45), (1570.6, 250.0)))
print("sdi     M1 :", conn(R1, (344.8, 500.35), (310.0, 500.35)), " M2:", conn(R2, (310.0, 500.35), (250.0, 520.6)))
print("sdo     M1 :", conn(R1, (344.8, 603.95), (310.0, 603.95)), " M2:", conn(R2, (310.0, 603.95), (250.0, 884.4)))
print("chip bbox um:", chip.dbbox().to_s())
chip.write(out)
print("written", out)
