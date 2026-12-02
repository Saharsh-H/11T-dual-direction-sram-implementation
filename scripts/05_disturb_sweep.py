#!/usr/bin/env python3
"""Block C: one-sided disturb sweep. Q=1, bitline held at 0 V by an ideal source, only the L write wordline on.
Row-wise: VBL=0, HWWLL on.  Column-wise twin: HBL=0, VWWLL on.  Extra polarity: Q=0 with the bitline held at VDD.
Sweep 0.40..1.10 V in 50 mV (plateau 5 ns), then a 5 mV refinement around the flip with a 20 ns plateau."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *

VDD = 1.1
T_ON = 1e-9

def build(name, volts, plateau):
    b = Bench(name, VDD, tstop=T_ON + plateau + 1.5e-9, maxstep=20e-12)
    b.vdc("BL0", "BL0", 0.0)
    for dr in ("row", "col"):
        for pol in ("Q1", "Q0"):
            for i, v in enumerate(volts):
                cn = f"{dr[0]}{pol}{i}"
                b.vpwl(f"WL_{cn}", f"wl_{cn}", 0.0, [(T_ON, v), (T_ON + plateau, 0.0)])
                bl = "BL0" if pol == "Q1" else "VDD"
                if dr == "row":
                    b.cell(cn, 1 if pol == "Q1" else 0, VBL=bl, HWWLL=f"wl_{cn}")
                else:
                    b.cell(cn, 1 if pol == "Q1" else 0, HBL=bl, VWWLL=f"wl_{cn}")
    return b

def analyse(b, volts, plateau):
    names = ["time"] + [f"{d}{p}{i}_{n}" for d in "rc" for p in ("Q1", "Q0") for i in range(len(volts)) for n in ("Q", "QB")]
    d = b.load(names)
    t1, t2, tend = T_ON, T_ON + plateau, b.tstop - 0.1e-9
    res = {}
    for dr in "rc":
        for pol in ("Q1", "Q0"):
            rows = []
            for i, v in enumerate(volts):
                cn = f"{dr}{pol}{i}"
                if pol == "Q1":
                    ext = window_min(d, f"{cn}_Q", t1, t2); fin = at(d["time"], d[f"{cn}_Q"], tend); flip = fin < VDD / 2
                else:
                    ext = window_max(d, f"{cn}_Q", t1, t2); fin = at(d["time"], d[f"{cn}_Q"], tend); flip = fin > VDD / 2
                rows.append((v, ext, fin, flip))
            res[(dr, pol)] = rows
    return res

def first_flip(rows):
    flips = [r[3] for r in rows]
    if not any(flips):
        return None
    i = flips.index(True)
    assert all(flips[i:]), "non-monotonic flip pattern"
    return i

if __name__ == "__main__":
    coarse = [round(0.40 + 0.05 * i, 2) for i in range(15)]
    b = build("disturb_coarse", coarse, 5e-9); b.run()
    res = analyse(b, coarse, 5e-9)
    out = [f"# One-sided disturb sweep (gpdk045 tt, VDD {VDD} V, 27 C), cell md5 {b.cellmd5}", f"run: {b.rundir}", ""]
    rows = []
    for k, v in enumerate(coarse):
        r = [f"{v:.2f}"]
        for dr, pol in (("r", "Q1"), ("c", "Q1"), ("r", "Q0"), ("c", "Q0")):
            _, ext, fin, flip = res[(dr, pol)][k]
            r.append(f"{ext:.3f} / {fin:.3f} {'FLIP' if flip else 'ok'}")
        rows.append(r)
    out += ["Coarse sweep, 5 ns plateau. Entries: extreme of Q during the pulse / final Q after the wordline falls.",
            "Q1 columns: Q min (bitline at 0 V). Q0 columns: Q max (bitline at VDD).", "",
            md_table(["Vwl [V]", "row Q=1, VBL=0", "col Q=1, HBL=0", "row Q=0, VBL=VDD", "col Q=0, HBL=VDD"], rows), ""]
    summary = {}
    for (dr, pol), label in ((("r", "Q1"), "row Q=1 (VBL=0, HWWLL)"), (("c", "Q1"), "col Q=1 (HBL=0, VWWLL)"),
                             (("r", "Q0"), "row Q=0 (VBL=VDD, HWWLL)"), (("c", "Q0"), "col Q=0 (HBL=VDD, VWWLL)")):
        i = first_flip(res[(dr, pol)])
        if i is None:
            summary[label] = "no flip up to 1.10 V"; continue
        lo = coarse[i - 1] if i > 0 else coarse[0] - 0.05
        fine = [round(lo + 0.005 * j, 3) for j in range(1, 11)]
        bf = build(f"disturb_fine_{dr}{pol}", fine, 20e-9); bf.run()
        rf = analyse(bf, fine, 20e-9)[(dr, pol)]
        j = first_flip(rf)
        out.append(f"Refinement {label}: 5 mV steps {fine[0]:.3f}..{fine[-1]:.3f} V, 20 ns plateau: " +
                   ", ".join(f"{v:.3f}:{'F' if f else '-'}" for v, _, _, f in rf) + f"   (run {bf.rundir})")
        summary[label] = f"flips at {fine[j]:.3f} V (highest non-flip {fine[j-1] if j else lo:.3f} V)" if j is not None else f"flips between {fine[-1]:.3f} and {coarse[i]:.2f} V"
        if (dr, pol) == ("r", "Q1"):
            qmin_at = {v: e for v, e, _, _ in rf}
    out += ["", "Flip voltages:"] + [f"- {k}: {v}" for k, v in summary.items()]
    open(f"{P}/results/05_disturb_sweep.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out))
