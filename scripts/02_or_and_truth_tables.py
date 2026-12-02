#!/usr/bin/env python3
"""Block B: M2 OR (2 cells, 4 cases, both directions) and S5 AND on VBL / HBL with underdriven HWWLL / VWWLL (4 cases, both directions).
usage: 02_or_and_truth_tables.py [Vu]   (default 0.75 V)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *

VDD = 1.1
CASES = [(0, 0), (0, 1), (1, 0), (1, 1)]
T_PRE_CHECK, T_SAMPLE, T_END = 1.4e-9, T_WL_OFF - 10e-12, 3.45e-9

def build(kind, direction, vu=None, vdd=VDD):
    b = Bench(f"{kind}_{direction}" + (f"_vu{int(round(vu*1000))}" if vu else ""), vdd, tstop=3.5e-9)
    b.pre_source()
    lvl = vdd if kind == "or" else vu
    b.wl_source("WLa", "WLa", lvl); b.wl_source("WLb", "WLb", lvl)
    cap = CV if direction == "col" else CH
    for k, (a, c) in enumerate(CASES):
        L = f"L{k}"
        for tag, bit in (("a", a), ("b", c)):
            wl = f"WL{tag}"
            if kind == "or" and direction == "col":   b.cell(f"c{k}{tag}", bit, VRBL=L, HRWL=wl)    # column-wise OR: VRBL, HRWL
            elif kind == "or":                        b.cell(f"c{k}{tag}", bit, HRBL=L, VRWL=wl)    # row-wise OR: HRBL, VRWL
            elif direction == "col":                  b.cell(f"c{k}{tag}", bit, VBL=L, HWWLL=wl)    # AND on VBL, HWWLL underdriven
            else:                                     b.cell(f"c{k}{tag}", bit, HBL=L, VWWLL=wl)    # AND on HBL, VWWLL underdriven
        b.line(L, cap)
    return b

def evaluate(b, kind, vdd=VDD):
    names = ["time", "WLa"] + [n for k in range(4) for n in (f"L{k}", f"L{k}_s", f"c{k}a_Q", f"c{k}a_QB", f"c{k}b_Q", f"c{k}b_QB")]
    d = b.load(names)
    t_wl = t_cross(d, "WLa", (max(d["WLa"]) / 2), True, T_WL_ON - 0.1e-9, T_WL_ON + 0.2e-9)
    rows, allpass = [], True
    for k, (a, c) in enumerate(CASES):
        L = f"L{k}"
        v_end, v_min = at(d["time"], d[L], T_SAMPLE), window_min(d, L, T_WL_ON, T_WL_OFF)
        s_end = at(d["time"], d[f"{L}_s"], T_SAMPLE)
        low = v_end < vdd / 2
        res = (1 if low else 0) if kind == "or" else (0 if low else 1)      # OR: line falls = 1.  AND: line stays high = 1
        exp = (a | c) if kind == "or" else (a & c)
        bits_ok = all(bit_of(d, f"c{k}{t}", tt, vdd)[0] == bt for t, bt in (("a", a), ("b", c)) for tt in (T_PRE_CHECK, T_END))
        clean = (v_end < vdd / 2 and s_end > vdd / 2) if exp == (1 if kind == "or" else 0) else (v_min > 0.9 * vdd and s_end < vdd / 2)
        te = t_cross(d, f"{L}_s", vdd / 2, True, t_wl, T_WL_OFF) if low else None
        ok = (res == exp) and bits_ok and clean
        allpass &= ok
        rows.append((a, c, f"{v_end:.3f}", f"{v_min:.3f}", f"{s_end:.3f}", f"{res} (exp {exp})",
                     f"{(te - t_wl) * 1e12:.0f}" if te else "-", "yes" if bits_ok else "NO", "PASS" if ok else "FAIL"))
    return rows, allpass

HDR = ["A", "B", "line V at end of window [V]", "line V min in window [V]", "sense out [V]", "result", "t_eval [ps]", "stored bits kept", ""]

if __name__ == "__main__":
    vu = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
    out = [f"# M2 OR and S5 AND truth tables (gpdk045 tt, VDD {VDD} V, 27 C), cell md5 {cell_version()}", "",
           f"Line: PMOS precharge 480n/45n, lumped cap {CV*1e15:.0f} fF (vertical lines) / {CH*1e15:.0f} fF (horizontal lines), sense inverter 240n/120n + 2 fF.",
           f"Window: precharge until 1.0 ns, wordlines on 1.5-3.0 ns, sampled at {T_SAMPLE*1e9:.2f} ns. AND underdrive Vu = {vu:.2f} V on HWWLL / VWWLL.",
           "OR: line falls = 1. AND: line stays high = 1. t_eval = wordline 50 % to sense-inverter output 50 %.", ""]
    allp = True
    for kind, direction, title in (("or", "col", "M2 column-wise OR (2 cells on VRBL, HRWL of both raised)"),
                                   ("or", "row", "M2 row-wise OR (2 cells on HRBL, VRWL of both raised)"),
                                   ("and", "col", f"S5 AND on VBL (2 cells, HWWLL of both at {vu:.2f} V)"),
                                   ("and", "row", f"S5 AND on HBL (2 cells, VWWLL of both at {vu:.2f} V)")):
        b = build(kind, direction, vu if kind == "and" else None); b.run()
        rows, ap = evaluate(b, kind); allp &= ap
        out += [f"## {title}", f"run: {b.rundir}", "", md_table(HDR, rows), f"=> {'ALL 4 CASES PASS' if ap else 'FAIL'}", ""]
    # underdrive sweep for AND
    sw = []
    for v in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90):
        r = []
        for direction in ("col", "row"):
            b = build("and", direction, v); b.run(); rows, ap = evaluate(b, "and")
            tmax = max([float(x[6]) for x in rows if x[6] != "-"] or [0])
            r += ["PASS" if ap else "FAIL", f"{tmax:.0f}"]
        sw.append([f"{v:.2f}"] + r)
    out += ["## AND vs underdrive voltage (all 4 cases must pass; slowest discharge in the window)", "",
            md_table(["Vu [V]", "AND on VBL", "slowest t_eval [ps]", "AND on HBL", "slowest t_eval [ps]"], sw), "",
            f"OVERALL (OR x2 and AND x2 at Vu = {vu:.2f} V): {'ALL PASS' if allp else 'FAILURES'}"]
    open(f"{P}/results/02_or_and_truth_tables.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out))
