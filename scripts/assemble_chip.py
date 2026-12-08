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

# 3. signal wires (all coordinates in um, global)
# shift_en -> PAD1 (bottom, SPAD00 at x0=350.95), straight M2 drop
add(M2, 500.4, 300.0, 503.4, 364.45)
# rst_n -> PAD2 (bottom, SPAD00 at x0=700.95), M2 jog
add(M2, 523.8, 333.5, 526.8, 364.45); add(M2, 523.8, 333.5, 859.3, 336.5); add(M2, 856.3, 300.0, 859.3, 336.5)
# clk -> PAD4 (bottom, SPAD00 at x0=1400.95), M2 jog
add(M2, 1413.0, 333.5, 1416.0, 364.45); add(M2, 1413.0, 333.5, 1559.3, 336.5); add(M2, 1556.3, 300.0, 1559.3, 336.5)
# sdi -> PAD24 (left, SPAD00 at y0=350.95): M1 from core pin, via, short M2 stub into OUT1
add(M1, 308.5, 499.35, 344.8, 501.35); add(M1, 308.5, 498.85, 311.5, 501.85)
add(VIA, 309.25, 499.6, 310.75, 501.1); add(M2, 295.0, 498.85, 311.5, 501.85)
# sdo -> PAD23 (left, OTPD02 replacing ASPAD00 at y0=700.95): M1 from core pin, via, M2 north to IN1
add(M1, 308.5, 602.95, 344.8, 604.95); add(M1, 308.5, 602.45, 311.5, 605.45)
add(VIA, 309.25, 603.2, 310.75, 604.7)
add(M2, 308.5, 602.45, 311.5, 883.0); add(M2, 295.0, 880.0, 311.5, 883.0)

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
print("shift_en M2 :", conn(R2, (501.9, 364.45), (501.9, 302.0)), " pad OUT1 present:", has(R2, (501.9, 250.0)))
print("rst_n   M2 :", conn(R2, (525.3, 364.45), (857.8, 302.0)), " pad OUT1 present:", has(R2, (857.8, 250.0)))
print("clk     M2 :", conn(R2, (1414.5, 364.45), (1557.8, 302.0)), " pad OUT1 present:", has(R2, (1557.8, 250.0)))
print("sdi     M1 :", conn(R1, (344.8, 500.35), (310.0, 500.35)), " M2:", conn(R2, (310.0, 500.35), (250.0, 507.8)))
print("sdo     M1 :", conn(R1, (344.8, 603.95), (310.0, 603.95)), " M2:", conn(R2, (310.0, 603.95), (250.0, 881.5)))
print("chip bbox um:", chip.dbbox().to_s())
chip.write(out)
print("written", out)
