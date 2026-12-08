import pya
from collections import Counter
ly=pya.Layout(); ly.read(g)
print("top cells:",[c.name for c in ly.top_cells()])
t=ly.top_cell(); b=t.bbox()
print("bbox um: %.1f,%.1f to %.1f,%.1f"%(b.left/1000.0,b.bottom/1000.0,b.right/1000.0,b.top/1000.0),"dbu",ly.dbu)
print(dict(Counter(ly.cell(i.cell_index).name for i in t.each_inst())))
