import pya, re
ly=pya.Layout(); ly.read("alu32_serial_top.gds")
top=ly.top_cell()
txt=open("core_drc.lyrdb").read()
items=re.findall(r"<item>(.*?)</item>",txt,re.S)
print("items",len(items))
for n,it in enumerate(items,1):
    cat=re.search(r"<category>'?(.*?)'?</category>",it).group(1)[:12]
    val=re.search(r"<value>(.*?)</value>",it,re.S).group(1)
    nums=[float(x) for x in re.findall(r"-?\d+\.?\d*",val.split(":",1)[1])]
    xs=nums[0::2]; ys=nums[1::2]
    bb=(min(xs),min(ys),max(xs),max(ys))
    print("ITEM",n,cat,"um",bb)
    box=pya.Box(int((bb[0]-2)*1000),int((bb[1]-2)*1000),int((bb[2]+2)*1000),int((bb[3]+2)*1000))
    for li in ly.layer_indexes():
        names=set()
        r=top.begin_shapes_rec_touching(li,box)
        while not r.at_end():
            names.add(ly.cell(r.cell_index()).name)
            r.next()
        if names: print("   ",ly.get_info(li),sorted(names)[:5])
