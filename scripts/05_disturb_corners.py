#!/usr/bin/env python3
"""Block C extra: flip voltage of the one-sided disturb (row-wise, Q=1, VBL=0, HWWLL on) vs process corner and temperature (25 mV grid, 5 ns plateau)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *
VDD, T_ON, PL = 1.1, 1e-9, 5e-9
grid = [round(0.60 + 0.025 * i, 3) for i in range(21)]     # 0.60 .. 1.10
rows = []
for sec, temp in (("tt", 27), ("ff", 27), ("ss", 27), ("fs", 27), ("sf", 27), ("tt", 0), ("tt", 80), ("fs", 80), ("fs", 0), ("ff", 0)):
    b = Bench(f"disturb_corner_{sec}_{temp}", VDD, temp=temp, section=sec, tstop=T_ON + PL + 1.5e-9, maxstep=20e-12)
    b.vdc("BL0", "BL0", 0.0)
    for i, v in enumerate(grid):
        b.vpwl(f"WL{i}", f"wl{i}", 0.0, [(T_ON, v), (T_ON + PL, 0.0)])
        b.cell(f"r{i}", 1, VBL="BL0", HWWLL=f"wl{i}")
    b.run()
    d = b.load(["time"] + [f"r{i}_Q" for i in range(len(grid))])
    fin = [at(d["time"], d[f"r{i}_Q"], b.tstop - 0.1e-9) for i in range(len(grid))]
    mins = [window_min(d, f"r{i}_Q", T_ON, T_ON + PL) for i in range(len(grid))]
    fl = [f < VDD / 2 for f in fin]
    j = fl.index(True) if any(fl) else None
    rows.append((sec, temp, f"{grid[j]:.3f}" if j is not None else ">1.10", f"{grid[j-1]:.3f}" if j else "-",
                 f"{mins[grid.index(0.8)]:.3f}", f"{mins[grid.index(0.75)]:.3f}"))
txt = md_table(["corner", "T [C]", "first flipping Vwl [V] (25 mV grid)", "highest non-flip [V]", "Qmin at 0.80 V", "Qmin at 0.75 V"], rows)
print(txt); open(f"{P}/results/05_disturb_corners.md", "w").write("# Flip voltage vs corner/temperature (row-wise, Q=1, VBL=0, HWWLL on, VDD 1.1 V)\n\n" + txt + "\n")
