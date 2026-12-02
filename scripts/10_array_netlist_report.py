#!/usr/bin/env python3
"""Report on a hierarchical Spectre netlist of sram11t/array64x64 (made by scripts/10_array_netlist.sh).
usage: 10_array_netlist_report.py <netlist.scs> [out.md]   (read-only; conda python3)
Parses subckts and instances, flattens the hierarchy, counts devices and cell instances, finds single-terminal nets, lists the pins of the top cell
(nets of the top level; the top cell is not wrapped in a subckt), and compares what every top-level pin bus touches in the 11t cell with the plan."""
import sys, re, collections
path = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None
txt = open(path).read().replace("\\<", "<").replace("\\>", ">")
lines, cur = [], ""
for l in txt.split("\n"):
    if l.strip().startswith("//") and not cur: continue
    cur += l.rstrip("\\ \t") + " " if l.rstrip().endswith("\\") else l + "\n"
    if not l.rstrip().endswith("\\"): lines.append(cur.strip()); cur = ""
subckts, top, curm = {}, [], None
for l in lines:
    if not l or l.startswith("//"): continue
    m = re.match(r"subckt (\S+) (.*)", l)
    if m: curm = m.group(1); subckts[curm] = {"ports": m.group(2).split(), "insts": []}; continue
    if l.startswith("ends "): curm = None; continue
    m = re.match(r"(\S+)\s+\(([^)]*)\)\s+(\S+)", l)
    if m:
        (subckts[curm]["insts"] if curm else top).append((m.group(1), m.group(2).split(), m.group(3)))
    elif not curm and not l.startswith(("simulator", "global", "include")): pass
CELL = "sram11t_11t_cell_schematic"
leaf = lambda master: master not in subckts
rep = []
P = rep.append
P(f"# Netlist report: {path.split('/')[-1]}\n")
P("## Subcircuits\n")
P("| subckt | ports | instances | masters used |\n|:--|:--|:--|:--|")
for n, s in subckts.items():
    P(f"| {n} | {len(s['ports'])} | {len(s['insts'])} | {dict(collections.Counter(m for _, _, m in s['insts']))} |")
P(f"| (top level: array64x64, not wrapped in a subckt) | - | {len(top)} | {dict(collections.Counter(m for _, _, m in top))} |\n")
n_row = sum(1 for _, _, m in top if m == "row64"); n_cell_per_row = sum(1 for _, _, m in subckts["row64"]["insts"] if m == CELL)
P(f"Hierarchy: array64x64 -> {n_row} x row64 -> {n_cell_per_row} x 11t_cell (`{CELL}`) -> {len(subckts[CELL]['insts'])} MOS devices. **11t_cell instances = {n_row} x {n_cell_per_row} = {n_row*n_cell_per_row}**; MOS devices = {n_row*n_cell_per_row*len(subckts[CELL]['insts'])}.\n")
# flatten
term = collections.Counter(); touch = collections.defaultdict(collections.Counter)   # net -> terminals ; net -> {(cellpin-owner terminal): count}
dev_total = 0
cellmod = subckts[CELL]
def expand(mod, prefix, ext):
    global dev_total
    for iname, nets, master in subckts[mod]["insts"]:
        g = []
        for n in nets:
            g.append(ext[n] if n in ext else prefix + n)
        if master in subckts:
            sub = subckts[master]; assert len(sub["ports"]) == len(g), (master, len(sub["ports"]), len(g))
            expand(master, prefix + iname + ".", dict(zip(sub["ports"], g)))
        else:
            dev_total += 1
            for t, n in enumerate(g): term[n] += 1
            for t, n in enumerate(g): touch[n][(iname, "dgsb"[t])] += 1
topnets = collections.Counter()
for iname, nets, master in top:
    sub = subckts[master]; assert len(sub["ports"]) == len(nets), (iname, len(sub["ports"]), len(nets))
    for n in nets: topnets[n] += 1
    expand(master, iname + ".", dict(zip(sub["ports"], nets)))
P(f"Flattened: {dev_total} MOS devices, {len(term)} distinct nets.\n")
P("## Single-terminal nets (flattened, after counting every MOS terminal)\n")
single = [n for n, c in term.items() if c == 1]
P(f"Nets with exactly one device terminal: **{len(single)}**" + (": " + ", ".join(sorted(single)[:20]) if single else "") + "\n")
zero = [n for n in topnets if n not in term]
P(f"Top-level nets with no device terminal at all: **{len(zero)}**" + (": " + ", ".join(zero[:20]) if zero else "") + "\n")
# top pins
def bus(n): return re.sub(r"<\d+>$", "", n)
pins = collections.OrderedDict()
for n in topnets: pins.setdefault(bus(n), []).append(n)
P(f"## Pins of array64x64 (top-level nets): {len(topnets)} bits in {len(pins)} names\n")
P("| pin / bus | bits |\n|:--|:--|")
for b, l in pins.items(): P(f"| {b} | {len(l)} |")
# per-bus connectivity vs plan
EXP = {"HBL": ("N7", "d"), "HBLB": ("N8", "d"), "HRBL": ("N11", "d"), "HWWLL": ("N5", "g"), "HWWLR": ("N6", "g"), "HRWL": ("N10", "g"),
       "VBL": ("N5", "d"), "VBLB": ("N6", "d"), "VRBL": ("N10", "d"), "VWWLL": ("N7", "g"), "VWWLR": ("N8", "g"), "VRWL": ("N11", "g")}
P("\n## What each top-level pin bus touches in the 11t cells (per bit), against the plan\n")
P("| array pin | terminals per bit (device.terminal x count) | expected from the plan | match |\n|:--|:--|:--|:--|")
bad = []
for b, l in pins.items():
    if b in ("GND", "VDD"):
        c = collections.Counter(); [c.update(touch[n]) for n in l]; P(f"| {b} | {sum(c.values())} terminals in total (bulk, sources) | supply | - |"); continue
    sigs = [dict(touch[n]) for n in l]
    uniq = {tuple(sorted(s.items())) for s in sigs}
    # summarise first bit, check all bits identical in shape
    s0 = collections.Counter(); [s0.update({(k[0], k[1]): v}) for k, v in sigs[0].items()]
    desc = ", ".join(f"{k[0]}.{k[1]} x{v}" for k, v in sorted(s0.items()))
    e = EXP.get(b); ok = e is not None and len(s0) == 1 and list(s0)[0] == e and len(uniq) == 1 and list(s0.values())[0] == 64
    if not ok: bad.append(b)
    P(f"| {b} | {desc} | {e[0]}.{e[1]} x64 | {'yes' if ok else '**NO**'} |")
P(f"\nBuses that do not match the plan: **{', '.join(bad) if bad else 'none'}**\n")
# per-row and per-column checks
P("## Index checks\n")
rowbad, colbad = [], []
Hs = ["HBL", "HBLB", "HRBL", "HRWL", "HWWLL", "HWWLR"]; Vs = ["VBL", "VBLB", "VRBL", "VRWL", "VWWLL", "VWWLR"]
rp = subckts["row64"]["ports"]
for iname, nets, master in top:
    i = re.match(r"R<(\d+)>", iname).group(1)
    for p, n in zip(rp, nets):
        b = bus(p)
        if b in Vs and n != p: colbad.append((iname, p, n))           # V buses must pass straight through, bit for bit
        if b in Hs and not n.endswith(f"<{i}>"): rowbad.append((iname, p, n))
nR = len(top); assert nR > 0
P(f"- Row instances R<i> ({nR} checked, {nR*6} H-type port connections): H-type ports of row64 connect to a net with the same index i: {'yes' if not rowbad else 'NO, ' + str(len(rowbad)) + ' exceptions'}")
P(f"- V-bus ports ({nR*len(Vs)*64} connections checked): VBL, VBLB, VRBL, VRWL, VWWLL, VWWLR connect bit for bit to the array nets of the same name: {'yes' if not colbad else 'NO, ' + str(len(colbad)) + ' exceptions'}")
cbad = []
for iname, nets, master in subckts["row64"]["insts"]:
    k = re.match(r"I<(\d+)>", iname).group(1); pmap = dict(zip(subckts[CELL]["ports"], nets))
    for p in ("Q", "QB") + tuple(Vs):
        if pmap[p] != f"{p}<{k}>": cbad.append((iname, p, pmap[p]))
    for p in Hs + ["GND", "VDD"]:
        if pmap[p] != p: cbad.append((iname, p, pmap[p]))
nC = len(subckts["row64"]["insts"]); assert nC > 0
P(f"- Inside row64 ({nC} cell instances checked, {nC*16} connections): cell I<k> gets Q<k>, QB<k>, V*<k> and the shared H-signals, GND, VDD: {'yes' if not cbad else 'NO, ' + str(len(cbad)) + ' exceptions'}")
rm = collections.Counter()
for iname, nets, master in top[:1]:
    for p, n in zip(rp, nets):
        if bus(p) in Hs: rm[(bus(p), bus(n))] += 1
P("\nrow64 port -> array net (instance R<63> as example; the same in every instance):\n")
P("| row64 port | connected to array net | straight? |\n|:--|:--|:--|")
for (p, n), c in rm.items(): P(f"| {p} | {n}<i> | {'yes' if p == n else '**NO**'} |")
P("\nRow64 ports Q<k> and QB<k> are not ports of row64: the storage nodes of the 4096 cells are internal (reach them as R<i>.I<k>.Q).")
# ---- per-signal check: every array bus bit against the row64 port of the SAME name
P("\n## Per-signal check: array pin vs row64 port of the same name\n")
P("H signals: in each of the 64 rows R<i>, row64 port NAME must connect to array net NAME<i> (checked = 64 row connections). "
  "V signals: for each of the 64 bits j, row64 port NAME<j> must connect to array net NAME<j> in each of the 64 rows (checked = 64 bits x 64 rows = 4096 connections).\n")
P("| signal | kind | bits found in top nets | connections checked | matched | result |\n|:--|:--|:--|:--|:--|:--|")
rp_set = set(rp); allok = True
for b in Hs + Vs:
    checked = matched = 0
    bits_top = len([n for n in topnets if bus(n) == b])
    for iname, nets, master in top:
        i = re.match(r"R<(\d+)>", iname).group(1); conn = dict(zip(rp, nets))
        if b in Hs:
            checked += 1; matched += (conn.get(b) == f"{b}<{i}>")
        else:
            for j in range(64):
                port = f"{b}<{j}>"; checked += 1; matched += (port in rp_set and conn.get(port) == port)
    ok = (checked == (64 if b in Hs else 4096)) and matched == checked and bits_top == 64
    allok &= ok
    P(f"| {b} | {'H (per row)' if b in Hs else 'V (per column)'} | {bits_top} | {checked} | {matched} | {'OK' if ok else '**MISMATCH**'} |")
tot_h = 64 * 6; tot_v = 64 * 6
P(f"\nH connections checked per signal: 64 rows (6 signals x 64 = {tot_h}); V bits checked per signal: 64 (6 signals x 64 = {tot_v} bit pins, each in 64 rows). **All 12 buses match their same-name row64 port: {'YES' if allok else 'NO'}**")
res = "\n".join(rep) + "\n"
if out: open(out, "w").write(res)
print(res)
