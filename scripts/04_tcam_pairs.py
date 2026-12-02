#!/usr/bin/env python3
"""Block E (S4): TCAM digit = pair of adjacent cells (D16): 0 = (Q1,Q2)=(0,0), 1 = (1,1), X = (1,0). Both directions, 3 states x 2 search values = 6 cases each.
Scheme: search 1 -> cell 1: HWWLL (col-wise) / VWWLL (row-wise) at the underdrive Vu, nothing else; mismatch iff Q1 = 0 (VBL / HBL path).
        search 0 -> cell 2: HRWL (col-wise) / VRWL (row-wise) at VDD, nothing else; mismatch iff Q2 = 1 (VRBL / HRBL path).
Match = both match lines of the pair stay high.  Two cycles in one run: cycle 0 = search 1, cycle 1 = search 0.   usage: 04_tcam_pairs.py [Vu]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *

VDD = 1.1
STATES = {"0": (0, 0), "1": (1, 1), "X": (1, 0)}
EXPECT = {("0", 1): "mismatch", ("0", 0): "match", ("1", 1): "match", ("1", 0): "mismatch", ("X", 1): "match", ("X", 0): "match"}
VBL_OR_HBL = {"col": ("VBL", "VRBL"), "row": ("HBL", "HRBL")}

def build(direction, vu, vdd=VDD):
    b = Bench(f"tcam_{direction}_vu{int(round(vu*1000))}", vdd, tstop=7.5e-9)
    b.pre_source(2)
    b.wl_source("S1", "S1", vu, cycles=(0,))          # search 1
    b.wl_source("S0", "S0", vdd, cycles=(1,))         # search 0
    cap = CV if direction == "col" else CH
    for k, (name, (q1, q2)) in enumerate(STATES.items()):
        b.line(f"TLa{k}", cap); b.line(f"TLb{k}", cap)
        if direction == "col":
            b.cell(f"p{k}c1", q1, VBL=f"TLa{k}", VRBL=f"TLb{k}", HWWLL="S1")
            b.cell(f"p{k}c2", q2, VBL=f"TLa{k}", VRBL=f"TLb{k}", HRWL="S0")
        else:
            b.cell(f"p{k}c1", q1, HBL=f"TLa{k}", HRBL=f"TLb{k}", VWWLL="S1")
            b.cell(f"p{k}c2", q2, HBL=f"TLa{k}", HRBL=f"TLb{k}", VRWL="S0")
    return b

def evaluate(b, direction, vdd=VDD):
    names = ["time"] + [f"TL{x}{k}{s}" for k in range(3) for x in "ab" for s in ("", "_s")] + [f"p{k}c{c}_{q}" for k in range(3) for c in (1, 2) for q in ("Q", "QB")]
    d = b.load(names)
    rows, allpass = [], True
    bits_ok = all(bit_of(d, f"p{k}c{c}", tt, vdd)[0] == STATES[n][c - 1] for k, n in enumerate(STATES) for c in (1, 2) for tt in (1.4e-9, 3.45e-9, 5.4e-9, 7.45e-9))
    allpass &= bits_ok
    for cyc, S in ((0, 1), (1, 0)):
        off = cyc * TCYC
        tsamp = off + T_WL_OFF - 10e-12
        t_wl = off + T_WL_ON + TR / 2
        for k, n in enumerate(STATES):
            info = {}
            for x in "ab":
                nn = f"TL{x}{k}"
                info[x] = (at(d["time"], d[nn], tsamp), window_min(d, nn, off + T_WL_ON, off + T_WL_OFF), at(d["time"], d[nn + "_s"], tsamp),
                           t_cross(d, nn + "_s", vdd / 2, True, t_wl, off + T_WL_OFF))
            match = all(info[x][0] > vdd / 2 for x in "ab")
            exp = EXPECT[(n, S)]
            clean = all(info[x][1] > 0.9 * vdd and info[x][2] < vdd / 2 for x in "ab") if exp == "match" else any(info[x][0] < vdd / 2 and info[x][2] > vdd / 2 for x in "ab")
            ok = (("match" if match else "mismatch") == exp) and clean
            allpass &= ok
            falling = [x for x in "ab" if info[x][0] < vdd / 2]
            tev = [info[x][3] - t_wl for x in falling if info[x][3]]
            rows.append((n, "".join(map(str, STATES[n])), S, f"{info['a'][0]:.3f} / {info['a'][1]:.3f}", f"{info['b'][0]:.3f} / {info['b'][1]:.3f}",
                         "match" if match else "mismatch", exp, ("+".join(VBL_OR_HBL[direction][0 if x == "a" else 1] for x in falling) or "-"),
                         f"{min(tev)*1e12:.0f}" if tev else "-", "PASS" if ok else "FAIL"))
    return rows, allpass, bits_ok

if __name__ == "__main__":
    vu = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
    out = [f"# S4 TCAM pairs (gpdk045 tt, VDD {VDD} V, 27 C), cell md5 {cell_version()}", "",
           f"Digit = 2 adjacent cells (Q1,Q2): 0 = 00, 1 = 11, X = 10 (D16). Search 1: cell 1 only, underdrive Vu = {vu:.2f} V on HWWLL (col-wise) / VWWLL (row-wise). Search 0: cell 2 only, HRWL (col-wise) / VRWL (row-wise) at VDD.",
           "Match = both match lines of the pair stay high. Entries: end of window / minimum during window [V]. t_eval = search wordline 50 % to sense-inverter output 50 % of the fastest falling line.",
           f"Cycle 0 (0-4 ns) = search 1, cycle 1 (4-8 ns) = search 0; window sampled 10 ps before the wordline falls.", ""]
    allp = True
    for direction, title in (("col", "Column-wise TCAM pair (cells in two rows of one column; lines VBL / VRBL)"), ("row", "Row-wise TCAM pair (cells in two columns of one row; lines HBL / HRBL)")):
        b = build(direction, vu); b.run(); rows, ap, bits_ok = evaluate(b, direction); allp &= ap
        out += [f"## {title}", f"run: {b.rundir}", "",
                md_table(["stored digit", "(Q1,Q2)", "search", f"{VBL_OR_HBL[direction][0]} end / min", f"{VBL_OR_HBL[direction][1]} end / min", "result", "expected", "line(s) that fell", "t_eval [ps]", ""], rows),
                f"stored bits unchanged after both searches: {'yes (6 of 6)' if bits_ok else 'NO'}", f"=> {'ALL 6 CASES PASS' if ap else 'FAIL'}", ""]
    out.append(f"OVERALL: {'ALL PASS' if allp else 'FAILURES'}")
    open(f"{P}/results/04_tcam_pairs.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out))
