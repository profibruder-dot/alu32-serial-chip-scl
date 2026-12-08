#!/bin/bash
PKG=~/Desktop/OS0202_tapeout_package
OUT=~/Desktop/OS0202_images
rm -rf "$OUT"; mkdir -p "$OUT/1_rtl_blocks" "$OUT/2_waveform"
cd "$PKG/4_design_sources" || exit 1

echo "== Step A: drawing each block =="
for m in cla4 logic_unit shifter32 adder32 alu32 alu32_serial_top; do
  yosys -q -p "read_verilog alu32_scl.v; hierarchy -top $m; proc; opt_clean; show -format png -viewer true -stretch -prefix $OUT/1_rtl_blocks/$m $m" >/dev/null 2>&1
  echo "  done: $m"
done
yosys -q -p "read_verilog alu32_scl.v; hierarchy -top alu32_serial_top; proc; setattr -mod -set keep_hierarchy 1 adder32 logic_unit shifter32 cla4; flatten; opt_clean; show -format png -viewer true -stretch -prefix $OUT/1_rtl_blocks/merged_top alu32_serial_top" >/dev/null 2>&1 && echo "  done: merged_top" || echo "  (merged_top skipped)"

echo "== Step B: running the chip simulation =="
TB=tb_alu32_serial.v
TBMOD=$(grep -m1 -oE "^[[:space:]]*module[[:space:]]+[A-Za-z0-9_]+" $TB | awk '{print $2}')
echo "  testbench module: $TBMOD"
W=$(mktemp -d)
cat > $W/dumper.v <<'EOF'
module dumper; initial begin $dumpfile("WAVEFILE"); $dumpvars(1, TBMOD); end endmodule
EOF
sed -i "s|WAVEFILE|$W/wave.vcd|; s|TBMOD|$TBMOD|" $W/dumper.v
iverilog -g2012 -o $W/sim.out $W/dumper.v alu32_scl.v $TB && timeout 300 vvp $W/sim.out | tail -3

echo "== Step C: drawing the waveform =="
cat > $W/plot_wave.py <<'PYEOF'
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
vcd,outp=sys.argv[1],sys.argv[2]
sig={};ch={};scopes=[];t=0
for line in open(vcd):
    s=line.split()
    if not s: continue
    if s[0]=='$scope': scopes.append(s[2])
    elif s[0]=='$upscope': scopes.pop()
    elif s[0]=='$var' and len(scopes)==1:
        sig[s[3]]=(s[4],int(s[2])); ch[s[3]]=[]
    elif s[0].startswith('#'): t=int(s[0][1:])
    elif s[0][0] in '01xzXZ' and len(s[0])>1 and s[0][1:] in ch: ch[s[0][1:]].append((t,s[0][0]))
    elif s[0][0] in 'bB' and len(s)>1 and s[1] in ch: ch[s[1]].append((t,s[0][1:]))
byname={v[0]:k for k,v in sig.items()}
pref=[n for n in ['clk','rst_n','shift_en','sdi','sdo'] if n in byname] or list(byname)[:8]
clk=ch[byname['clk']] if 'clk' in byname else []
rises=[tt for tt,v in clk if v=='1']
per=(rises[1]-rises[0]) if len(rises)>1 else max(1,t//200)
se=[tt for tt,v in ch[byname['shift_en']] if v=='1'] if 'shift_en' in byname else [0]
t0=max(0,(se[0] if se else 0)-3*per); span=95*per
def val(i,tm):
    v=None
    for tt,x in ch[i]:
        if tt<=tm: v=x
        else: break
    return v
def draw(a,b,fn):
    fig,axs=plt.subplots(len(pref),1,figsize=(13,1.0*len(pref)+1),sharex=True)
    if len(pref)==1: axs=[axs]
    for ax,n in zip(axs,pref):
        i=byname[n];w=sig[i][1]
        pts=[(a,val(i,a))]+[(tt,x) for tt,x in ch[i] if a<tt<=b]
        if w==1:
            xs=[];ys=[]
            for k,(tt,x) in enumerate(pts):
                y=1 if x=='1' else 0
                if k: xs.append(tt);ys.append(ys[-1])
                xs.append(tt);ys.append(y)
            xs.append(b);ys.append(ys[-1]);ax.step(xs,ys,where='post',color='black',lw=1.4);ax.set_ylim(-0.3,1.3);ax.set_yticks([])
        else:
            for k,(tt,x) in enumerate(pts):
                e=pts[k+1][0] if k+1<len(pts) else b
                ax.plot([tt,e],[0,0],'k',lw=1);ax.plot([tt,e],[1,1],'k',lw=1);ax.plot([tt,tt],[0,1],'k',lw=1)
                try: txt=hex(int(x,2))
                except: txt=str(x)
                ax.text((tt+e)/2,0.5,txt,ha='center',va='center',fontsize=8)
            ax.set_ylim(-0.3,1.3);ax.set_yticks([])
        ax.set_ylabel(n,rotation=0,ha='right',va='center',fontsize=11)
        for sp in ['top','right']: ax.spines[sp].set_visible(False)
    axs[-1].set_xlim(a,b);axs[-1].set_xlabel('time (simulation time units, usually ns)')
    plt.tight_layout();plt.savefig(fn,dpi=150);plt.close()
draw(t0,t0+span,outp+'/waveform_1_loading_a_frame.png')
draw(t0+span,t0+2*span,outp+'/waveform_2_result_shifting_out.png')
print('  waveforms saved')
PYEOF
python3 -c "import matplotlib" 2>/dev/null || { echo "  Installing matplotlib..."; sudo apt install -y python3-matplotlib >/dev/null 2>&1; }
python3 $W/plot_wave.py $W/wave.vcd "$OUT/2_waveform"

echo "== Step D: making one ZIP file =="
find "$OUT" -type f ! -name "*.png" -delete
cd ~/Desktop && rm -f OS0202_images.zip && python3 -m zipfile -c OS0202_images.zip OS0202_images
ls -la ~/Desktop/OS0202_images.zip; echo; echo "ALL DONE. Your file: Desktop/OS0202_images.zip"
