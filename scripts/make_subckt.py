#!/usr/bin/env python3
"""make_subckt.py <raw netlist file> <out.scs> <sch.oa>
Wraps the device lines of the top-level cell netlist (as written by OCEAN createNetlist) into
   subckt cell11t VDD GND VBL VBLB HBL HBLB VRBL HRBL HWWLL HWWLR VWWLL VWWLR HRWL VRWL Q QB
and stamps the md5 of the schematic file into the header (bench generators check it)."""
import sys, hashlib, re, time
raw, out, sch = sys.argv[1:4]
PINS = "VDD GND VBL VBLB HBL HBLB VRBL HRBL HWWLL HWWLR VWWLL VWWLR HRWL VRWL Q QB".split()
lines = open(raw).read().splitlines()
hdr = [i for i, l in enumerate(lines) if l.strip() == "// Cell name: 11t_cell"]
if len(hdr) != 1:
    sys.exit(f"make_subckt: expected one '// Cell name: 11t_cell' header, found {len(hdr)}")
body, i = [], hdr[0] + 2          # skip '// View name: schematic'
while i < len(lines) and not lines[i].startswith(("simulatorOptions", "tran ", "//")):
    body.append(lines[i]); i += 1
text = "\n".join(body)
if not re.search(r"^\s*[PN]\d+ \(", text, re.M):
    sys.exit("make_subckt: no device lines found")
nets = set(re.findall(r"^\s*[PN]\d+ \(([^)]*)\)", text, re.M) and sum([m.split() for m in re.findall(r"^\s*[PN]\d+ \(([^)]*)\)", text, re.M)], []))
missing = [p for p in PINS if p not in nets]
if missing:
    sys.exit(f"make_subckt: pins not used by any device: {missing}")
ndev = len(re.findall(r"^\s*[PN]\d+ \(", text, re.M))
md5 = hashlib.md5(open(sch, "rb").read()).hexdigest()
with open(out, "w") as f:
    f.write(f"// cell11t: generated {time.strftime('%F %T')} from sram11t/11t_cell/schematic\n")
    f.write(f"// sch.oa md5 = {md5}   devices = {ndev}\n")
    f.write("simulator lang=spectre\n")
    f.write("subckt cell11t " + " ".join(PINS) + "\n")
    f.write(text + "\n")
    f.write("ends cell11t\n")
print(f"wrote {out}: {ndev} devices, md5 {md5}")
