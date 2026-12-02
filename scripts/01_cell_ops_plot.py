#!/usr/bin/env python3
"""Presentation figure for M1: 11T cell write / hold / read sequence.
usage: 01_cell_ops_plot.py <sramsim run dir> <out.png> [vdd]   (reads <run>/rerun/psf/tran.tran.tran)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from psfascii import read_tran

run, out = sys.argv[1], sys.argv[2]
vdd = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
T = 2.0  # ns per slot
ops = ["w0r","hold","rr","rc","w1r","hold","rr","rc","w0c","hold","rr","rc","w1c","hold","rr","rc","w0r","hold","rr","rc"]
label = {"w0r": "W0\nrow", "w1r": "W1\nrow", "w0c": "W0\ncol", "w1c": "W1\ncol", "hold": "Hold", "rr": "R\nrow", "rc": "R\ncol"}
d = read_tran(os.path.join(run, "rerun/psf/tran.tran.tran"))
t = [x * 1e9 for x in d["time"]]
BLUE, VERM, GREEN, PURP, ORNG, SKY, GREY = "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#555555"
panels = [  # (ylabel, [(signal, colour, style, legend label)])
    ("Row write\nwordline [V]",    [("HWWLL", BLUE, "-", "HWWLL (= HWWLR)")]),
    ("Column write\nwordline [V]", [("VWWLL", VERM, "-", "VWWLL (= VWWLR)")]),
    ("Read\nwordlines [V]",        [("HRWL", GREEN, "-", "HRWL (row read)"), ("VRWL", PURP, "-", "VRWL (column read)")]),
    ("Row-write\nbitlines [V]",    [("VBL", BLUE, "-", "VBL"), ("VBLB", ORNG, "--", "VBLB")]),
    ("Column-write\nbitlines [V]", [("HBL", VERM, "-", "HBL"), ("HBLB", SKY, "--", "HBLB")]),
    ("Precharge\nPRE (active low) [V]", [("PRE", GREY, "-", "PRE")]),
    ("Read lines [V]",             [("VRBL", GREEN, "-", "VRBL (row read)"), ("HRBL", PURP, "-", "HRBL (column read)")]),
    ("Cell nodes [V]",             [("Q", BLUE, "-", "Q"), ("QB", VERM, "--", "QB")]),
]
plt.rcParams.update({"font.size": 16, "axes.linewidth": 1.4})
fig, axes = plt.subplots(len(panels), 1, sharex=True, figsize=(20, 14.5), facecolor="white")
n = len(ops)
for ax, (yl, sigs) in zip(axes, panels):
    ax.set_facecolor("white")
    for s in range(n):
        if s % 2 == 0:
            ax.axvspan(s * T, (s + 1) * T, color="#F0F0F0", lw=0, zorder=0)
    for name, c, ls, lab in sigs:
        ax.plot(t, d[name], color=c, ls=ls, lw=3.2, label=lab, zorder=3)
    if yl.startswith("Read lines"):
        ax.axhline(vdd / 2, color="k", ls=":", lw=1.0, zorder=2)
        ax.text(0.3, vdd / 2 + 0.04, "VDD/2 sense level", va="bottom", fontsize=15)
    ax.set_ylim(-0.15, vdd * 1.18)
    ax.set_yticks([0, vdd])
    ax.set_yticklabels(["0", f"{vdd:g}"])
    ax.set_ylabel(yl, rotation=0, ha="right", va="center", fontsize=15, labelpad=10)
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=15, handlelength=2.2)
    ax.grid(axis="x", color="#BBBBBB", lw=0.5, alpha=0.7, zorder=1)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
ax0 = axes[0]
for s, op in enumerate(ops):
    ax0.text((s + 0.5) * T, vdd * 1.18 + 0.05, label[op], ha="center", va="bottom", fontsize=15,
             fontweight="bold" if op.startswith("w") else "normal", clip_on=False)
axes[-1].set_xlim(0, n * T)
axes[-1].set_xlabel("time [ns]   (one operation per 2 ns slot)", fontsize=17)
fig.suptitle("11T SRAM cell (sram11t/11t_cell): write, hold and read in both directions\n"
             f"gpdk045, tt, VDD = {vdd:g} V, 27 °C, 10 fF on each read line      W = write, R = read",
             fontsize=20, fontweight="bold", y=0.998)
fig.tight_layout(rect=(0, 0, 0.89, 0.945))
fig.savefig(out, dpi=110, facecolor="white")
print("saved", out)
