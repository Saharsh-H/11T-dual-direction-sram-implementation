#!/usr/bin/env python3
"""M1 cross-check. usage: 01_cell_ops_check.py <sramsim run dir> <manual run dir> [vdd]
1. Recompute the sramsim PASS/FAIL per slot from the standalone psfascii re-run (<run>/rerun/psf).
2. Compare row-wise write of sramsim (slots 0 and 4) with the manual testbench (HWWL pulses).
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from psfascii import read_tran, at, crossings

run, man = sys.argv[1], sys.argv[2]
vdd = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
T = 2e-9
ops = ["w0r","hold","rr","rc","w1r","hold","rr","rc","w0c","hold","rr","rc","w1c","hold","rr","rc","w0r","hold","rr","rc"]
d = read_tran(os.path.join(run, "rerun/psf/tran.tran.tran"))
t = d["time"]
print("== 1. independent slot check from standalone psfascii re-run (sample at 0.97 T)")
print(f"{'slot':>4} {'op':<5} {'Q':>7} {'QB':>7} {'VRBL':>7} {'HRBL':>7}  result")
q, allok = None, True
for s, op in enumerate(ops):
    ts = (s + 0.97) * T
    Q, QB, V, H = (at(t, d[n], ts) for n in ("Q", "QB", "VRBL", "HRBL"))
    bq = 1 if Q > vdd/2 else 0
    exp = 1 if op.startswith("w1") else 0 if op.startswith("w0") else q
    ok = exp is None or (bq == exp and (QB > vdd/2) != (Q > vdd/2))
    if op == "rr" and exp is not None: ok = ok and ((V < vdd/2) == (exp == 1))
    if op == "rc" and exp is not None: ok = ok and ((H < vdd/2) == (exp == 1))
    allok &= ok
    print(f"{s:>4} {op:<5} {Q:7.3f} {QB:7.3f} {V:7.3f} {H:7.3f}  {'OK' if ok else 'FAIL'}")
    q = exp if exp is not None else bq
print("independent check:", "ALL SLOTS PASS" if allok else "FAIL")

print("\n== 2. row-wise write: sramsim vs manual 11t_cell_tb_wr")
def write_delay(t, wl, qq, wl_rise_after, window, rising_q):
    w = crossings(t, wl, vdd/2, True, wl_rise_after, wl_rise_after + 1.6e-9)[0]
    c = crossings(t, qq, vdd/2, rising_q, w, w + window)
    return w, (c[0] - w if c else None)
rows = []
print(f"sramsim initial Q (DC, t=0) = {d['Q'][0]:.3f} V  -> slot 0 w0r {'flips Q' if d['Q'][0] > vdd/2 else 'does not flip Q'}")
for label, wl, a, rq in (("sramsim w0r row (slot 0)", "HWWLL", 0*T, False), ("sramsim w1r row (slot 4)", "HWWLL", 4*T, True),
                         ("sramsim w0c col (slot 8)", "VWWLL", 8*T, False), ("sramsim w1c col (slot 12)", "VWWLL", 12*T, True),
                         ("sramsim w0r row (slot 16)", "HWWLL", 16*T, False)):
    w, dly = write_delay(d["time"], d[wl], d["Q"], a, 1.2e-9, rq)
    rows.append((label, w, dly))
m = read_tran(os.path.join(man, "psf/tran.tran.tran"))
for label, a, rq in (("manual 1st write 1", 0.0, True), ("manual 2nd write 0", 3.5e-9, False), ("manual 3rd write 1", 6.5e-9, True)):
    w, dly = write_delay(m["time"], m["HWWL"], m["Q"], a, 1.2e-9, rq)
    rows.append((label, w, dly))
print(f"{'case':<24} {'WL 50% rise (ns)':>17} {'WL->Q 50% (ps)':>15}")
for label, w, dly in rows:
    print(f"{label:<24} {w*1e9:17.3f} {('%.1f' % (dly*1e12)) if dly is not None else 'no flip':>15}")
print("\nmanual: Q at hold points (VBL changes with HWWL low):")
for tx, exp in ((0.9e-9, 0), (2.9e-9, 1), (3.9e-9, 1), (5.9e-9, 0), (6.9e-9, 0), (9.9e-9, 1)):
    v = at(m["time"], m["Q"], tx)
    print(f"  t={tx*1e9:5.2f} ns  Q={v:6.3f}  expected {exp}  {'OK' if (v > vdd/2) == bool(exp) else 'FAIL'}")
