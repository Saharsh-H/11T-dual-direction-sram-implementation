#!/usr/bin/env python3
"""Block D: M3 3x3 BCAM, both directions, search 110, stored patterns from the checklist.
Column-wise: rows [1 1 1],[0 1 1],[1 0 1]; search bit r on row r: 1 -> HWWLL = Vu, 0 -> HRWL = VDD; match lines VBL_c and VRBL_c per column.
Row-wise:    rows [1 0 1],[1 1 0],[1 1 1]; search bit c on column c: 1 -> VWWLL = Vu, 0 -> VRWL = VDD; match lines HBL_r and HRBL_r per row.
A column (row) matches only if both its match lines stay high.   usage: 03_bcam_3x3.py [Vu]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *

VDD = 1.1
SEARCH = [1, 1, 0]
STORED = {"col": [[1, 1, 1], [0, 1, 1], [1, 0, 1]], "row": [[1, 0, 1], [1, 1, 0], [1, 1, 1]]}
# stored vector of every match-line pair (columns for col-wise, rows for row-wise), from the plan's stored rows
VECTORS = {"col": [[STORED["col"][r][c] for r in range(3)] for c in range(3)], "row": [list(r) for r in STORED["row"]]}
# speed test: one underdriven-path-only mismatch each (search 1 vs stored 0), one full-drive-only mismatch, one match
SPEED = [[1, 0, 0], [0, 1, 0], [1, 1, 1], [1, 1, 0]]
T_SAMPLE, T_CHK0, T_END, T_WL = T_WL_OFF - 10e-12, 1.4e-9, 3.45e-9, T_WL_ON + TR / 2

def stored_matrix(direction, vecs):
    return [[vecs[c][r] for c in range(len(vecs))] for r in range(3)] if direction == "col" else [list(v) for v in vecs]

def build(direction, vu, vdd=VDD, vecs=None, tag=""):
    vecs = vecs or VECTORS[direction]; n = len(vecs); M = stored_matrix(direction, vecs)
    b = Bench(f"bcam{tag}_{direction}_vu{int(round(vu*1000))}", vdd, tstop=3.5e-9)
    b.pre_source()
    cap = CV if direction == "col" else CH
    for i, s in enumerate(SEARCH):
        b.wl_source(f"SL{i}", f"SL{i}", vu if s == 1 else vdd)
    for k in range(n):
        b.line(f"MLa{k}", cap); b.line(f"MLb{k}", cap)
    for r in range(3 if direction == "col" else n):
        for c in range(n if direction == "col" else 3):
            bit = M[r][c]
            if direction == "col":     # lines per column c, search per row r
                conn = dict(VBL=f"MLa{c}", VRBL=f"MLb{c}")
                conn.update(HWWLL=f"SL{r}") if SEARCH[r] == 1 else conn.update(HRWL=f"SL{r}")
            else:                      # lines per row r, search per column c
                conn = dict(HBL=f"MLa{r}", HRBL=f"MLb{r}")
                conn.update(VWWLL=f"SL{c}") if SEARCH[c] == 1 else conn.update(VRWL=f"SL{c}")
            b.cell(f"x{r}{c}", bit, **conn)
    return b

def vector(direction, k, vecs=None):
    return (vecs or VECTORS[direction])[k]

def evaluate(b, direction, vdd=VDD, vecs=None):
    vecs = vecs or VECTORS[direction]; n = len(vecs); M = stored_matrix(direction, vecs)
    rr, cc = (3, n) if direction == "col" else (n, 3)
    names = ["time"] + [f"ML{x}{k}{s}" for k in range(n) for x in "ab" for s in ("", "_s")] + [f"x{r}{c}_{q}" for r in range(rr) for c in range(cc) for q in ("Q", "QB")]
    d = b.load(names)
    bits_ok = all(bit_of(d, f"x{r}{c}", tt, vdd)[0] == M[r][c] for r in range(rr) for c in range(cc) for tt in (T_CHK0, T_END))
    rows, allpass, nmatch, per_line = [], bits_ok, 0, {}
    for k in range(n):
        vec = vecs[k]
        exp = vec == SEARCH
        info = {}
        for x in "ab":
            n = f"ML{x}{k}"
            info[x] = (at(d["time"], d[n], T_SAMPLE), window_min(d, n, T_WL_ON, T_WL_OFF), at(d["time"], d[n + "_s"], T_SAMPLE),
                       t_cross(d, n + "_s", vdd / 2, True, T_WL, T_WL_OFF))
        match = all(info[x][0] > vdd / 2 for x in "ab")
        clean = all(info[x][1] > 0.9 * vdd and info[x][2] < vdd / 2 for x in "ab") if exp else any(info[x][0] < vdd / 2 and info[x][2] > vdd / 2 for x in "ab")
        ok = (match == exp) and clean
        allpass &= ok
        nmatch += match
        tev = [info[x][3] - T_WL for x in "ab" if info[x][3]]
        per_line[k] = tuple((info[x][3] - T_WL) if info[x][3] else None for x in "ab")
        rows.append((k, "".join(map(str, vec)), f"{info['a'][0]:.3f} / {info['a'][1]:.3f}", f"{info['b'][0]:.3f} / {info['b'][1]:.3f}",
                     "MATCH" if match else "mismatch", "match" if exp else "mismatch", f"{min(tev)*1e12:.0f}" if tev else "-", "PASS" if ok else "FAIL"))
    evaluate.last_per_line = per_line
    return d, rows, allpass and nmatch == 1, bits_ok

def plot(results, vu, out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    plt.rcParams.update({"font.size": 16, "axes.labelsize": 17, "axes.titlesize": 18, "xtick.labelsize": 16, "ytick.labelsize": 16, "axes.linewidth": 1.4})
    col = ["#0072B2", "#009E73", "#D55E00"]
    fig, axes = plt.subplots(2, 1, figsize=(17, 11.5), facecolor="white", sharex=True)
    for ax, direction in zip(axes, ("col", "row")):
        d = results[direction]
        t = [x * 1e9 for x in d["time"]]
        ax.axvspan(T_WL_ON * 1e9, T_WL_OFF * 1e9, color="#EFEFEF", lw=0)
        ax.axhline(VDD / 2, color="k", ls=":", lw=1.8)
        ax.text(0.05, VDD / 2 + 0.03, "VDD/2", fontsize=15)
        nm0 = "col" if direction == "col" else "row"
        highs, falls = [], []
        la, lb = ("VBL" if direction == "col" else "HBL"), ("VRBL" if direction == "col" else "HRBL")
        for k in range(3):
            vec = vector(direction, k); m = vec == SEARCH
            ax.plot(t, d[f"MLa{k}"], color=col[k], lw=7.0 if m else 3.2, ls="-", alpha=0.45 if m else 1.0, zorder=3)
            ax.plot(t, d[f"MLb{k}"], color=col[k], lw=3.2, ls="--", zorder=4, dashes=(5, 2.5))
            for key, lab in ((f"MLa{k}", la), (f"MLb{k}", lb)):
                v = d[key][-1]
                if v > 0.9 * VDD: highs.append((k, lab))
                else: falls.append((v, f"{nm0} {k} {lab}", col[k]))
        falls.sort(); groups = []
        for v, tag, c in falls:
            if groups and v - groups[-1][0][-1] < 0.08: groups[-1][0].append(v); groups[-1][1].append(tag); groups[-1][2].append(c)
            else: groups.append(([v], [tag], [c]))
        for vs, tags, cs in groups:
            ax.text(3.58, sum(vs) / len(vs), " + ".join(tags) + " fall" + ("s" if len(tags) == 1 else ""), va="center", fontsize=15, color=cs[0] if len(set(cs)) == 1 else "#222222", fontweight="bold")
        ax.text(3.58, 1.13, "stay high:\n" + "\n".join(f"{nm0} {k} {lab}" + ("  (MATCH)" if vector(direction, k) == SEARCH else "") for k, lab in highs), va="center", fontsize=15, color="#333333")
        ax.set_xlim(-0.1, 5.6); ax.set_ylim(-0.1, 1.45); ax.set_ylabel("match line [V]")
        ax.set_title(("Column-wise" if direction == "col" else "Row-wise") + " BCAM, search 110", fontweight="bold", loc="left")
        ax.text((T_WL_ON + T_WL_OFF) / 2e-9, 1.38, "search on", ha="center", fontsize=15)
        ax.text(0.5, 0.04, "precharge", fontsize=15, ha="center")
        ax.legend([Line2D([0], [0], color=col[k], lw=5) for k in range(3)],
                  [f"{nm0} {k}: stored {''.join(map(str, vector(direction, k)))}, " + ("MATCH" if vector(direction, k) == SEARCH else "mismatch") for k in range(3)],
                  loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=16)
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    axes[1].set_xlabel("time [ns]")
    fig.suptitle("11T BCAM, 3x3 array: match lines (solid = VBL / HBL, dashed = VRBL / HRBL)\n"
                 f"a column (row) matches only if both lines stay high.   gpdk045 tt, {VDD} V, underdrive {vu:.2f} V", fontsize=19, fontweight="bold", y=0.995)
    fig.subplots_adjust(top=0.88, bottom=0.08, left=0.07, right=0.76, hspace=0.25); fig.savefig(out, dpi=115, facecolor="white")

if __name__ == "__main__" and "--replot" in sys.argv:
    import glob
    res = {}
    for dr in ("col", "row"):
        rd = sorted(glob.glob(f"{P}/sim/bcam_{dr}_vu750/run_*"))[-1]
        res[dr] = read_tran(rd + "/psf/tran.tran.tran", ["time"] + [f"ML{x}{k}" for x in "ab" for k in range(3)])
    plot(res, 0.75, f"{P}/results/03_bcam_3x3_match_lines.png"); sys.exit(0)
if __name__ == "__main__":
    vu = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
    out = [f"# M3 3x3 BCAM, search 110 (gpdk045 tt, VDD {VDD} V, 27 C), cell md5 {cell_version()}", "",
           f"Underdrive Vu = {vu:.2f} V on HWWLL (column-wise) / VWWLL (row-wise). Window: wordlines on 1.5-3.0 ns, sampled at {T_SAMPLE*1e9:.2f} ns.",
           "Match line entries: voltage at end of window / minimum during the window [V]. t_eval = search wordline 50 % to the fastest sense-inverter output 50 % (mismatching columns).", ""]
    results, ok_all = {}, True
    for direction, title in (("col", "Column-wise BCAM (columns share VBL/VRBL; stored rows 111, 011, 101)"), ("row", "Row-wise BCAM (rows share HBL/HRBL; stored rows 101, 110, 111)")):
        b = build(direction, vu); b.run()
        d, rows, ok, bits_ok = evaluate(b, direction); results[direction] = d; ok_all &= ok
        out += [f"## {title}", f"run: {b.rundir}", "",
                md_table([("column" if direction == "col" else "row"), "stored (top to bottom / left to right)", "line a (VBL|HBL) end / min", "line b (VRBL|HRBL) end / min", "result", "expected", "t_eval [ps]", ""], rows),
                f"stored bits unchanged after the search: {'yes (9 of 9)' if bits_ok else 'NO'}", f"=> {'PASS: exactly one match, as expected' if ok else 'FAIL'}", ""]
    plot(results, vu, f"{P}/results/03_bcam_3x3_match_lines.png")
    sw = []
    for v in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90):
        r = [f"{v:.2f}"]
        for direction in ("col", "row"):
            b = build(direction, v, vecs=SPEED, tag="_speed"); b.run()
            d, rows, ok, bits_ok = evaluate(b, direction, vecs=SPEED); pl = evaluate.last_per_line
            f = lambda x: f"{x*1e12:.0f}" if x else "none"
            r += [f(pl[0][0]), f(pl[1][0]), f(pl[2][1]), "PASS" if ok else "FAIL", "yes" if bits_ok else "NO"]
        sw.append(r)
    out += ["## Speed test: mismatch through the underdriven path only", "",
            "Stored vectors (top to bottom / left to right): 100, 010, 111, 110; search 110. Vector 100 and 010 each mismatch only where search = 1 meets stored = 0 (VBL/HBL path, underdriven wordline); 111 mismatches only where search = 0 meets stored = 1 (VRBL/HRBL path, full VDD); 110 matches.",
            "t = search wordline 50 % to sense-inverter output 50 % of the relevant line ('none' = no crossing in the 1.5 ns window). Column-wise: 20 fF is not involved (6 fF lines); row-wise lines carry 20 fF.", "",
            md_table(["Vu [V]", "col: 100 via VBL [ps]", "col: 010 via VBL [ps]", "col: 111 via VRBL [ps]", "col-wise result", "bits kept",
                      "row: 100 via HBL [ps]", "row: 010 via HBL [ps]", "row: 111 via HRBL [ps]", "row-wise result", "bits kept"], [[x[0]] + x[1:6] + x[6:11] for x in sw]), "",
            "## Choice of the underdrive voltage", "",
            "- One-sided disturb (results/05_disturb_sweep.md): Q = 1 with the bitline held at 0 V flips at Vwl = 0.950 V (tt, 27 C); 0.945 V holds. Row-wise and column-wise are identical.",
            "- Across corners and temperature (results/05_disturb_corners.md) the flip voltage is lowest at fs: 0.875 V; ss 1.000, sf 1.025, ff 0.925; temperature moves it by 25 mV or less.",
            "- Rule used: Vu = (lowest flip voltage over the corners tried) - at least 100 mV, rounded down to 50 mV: 0.875 - 0.100 = 0.775 -> **0.75 V**. That is 200 mV below the tt flip voltage and 125 mV below the worst corner; Q droops to 0.985 V at 0.75 V (tt), 0.895 V (fs).",
            "- Speed check: see the speed-test table above (the lowest Vu with a readable underdriven-path-only mismatch in the 1.5 ns window)."]
    open(f"{P}/results/03_bcam_3x3.md", "w").write("\n".join(out) + "\n")
    print("\n".join(out))
