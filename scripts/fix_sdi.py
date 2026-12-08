import pya
ly = pya.Layout(); ly.read(src); t = ly.top_cell()
t.shapes(ly.layer(8, 0)).insert(pya.Box(343600, 1245500, 345800, 1249400))
ly.write(dst)
