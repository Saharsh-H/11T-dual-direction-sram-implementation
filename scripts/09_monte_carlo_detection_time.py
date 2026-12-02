#!/usr/bin/env python3
"""Distribution of the single-mismatch detection time in the Monte Carlo runs (word B: line falls through VDD/2, measured from the search wordline 50 % rise at 1.51 ns).
Reads the saved psf files (50 ps strobe). 'no crossing' = the line was still above VDD/2 when the search pulse ended at 4.0 ns."""
import sys, os, glob, statistics
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *
SETS = [("COL64 BCAM mc, 27 C (1000 runs)", "mc_col64_m1000_27"), ("COL64 BCAM mc, 80 C (1000 runs)", "mc_col64_m1000_80"),
        ("ROW64 BCAM mc, 27 C (200 runs)", "mc_row64_bcam_mc_x200"), ("COL64 TCAM mc, 27 C (200 runs)", "mc_col64_tcam_mc_x200"), ("COL64 BCAM fs + mismatch, 27 C (200 runs)", "mc_col64_bcam_fs_x200")]
VDD, T0 = 1.1, 1.5e-9 + TR / 2
rows = []
for label, pre in SETS:
    ts, nocross = [], 0
    for rd in sorted(glob.glob(f"{P}/sim/{pre}_s*/run_*")):
        for f in sorted(glob.glob(rd + "/psf/mc1-*_tran.tran.tran")):
            d = read_tran(f, ["time", "LaB"])
            c = crossings(d["time"], d["LaB"], VDD / 2, False, T0, 4.0e-9)
            if c: ts.append(c[0] - T0)
            else: nocross += 1
    ts.sort(); n = len(ts) + nocross
    q = lambda p: ts[min(len(ts) - 1, int(p * len(ts)))]
    rows.append([label, n, f"{statistics.mean(ts)*1e12:.0f}", f"{statistics.stdev(ts)*1e12:.0f}", f"{q(0.5)*1e12:.0f}", f"{q(0.99)*1e12:.0f}", f"{ts[-1]*1e12:.0f}", nocross])
out = ["# Single-mismatch detection time in the Monte Carlo runs (word B, 63 stored 1s fight the discharge)", "",
       "t = search wordline 50 % rise to the match line crossing VDD/2 (falling). Window = 2.5 ns search pulse (wordline off at 4.0 ns). Crossing times are quantised by the 50 ps output strobe.", "",
       md_table(["set", "runs", "mean [ps]", "sigma [ps]", "median [ps]", "99th percentile [ps]", "slowest that crossed [ps]", "no crossing in 2.5 ns"], rows)]
open(f"{P}/results/09_monte_carlo_detection_time.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
