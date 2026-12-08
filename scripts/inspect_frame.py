import pya
ly = pya.Layout()
ly.read("/opt/pdks/SCL_0.8_µm_PDK/SCL_CP8D_PDK_v1/PadFrame_cp8d/Padframe_database/pad_frame_gds/frame3mmx3mm.gds")
top = ly.top_cell()
print("TOP", top.name, top.bbox(), "dbu", ly.dbu)
for inst in top.each_inst():
    print("INST", ly.cell(inst.cell_index).name, inst.trans, inst.bbox())
for li in ly.layer_indexes():
    it = top.begin_shapes_rec(li)
    while not it.at_end():
        s = it.shape()
        if s.is_text():
            p = it.trans().trans(pya.Point(s.text.x, s.text.y))
            print("TEXT", ly.get_info(li), s.text.string, p)
        it.next()
