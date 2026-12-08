import re
src = open(fc).read().splitlines()
out = [".include %s" % corecdl, ".include %s" % padcdl]
for l in src:
    t = l.strip()
    if re.match(r"\.include", t, re.I): continue
    if re.match(r"\.SUBCKT\s+frame3mmx3mm", t, re.I): l = re.sub(r"(?i)frame3mmx3mm", "alu32_chip", l)
    elif re.match(r"x1\s", t): l = "x1  GROUND PAD1 n_shift VDD SPAD00"
    elif re.match(r"x23\s", t): l = "x23  GROUND PAD23 VDD n_sdo OTPD02"
    elif re.match(r"\.ends", t, re.I):
        out.append("xcore GROUND VDD GROUND VDD PAD4_OUT PAD2_OUT PAD24_OUT n_sdo n_shift ALU32_SERIAL_TOP")
        l = ".ends alu32_chip"
    out.append(l)
open(dst, "w").write("\n".join(out) + "\n")
