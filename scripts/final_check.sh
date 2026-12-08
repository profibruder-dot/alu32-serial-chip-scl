#!/bin/bash
source ~/OpenLane/designs/project_scl_cp8d/cp8d_pdk_env_setting.source > /dev/null
cd ~/OpenLane/designs/project_scl_cp8d/alu32/5_klayout/lvs_drc || exit 1
D=$PDK_ROOT/$PDK/libs.tech/klayout/tech; T=alu32_serial_top
ls -l --time-style=+%H:%M:%S ${T}_m2fix.gds
klayout -b -zz -r ~/fix_via.py -rd src=${T}_m2fix.gds -rd dst=${T}_final.gds -rd x=524.55 -rd y=1228.4 -rd dy=-0.25
klayout -b -r $D/drc/cp8d_drc.drc -rd input=${T}_final.gds -rd top_cell=$T -rd report1=final_drc.lyrdb > final_drc.log 2>&1
echo "=== DRC items (final): $(grep -c '<item>' final_drc.lyrdb)"
grep -E "<category>'|edge-pair" final_drc.lyrdb | cut -c1-140
echo "=== DRC log notes"; grep -i -E "note|poly edge|warn" final_drc.log | head -8
klayout -b -r $D/lvs/lvs_os_scl_cp8d.lvs -rd input=${T}_final.gds -rd top_cell=$T -rd schematic1=$T.cdl > final_lvs.log 2>&1
echo "=== LVS: $(grep -o -E 'Netlists (match|don.t match)' final_lvs.log | head -1)"
echo "=== via over poly / contact audit (final)"
klayout -b -zz -r ~/via_audit_g.py -rd g=${T}_final.gds 2>&1 | head -14
cp ${T}_final.gds ~/alu32_core_final_pass7.gds
echo "=== saved ~/alu32_core_final_pass7.gds"
