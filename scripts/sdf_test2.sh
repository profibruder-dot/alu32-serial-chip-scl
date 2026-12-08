#!/bin/bash
# usage: bash sdf_test2.sh <abs sdf> <abs netlist>
source ~/OpenLane/designs/project_scl_cp8d/cp8d_pdk_env_setting.source > /dev/null
cd /tmp
cat > tb_sdf_only.v <<EOT
module tb_sdf_only;
  reg clk = 0, rst_n = 0, shift_en = 0, sdi = 0; wire sdo;
  alu32_serial_top uut(.clk(clk), .rst_n(rst_n), .shift_en(shift_en), .sdi(sdi), .sdo(sdo));
  initial begin \$sdf_annotate("$1", uut); #1 \$finish; end
endmodule
EOT
iverilog -gspecify -Tmax -o sdf_only.vvp $PDK_ROOT/$PDK/libs.ref/digital_cp8d/verilog/cp8d.v $2 tb_sdf_only.v || exit 1
vvp sdf_only.vvp > sdf_only.log 2>&1
echo "warnings: $(grep -c 'SDF WARNING' sdf_only.log)   errors: $(grep -c 'SDF ERROR' sdf_only.log)"
sort -u sdf_only.log | head -5
