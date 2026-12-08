import pya
d = 0.001
def U(v): return int(round(v / d))
def box(x1, y1, x2, y2): return pya.Box(U(x1), U(y1), U(x2), U(y2))
ly = pya.Layout(); ly.read(src)
chip = ly.cell("alu32_chip")
M1, VIA, M2 = ly.layer(8, 0), ly.layer(9, 0), ly.layer(10, 0)
def add(l, x1, y1, x2, y2): chip.shapes(l).insert(box(x1, y1, x2, y2))

# Core power straps (global um): VDD M2 x 371.85-401.85 (outer), GROUND M2 x 404.85-434.85 (inner).
# VDD: M2 bar from the left PVDD01 pin (M2 x 72.65-304.55, y 1062.9-1163.0) straight into the VDD strap.
add(M2, 295.0, 1100.0, 385.0, 1120.0)
# GROUND: left PVSS01 M2 slab (x 0-304.9, y 1750-1901.2) -> M2 bar -> via -> M1 corridor under the VDD strap
# (between the GROUND rail ending y=1811.9 and the VDD rail starting y=1830.25) -> via -> GROUND strap.
YC = 1821.075
add(M2, 295.0, YC - 1.5, 343.5, YC + 1.5)
add(VIA, 339.25, YC - 0.75, 340.75, YC + 0.75)
add(M1, 338.5, YC - 1.5, 421.5, YC + 1.5)
add(VIA, 419.25, YC - 0.75, 420.75, YC + 0.75)

def region(l): return pya.Region(chip.begin_shapes_rec(l)).merged()
R1, R2 = region(M1), region(M2)
def at(R, x, y): return R.interacting(pya.Region(box(x - 0.1, y - 0.1, x + 0.1, y + 0.1)))
def conn(R, a, b):
    A, B = at(R, *a), at(R, *b)
    return (not A.is_empty()) and (not B.is_empty()) and not (A & B).is_empty()
print("VDD    : pad M2 <-> VDD strap       :", conn(R2, (200.0, 1110.0), (386.85, 1110.0)))
print("GROUND : pad M2 <-> west M2 landing :", conn(R2, (200.0, YC), (320.0, YC)))
print("GROUND : M1 bar west <-> east       :", conn(R1, (340.0, YC), (420.0, YC)))
print("GROUND strap present at east via    :", not at(R2, 420.0, YC).is_empty())
print("short check VDD strap <-> GROUND strap (M2), must be False:", conn(R2, (386.85, 1110.0), (419.85, 1110.0)))
print("short check VDD pad  <-> GROUND pad  (M2), must be False:", conn(R2, (200.0, 1110.0), (200.0, YC)))
chip.write(out)
print("written", out)
