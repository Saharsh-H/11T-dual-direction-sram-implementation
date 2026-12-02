#!/usr/bin/env python3
"""Block G (S1): VDD sweep 0.7 .. 1.1 V (0.1 V steps) + 1.2 V ('above nominal') for read and OR, both directions; figure like the paper's Fig. 3 / Fig. 4."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(__file__))
import m4lib as M
from sramlib import *
from concurrent.futures import ThreadPoolExecutor

VOLTS = [0.7, 0.8, 0.9, 1.0, 1.1, 1.2]
CASES = [("col", "read", "Row-wise read (COL64)"), ("row", "read", "Column-wise read (ROW64)"),
         ("col", "or", "Column-wise logic = OR (COL64)"), ("row", "or", "Row-wise logic = OR (ROW64)")]

def task(a):
    kind, orient, op, v = a
    err = ""
    for attempt in range(3):
        try:
            return a, (M.run_dis if kind == "dis" else M.run_leak)(orient, op, v)
        except RuntimeError as e:
            err = str(e)[-300:]; time.sleep(5)
    return a, {"error": err}

def plot(res, out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 16, "axes.labelsize": 18, "axes.titlesize": 19, "xtick.labelsize": 16, "ytick.labelsize": 16, "legend.fontsize": 15, "axes.linewidth": 1.4})
    sty = {("col", "read"): "#0072B2", ("row", "read"): "#D55E00", ("col", "or"): "#0072B2", ("row", "or"): "#D55E00"}
    fig, axs = plt.subplots(1, 2, figsize=(18, 7.6), facecolor="white")
    for ax, key, yl, title in ((axs[0], "f", "frequency [MHz]", "(a) Frequency"), (axs[1], "E", "energy per bit [fJ]", "(b) Energy per bit")):
        ax.axvspan(1.1, 1.25, color="#EEEEEE", lw=0); ax.axvline(1.1, color="#777777", ls=":", lw=1.8)
        for orient, op, lab in CASES:
            xs = [v for v in VOLTS if res.get((orient, op, v))]
            ys = [res[(orient, op, v)][key] * (1e-6 if key == "f" else 1e15) for v in xs]
            c = sty[(orient, op)]
            if op == "read": ax.plot(xs, ys, color=c, ls="-", marker="o", lw=4, ms=17, label=lab, mfc=c, alpha=0.55, zorder=2)
            else:            ax.plot(xs, ys, color="black", ls=(0, (3, 2)), marker="s", lw=2, ms=9, label=lab, mfc="white", mec=c, mew=2.6, zorder=3)
        ax.set_xlabel("VDD [V]"); ax.set_ylabel(yl); ax.set_title(title, fontweight="bold", loc="left")
        ax.set_xlim(0.65, 1.25); ax.set_xticks(VOLTS); ax.set_ylim(bottom=0); ax.grid(alpha=0.3)
        ax.text(1.175, ax.get_ylim()[1] * 0.04, "1.2 V:\nabove\nnominal", ha="center", fontsize=15, color="#444444")
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    axs[0].legend(frameon=False, loc="upper left")
    axs[1].text(0.68, axs[1].get_ylim()[1] * 0.03, "read and OR overlap\n(within 0.1 %)", fontsize=15, color="#333333", va="bottom")
    fig.suptitle("11T SRAM, 64-cell lines: read and logic (OR) vs supply voltage\n"
                 "gpdk045 tt, 27 C. COL64 line 6 fF, ROW64 line 20 fF (the 2x gap is this wire-cap assumption)", fontsize=19, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.9)); fig.savefig(out, dpi=130, facecolor="white")

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--replot":
    import csv as _csv
    rs = {(r["orient"], r["op"], float(r["vdd"])): {"f": float(r["f_MHz"]) * 1e6, "E": float(r["E_fJ"]) * 1e-15} for r in _csv.DictReader(open(f"{P}/results/07_vdd_sweep.csv"))}
    plot(rs, f"{P}/results/07_vdd_sweep.png"); sys.exit(0)
if __name__ == "__main__":
    tasks = [("dis", o, p, v) for v in VOLTS for o, p, _ in CASES] + [("leak", o, p, v) for v in VOLTS for o, p, _ in CASES]
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        done = dict(ex.map(task, tasks))
    wall = time.time() - t0
    res, leak, rows, csv, lrows = {}, {}, [], ["op,orient,vdd,t_eval_ps,t_pre_ps,f_MHz,E_fJ,E_vdd_fJ,bits_ok,leak_pass"], []
    for v in VOLTS:
        for orient, op, lab in CASES:
            r, l = done[("dis", orient, op, v)], done[("leak", orient, op, v)]
            lk = l.get("p1", {})
            if "error" in r or r.get("p2") is None or "f" not in r["p2"]:
                rows.append([f"{v:.1f}", lab, "no result"] + [""] * 6); continue
            p = r["p2"]; res[(orient, op, v)] = p
            rows.append([f"{v:.1f}" + (" (above nominal)" if v > 1.1 else ""), lab, f"{p['t_eval']*1e12:.0f}", f"{p['t_pre']*1e12:.0f}", f"{p['f']/1e6:.0f}", f"{p['E']*1e15:.2f}",
                         f"{p['line_at_off']:.2f}", "yes" if p["bits_ok"] else "NO", "PASS" if lk.get("ok") else "FAIL"])
            csv.append(f"{op},{orient},{v},{p['t_eval']*1e12:.2f},{p['t_pre']*1e12:.2f},{p['f']/1e6:.1f},{p['E']*1e15:.3f},{p['E_vdd']*1e15:.3f},{p['bits_ok']},{lk.get('ok')}")
    out = [f"# S1: VDD sweep, read and OR (gpdk045 tt, 27 C), cell md5 {cell_version()}", "",
           "Same cases and definitions as results/06_line_read_or_nominal.md (tight self-timed cycle; E = net energy of all sources from wordline 50 % rise until the line is back at 95 % VDD).",
           "Pass-1 windows grow at low VDD (x (1.1/VDD)^2). 1.2 V is above the 1.1 V nominal of the devices. Last column: leakage worst case (line must stay above 0.9 VDD, sense output must not toggle, all bits kept) for the same VDD.",
           f"Wall time for {len(tasks)} sweeps runs (4 in parallel): {wall:.0f} s.", "",
           md_table(["VDD [V]", "operation", "t_eval [ps]", "t_pre [ps]", "f [MHz]", "E per bit [fJ]", "line at wordline-off [V]", "bits kept", "leakage case"], rows)]
    open(f"{P}/results/07_vdd_sweep.md", "w").write("\n".join(out) + "\n"); open(f"{P}/results/07_vdd_sweep.csv", "w").write("\n".join(csv) + "\n")
    res2 = {k: {"f": v["f"], "E": v["E"]} for k, v in res.items()}
    plot(res2, f"{P}/results/07_vdd_sweep.png")
    print("\n".join(out))
