# 32-bit ALU with a 5-pin serial interface on SCL 0.8 µm (OS0202)

A 32-bit ALU taken from RTL to a routed, DRC- and LVS-clean layout using open-source tools, and submitted for fabrication through NIELIT to SCL (Semi-Conductor Laboratory, Mohali), shuttle silicon number **OS0202**, on 27 Nov 2026. Fabrication is pending; no silicon measurements yet.

Author: S. Eshwar Rao, Department of ECE, Sarala Birla University.

## What it does
- 12 operations: ADD, SUB, AND, OR, XOR, NOR, SLL, SRL, SRA, SLT, SLTU, PASSB; flags: zero, negative, carry, overflow.
- Built from eight 4-bit carry-lookahead adder blocks, a logic unit and a logarithmic barrel shifter.
- **Serial interface, 5 signal pins:** `clk`, `rst_n`, `shift_en`, `sdi`, `sdo`. A 68-bit frame `{a[31:0], b[31:0], op[3:0]}` is shifted in on `sdi` while `shift_en` is high. The 36-bit result `{y, zero, negative, carry, overflow}` is captured and shifted out on `sdo`. There is no address bus and no memory.

## Key numbers (from the submitted design)
| Item | Value |
|---|---|
| Technology | SCL 0.8 µm CP8D |
| Die | 3 mm x 3 mm standard pad frame, 28-pin CoB DIP |
| Logic cells / transistors | 1,246 cells (fillers excluded) / 11,028 transistors |
| Flip-flops | 104 (68 input + 36 output shift-register bits) |
| Clock | 150 ns (6.67 MHz); setup slack +36.73 ns, hold +0.80 ns |
| DRC / LVS | 0 violations (KLayout, SCL rule file) / netlists match |
| Simulation | 3,881 pre-layout checks, 0 errors; 321 post-layout (SDF) checks, 0 errors |

Note: the post-layout simulation was run on the routed netlist before a few manual layout edits; the final GDS was re-checked with DRC and LVS.

GDS file: `OS0202_alu32_serial_top_26112026_v0.gds`, 1,831,948 bytes, MD5 `1f18582e59e870cadfdd2ee9e0da130c` (not included here).

## Repository layout
- `rtl/` Verilog source (`alu32_scl.v`: cla4, adder32, logic_unit, shifter32, alu32, alu32_serial_top)
- `tb/` self-checking testbench
- `openlane/` OpenLane 1.0.2 configuration and pin order
- `drc_lvs/` KLayout DRC and LVS logs and result databases (`.lyrdb`, `.lvsdb`) for the final layout
- `sim/` pre- and post-layout simulation logs
- `reports/` submission summary and checksums
- `images/chip_layout/` full chip, silicon number, core corner, bottom-edge wiring
- `images/rtl_schematics_yosys/` and `images/rtl_schematics_netlistsvg/` schematics generated automatically by Yosys / netlistsvg
- `images/block_diagrams/` hand-drawn block-level diagrams (hierarchy, top, ALU core, adder, cla4, logic unit, shifter)
- `images/waveforms/` simulation waveforms
- `scripts/` helper scripts used for pad checks, assembly and layout edits of this chip
- `docs/` panel presentation and presenter guide

## Run the simulation
```bash
iverilog -g2012 -o sim rtl/alu32_scl.v tb/tb_alu32_serial.v && vvp sim
```

## Reproduce the physical flow
Needs OpenLane 1.0.2 and the SCL CP8D PDK (obtain from SCL / NIELIT; not included). Use `openlane/config.json`.

## Related work
A longer study of the same ALU on SkyWater SKY130 with OpenLane 2 (nine-corner timing, DRC, LVS, antenna) is in the B.Tech project report.

## Licence
Code: MIT (see `LICENSE`). Images and documents: CC BY 4.0. SCL PDK files are not included and remain under SCL's terms.

## Sign-off files
DRC and LVS logs and result databases are in `drc_lvs/` (open the `.lyrdb` / `.lvsdb` files in KLayout). The SCL rule files (`cp8d_drc.drc`, `lvs.lylvs`) and cell library netlist are SCL property and are not included; their checksums are in `drc_lvs/scl_deck_checksums.txt`.
