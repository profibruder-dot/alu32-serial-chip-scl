import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
T=ly.create_cell("T")
def put(n,x,y):
    T.insert(pya.CellInstArray(ly.cell(n).cell_index(),pya.Trans(int(x*1000),int(y*1000))))
x=0
for n in ["NND200","AND200","NOR300","OR2100","ADNR00","DFCL11","INVR00","NND300"]:
    put(n,x,0); x+=300
put("NND200",0,400); put("INVR00",15.6,400)
put("ADNR00",500,400); put("NND300",527.3,400)
ly.write("cells_test.gds")
print("test layout written")
