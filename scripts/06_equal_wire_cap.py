#!/usr/bin/env python3
"""F2: M4 read and OR at 1.1 V with EQUAL lumped wire cap on both directions (6, 13 and 20 fF), to see whether row-wise and column-wise agree."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import m4lib as M
from sramlib import *
from concurrent.futures import ThreadPoolExecutor
VDD = 1.1
CAPS = [6e-15, 13e-15, 20e-15]
CASES = [("col", "read"), ("row", "read"), ("col", "or"), ("row", "or")]
def task(a):
    kind, o, p, c = a
    for _ in range(3):
        try: return a, (M.run_dis if kind == "dis" else M.run_leak)(o, p, VDD, cap=c)
        except RuntimeError: time.sleep(5)
    return a, None
if __name__ == "__main__":
    tasks = [(k, o, p, c) for c in CAPS for o, p in CASES for k in ("dis", "leak")]
    with ThreadPoolExecutor(4) as ex: res = dict(ex.map(task, tasks))
    names = {("col", "read"): "Row-wise read (COL64, VRBL)", ("row", "read"): "Column-wise read (ROW64, HRBL)", ("col", "or"): "Column-wise OR (COL64, VRBL)", ("row", "or"): "Row-wise OR (ROW64, HRBL)"}
    out = [f"# F2: read and OR at {VDD} V with equal wire capacitance on both directions (gpdk045 tt, 27 C), cell md5 {cell_version()}", "",
           "Same method as results/06_line_read_or_nominal.md; only the lumped wire cap on the sensed line is changed (it comes on top of the 64 cells' drain capacitance, the precharge PMOS and the sense inverter).", ""]
    summ = []
    for c in CAPS:
        rows = []; f = {}
        for o, p in CASES:
            r = res[("dis", o, p, c)]["p2"]; lk = res[("leak", o, p, c)]["p1"]
            f[(o, p)] = (r["f"], r["E"], r["t_eval"], r["t_pre"])
            rows.append([names[(o, p)], f"{r['t_eval']*1e12:.0f}", f"{r['t_pre']*1e12:.0f}", f"{r['f']/1e6:.0f}", f"{r['E']*1e15:.2f}", "PASS" if lk["ok"] else "FAIL"])
        out += [f"## Wire cap {c*1e15:.0f} fF on both directions", "", md_table(["operation", "t_eval [ps]", "t_pre [ps]", "f [MHz]", "E per bit [fJ]", "leakage case"], rows), ""]
        for p in ("read", "or"):
            fr, er = f[("col", p)][0], f[("col", p)][1]; fc, ec = f[("row", p)][0], f[("row", p)][1]
            summ.append([f"{c*1e15:.0f}", p, f"{fc/1e6:.0f} / {fr/1e6:.0f}", f"{(fc/fr-1)*100:+.1f} %", f"{ec*1e15:.2f} / {er*1e15:.2f}", f"{(ec/er-1)*100:+.1f} %"])
    out += ["## Summary: ROW64 (column-wise) relative to COL64 (row-wise) at equal cap", "", md_table(["wire cap [fF]", "operation", "f ROW64 / COL64 [MHz]", "f difference", "E ROW64 / COL64 [fJ]", "E difference"], summ)]
    open(f"{P}/results/06_equal_wire_cap.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
