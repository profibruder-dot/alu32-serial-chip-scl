import pya, re
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
txt=open("core_drc.lyrdb").read()
items=re.findall(r"<item>(.*?)</item>",txt,re.S)
for n,it in enumerate(items,1):
    cat=re.search(r"<category>'?(.*?)'?</category>",it).group(1)[:6]
    val=re.search(r"<value>(.*?)</value>",it,re.S).group(1)
    nums=[float(x) for x in re.findall(r"-?\d+\.?\d*",val.split(":",1)[1])]
    xs=nums[0::2]; ys=nums[1::2]
    bb=(min(xs),min(ys),max(xs),max(ys))
    box=pya.Box(int((bb[0]-4)*1000),int((bb[1]-4)*1000),int((bb[2]+4)*1000),int((bb[3]+4)*1000))
    print("ITEM",n,cat,"at",bb)
    for inst in top.each_inst():
        if inst.bbox().touches(box):
            nm=ly.cell(inst.cell_index).name
            if nm.startswith("FILLER"): continue
            print("   INST",nm,inst.trans,inst.bbox())
    for li in ly.layer_indexes():
        r=top.begin_shapes_rec_touching(li,box)
        while not r.at_end():
            s=r.shape()
            if s.is_text():
                print("   LABEL",ly.get_info(li),s.text.string,r.trans().trans(pya.Point(s.text.x,s.text.y)))
            r.next()
