#!/usr/bin/env python3
"""Block H extra (plan Phase 4): underdrive sweep on COL64 / ROW64 BCAM at VDD 1.1 V, tt, 27 C, 2.5 ns evaluate window.
 (a) corruption test: stored 10..0, search 11..1 (63 mismatches): min Q of the stored 1, are all bits kept?
 (b) speed test: exactly one mismatching bit (stored 1..10, search 1..1): is the mismatch readable in the 2.5 ns window, and how long does it take?"""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import m5lib as C
from sramlib import *
from concurrent.futures import ThreadPoolExecutor
VDD = 1.1
VUS = [0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00, 1.05, 1.10]
def task(a):
    kind, orient, vu = a
    st, se = ([1] + [0] * 63, [1] * 64) if kind == "worst" else ([1] * 63 + [0], [1] * 64)
    for _ in range(3):
        try: return a, C.cam_char(orient, "bcam", f"vu_{kind}", st, se, VDD, vu=vu, extra=f"_vu{int(round(vu*1000))}")
        except RuntimeError: time.sleep(5)
    return a, None
if __name__ == "__main__":
    tasks = [(k, o, v) for k in ("worst", "single") for o in ("col", "row") for v in VUS]
    with ThreadPoolExecutor(4) as ex: res = dict(ex.map(task, tasks))
    out = [f"# Underdrive sweep on 64-cell BCAM words (VDD {VDD} V, tt, 27 C, 2.5 ns evaluate window), cell md5 {cell_version()}", "",
           "(a) corruption: stored 10..0, search 11..1 (63 mismatches). Q min = lowest Q of the stored 1 during the search; FLIP = a stored bit changed.",
           "(b) speed: one mismatching bit (stored 1..10, search 1..1) through the underdriven path; t = search wordline 50 % -> first sense output 50 %; 'none' = not readable in the window.", ""]
    rows = []
    for v in VUS:
        r = [f"{v:.2f}"]
        for o in ("col", "row"):
            w, s = res[("worst", o, v)], res[("single", o, v)]
            r += [f"{w['q1min'][0]:.3f}" + ("" if w["bits_ok"] else " FLIP"), (f"{s['t_eval']*1e12:.0f}" if s["t_eval"] else "none") + ("" if s["bits_ok"] else " (bits lost)")]
        rows.append(r)
    out += [md_table(["Vu [V]", "COL64 (a) Q min [V]", "COL64 (b) t [ps]", "ROW64 (a) Q min [V]", "ROW64 (b) t [ps]"], rows), ""]
    def edge(o, f):
        ok = [v for v in VUS if f(res[("worst", o, v)], res[("single", o, v)])]
        return (min(ok), max(ok)) if ok else None
    for o, nm in (("col", "COL64"), ("row", "ROW64")):
        lo = min([v for v in VUS if res[("single", o, v)]["t_eval"] and res[("single", o, v)]["bits_ok"]] or [None])
        hi_flip = min([v for v in VUS if not res[("worst", o, v)]["bits_ok"]] or [None])
        out.append(f"- {nm}: lowest Vu with a readable single mismatch = {lo}; lowest Vu at which the worst-case word loses a bit = {hi_flip}")
    open(f"{P}/results/08_underdrive_sweep.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
