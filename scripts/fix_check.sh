#!/bin/bash
source ~/OpenLane/designs/project_scl_cp8d/cp8d_pdk_env_setting.source > /dev/null
cd ~/OpenLane/designs/project_scl_cp8d/alu32/5_klayout/lvs_drc || exit 1
D=$PDK_ROOT/$PDK/libs.tech/klayout/tech; T=alu32_serial_top
klayout -b -zz -r ~/fix_m2.py -rd src=${T}_bfix.gds -rd dst=${T}_m2fix.gds -rd lyrdb=bfix_drc.lyrdb
klayout -b -r $D/drc/cp8d_drc.drc -rd input=${T}_m2fix.gds -rd top_cell=$T -rd report1=m2fix_drc.lyrdb > m2fix_drc.log 2>&1
echo "=== DRC items after M2 fix: $(grep -c '<item>' m2fix_drc.lyrdb)"
grep -E "<category>'|edge-pair" m2fix_drc.lyrdb | cut -c1-140
echo "=== DRC log notes"; grep -i -E "note|poly edge|warn" m2fix_drc.log | head -8
klayout -b -r $D/lvs/lvs_os_scl_cp8d.lvs -rd input=${T}_m2fix.gds -rd top_cell=$T -rd schematic1=$T.cdl > m2fix_lvs.log 2>&1
echo "=== LVS: $(grep -o -E 'Netlists (match|don.t match)' m2fix_lvs.log | head -1)"
echo "=== via over poly / contact audit on the final GDS"
sed 's#ly.read("alu32_serial_top.gds")#ly.read(g)#' ~/via_audit.py > ~/via_audit_g.py
klayout -b -zz -r ~/via_audit_g.py -rd g=${T}_m2fix.gds 2>&1 | head -14
