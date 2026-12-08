import pya
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
rdb=pya.ReportDatabase("x"); rdb.load("core_drc.lyrdb")
print("== layers:", [str(i) for i in ly.layer_infos()])
n=0
for it in rdb.each_item():
    n+=1
    cat=rdb.category_by_id(it.category_id()).name()[:14]
    for v in it.each_value():
        bb=v.value().bbox()
        print("ITEM",n,cat,"bbox um",bb)
        box=pya.Box(int((bb.left-2)*1000),int((bb.bottom-2)*1000),int((bb.right+2)*1000),int((bb.top+2)*1000))
        for li in ly.layer_indexes():
            names=set()
            r=top.begin_shapes_rec_touching(li,box)
            while not r.at_end():
                names.add(ly.cell(r.cell_index()).name)
                r.next()
            if names: print("   ",ly.get_info(li),sorted(names)[:6])
