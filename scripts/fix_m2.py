import pya, re, math
GRID = 0.005
MINSP = 1.4
ly = pya.Layout(); ly.read(src)
top = ly.top_cell()
l10 = ly.layer(10, 0)
txt = open(lyrdb).read()
rects = []; others = []
for s in top.shapes(l10).each():
    bb = s.bbox()
    if s.is_box() or (not s.is_text() and abs(s.area() - bb.area()) <= 1):
        rects.append(pya.Box(bb.left, bb.bottom, bb.right, bb.top))
    elif s.is_path():
        others.append(s.path.polygon())
    elif s.is_polygon():
        others.append(s.polygon)
print("top-level M2 rectangles:", len(rects), " other shapes:", len(others))
fixed = 0; skipped = []
for it in re.findall(r"<item>(.*?)</item>", txt, re.S):
    cat = re.search(r"<category>(.*?)</category>", it, re.S).group(1)
    if "10.1.1" not in cat:
        continue
    val = re.search(r"<value>(.*?)</value>", it, re.S).group(1)
    n = [float(x) for x in re.findall(r"-?\d+\.?\d*", val.split(":", 1)[1])]
    if len(n) != 8:
        skipped.append(("parse", val)); continue
    e1 = n[0:4]; e2 = n[4:8]
    vert = abs(e1[0]-e1[2]) < 1e-6 and abs(e2[0]-e2[2]) < 1e-6
    horz = abs(e1[1]-e1[3]) < 1e-6 and abs(e2[1]-e2[3]) < 1e-6
    if not (vert or horz):
        skipped.append(("diagonal", val)); continue
    ax = 0 if vert else 1
    p1 = e1[ax]; p2 = e2[ax]
    gap = abs(p1 - p2); need = MINSP - gap
    d = math.ceil(round((need + GRID) / GRID, 6)) * GRID
    sides_c = []
    for (own, other_pos, ee) in ((p1, p2, e1), (p2, p1, e2)):
        lo = min(ee[1-ax], ee[3-ax]); hi = max(ee[1-ax], ee[3-ax])
        grp = []
        for i, r in enumerate(rects):
            if ax == 0:
                sd = (r.left/1000.0, r.right/1000.0); rlo, rhi = r.bottom/1000.0, r.top/1000.0
            else:
                sd = (r.bottom/1000.0, r.top/1000.0); rlo, rhi = r.left/1000.0, r.right/1000.0
            if min(hi, rhi) - max(lo, rlo) <= 0:
                continue
            for k in (0, 1):
                if abs(sd[k] - own) < 0.003:
                    grp.append((i, k))
        if grp:
            sign = -1 if own < other_pos else 1
            sides_c.append((sum(rects[i].area() for i, k in grp), grp, sign))
    if not sides_c:
        skipped.append(("no top-level wire", val)); continue
    sides_c.sort(key=lambda t: t[0])
    _, grp, sign = sides_c[0]
    sh = int(round(sign * d * 1000))
    for i, k in grp:
        r = rects[i]
        wid = (r.width() if ax == 0 else r.height()) / 1000.0
        L, B, R, T = r.left, r.bottom, r.right, r.top
        if wid - d >= 2.0 - 0.0005:
            if ax == 0:
                if k == 1: R -= abs(sh)
                else: L += abs(sh)
            else:
                if k == 1: T -= abs(sh)
                else: B += abs(sh)
            how = "trimmed"
        else:
            if ax == 0: L += sh; R += sh
            else: B += sh; T += sh
            how = "moved"
        rects[i] = pya.Box(L, B, R, T)
        print("%s wire %s -> %s (gap was %.3f, shift %.3f)" % (how, r, rects[i], gap, d))
    fixed += 1
top.shapes(l10).clear()
for r in rects: top.shapes(l10).insert(r)
for p in others: top.shapes(l10).insert(p)
ly.write(dst)
print("M2 spacing items fixed:", fixed, " skipped:", len(skipped))
for k, v in skipped: print("  SKIPPED", k, v)
