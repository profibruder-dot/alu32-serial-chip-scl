import pya
# globals: gds, cx, cy (um), kin (existing keepouts file), kout (new file)
ly=pya.Layout(); ly.read(gds); top=ly.top_cell()
cx=float(cx); cy=float(cy)
def s(b): return "(%.3f,%.3f;%.3f,%.3f)"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0)
box=pya.Box(int((cx-6)*1000),int((cy-6)*1000),int((cx+6)*1000),int((cy+6)*1000))
for name,a,b in [("M1",8,0),("VIA",9,0),("M2",10,0),("POLY",4,0)]:
    out=set()
    r=top.begin_shapes_rec_touching(ly.layer(a,b),box)
    while not r.at_end():
        out.add(ly.cell(r.cell_index()).name+" "+s(r.shape().bbox().transformed(r.trans())))
        r.next()
    print(name,sorted(out)[:14])
vc=ly.cell("VIA_M2_M1")
near=[]
for inst in top.each_inst():
    if inst.cell_index==vc.cell_index():
        c=inst.bbox().center()
        if abs(c.x/1000.0-cx)<4.5 and abs(c.y/1000.0-cy)<4.5:
            near.append(c)
print("router vias within 4.5 um:",[(c.x/1000.0,c.y/1000.0) for c in near])
lines=[l.strip() for l in open(kin) if len(l.split())==4]
new=0
for c in near:
    l="%d %d %d %d"%(c.x-1950,c.y-1950,c.x+1950,c.y+1950)
    if l not in lines: lines.append(l); new+=1
open(kout,"w").write("\n".join(lines)+"\n")
print("keepout boxes:",len(lines),"(new:",new,")")
