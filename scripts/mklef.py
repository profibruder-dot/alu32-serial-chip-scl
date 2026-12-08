import re, sys, pya
src = globals().get("src") or sys.argv[1]
dst = globals().get("dst") or sys.argv[2]
CLEAR = 1.0
WIDEN = {}
DBU = 1000
lines = open(src).read().split("\n")
out = []; i = 0; stats = {"macros":0,"obs_added":0,"widened":0}
def nums(s): return [round(float(x)*DBU) for x in s.split()]
def emit(reg):
    res = []
    for p in reg.each():
        for t in p.decompose_trapezoids():
            b = t.bbox()
            res.append("          RECT %.3f %.3f %.3f %.3f ;" % (b.left/DBU, b.bottom/DBU, b.right/DBU, b.top/DBU))
    return res
while i < len(lines):
    m = re.match(r"\s*MACRO\s+(\S+)", lines[i])
    if not m:
        out.append(lines[i]); i += 1; continue
    name = m.group(1); stats["macros"] += 1
    j = i
    while not re.match(r"\s*END\s+%s\s*$" % re.escape(name), lines[j]): j += 1
    blk = lines[i:j]
    poly = pya.Region(); cur = None; obs_end = None; in_obs = False
    for k, l in enumerate(blk):
        s = l.strip()
        if s == "OBS": in_obs = True; continue
        if in_obs and s == "END": obs_end = k; in_obs = False; continue
        if in_obs:
            if s.startswith("LAYER"): cur = s.split()[1]
            elif cur == "poly" and s.startswith("POLYGON"):
                v = nums(s[7:].replace(";", ""))
                poly.insert(pya.Polygon([pya.Point(v[a], v[a+1]) for a in range(0, len(v), 2)]))
            elif cur == "poly" and s.startswith("RECT"):
                v = nums(s[4:].replace(";", ""))
                poly.insert(pya.Box(v[0], v[1], v[2], v[3]))
    if name in WIDEN:
        for k, l in enumerate(blk):
            mm = re.match(r"(\s*SIZE\s+)([\d.]+)(\s+BY\s+[\d.]+\s*;.*)", l)
            if mm:
                blk[k] = "%s%.3f%s" % (mm.group(1), float(mm.group(2)) + WIDEN[name], mm.group(3)); stats["widened"] += 1; break
    if not poly.is_empty():
        zone = poly.merged().sized(round(CLEAR*DBU)).merged()
        add = ["    LAYER via ;"] + emit(zone)
        if obs_end is None:
            blk = blk + ["  OBS"] + add + ["  END"]
        else:
            blk = blk[:obs_end] + add + blk[obs_end:]
        stats["obs_added"] += 1
    out += blk; out.append(lines[j]); i = j + 1
open(dst, "w").write("\n".join(out)); print(stats)
