#!/usr/bin/env python3
"""Block I (S3): Monte Carlo of the CAM worst case on COL64 (gpdk045 section 'mc', variations = process + mismatch), VDD 1.1 V, Vu 0.75 V, 2.5 ns search pulse.
Three 64-cell words share the search lines (as the columns of one array do): A = stored 10..0 (worst case, 63 mismatches), B = stored 1..10 (single mismatch, 63 stored 1s
fight the discharge), C = stored 1..1 (full match); search 1..1.  Per run: PASS = no cell of the 192 changed state, A and B give a mismatch, C stays a match.
usage: 09_monte_carlo.py 200            -> 200 runs at 27 C (timing test)
       09_monte_carlo.py 1000           -> 1000 runs at 27 C and at 80 C, figure like the paper's Fig. 5
Runs are split over parallel Spectre processes with different seeds (variations independent)."""
import sys, os, re, time, glob, csv, statistics, math
sys.path.insert(0, os.path.dirname(__file__))
from sramlib import *
from concurrent.futures import ThreadPoolExecutor
import m5lib as C

VDD, VU = 1.1, 0.75
T_PRE_ON, WL_ON, WL_OFF, TSTOP = 1.0e-9, 1.5e-9, 4.0e-9, 5.0e-9
NSPLIT = 8
CFG = {"orient": "col", "kind": "bcam", "section": "mc", "variations": "all", "window": 2.5e-9}
WORDS = {}                     # word -> list of (stored bit, search wordline tag) for its 64 cells
def configure(orient="col", kind="bcam", section="mc", variations="all", window=2.5e-9):
    """A = worst case, B = single mismatch, C = full match; search all 1. BCAM: 64 bits; TCAM: 32 ternary digits in 64 cells (X = (1,0), 0 = (0,0))."""
    global WL_OFF, TSTOP
    WL_OFF, TSTOP = WL_ON + window, WL_ON + window + 1.0e-9     # search-pulse length (default 2.5 ns)
    CFG.update(orient=orient, kind=kind, section=section, variations=variations, window=window)
    if kind == "bcam": defs = {"A": ([1] + [0] * 63, [1] * 64), "B": ([1] * 63 + [0], [1] * 64), "C": ([1] * 64, [1] * 64)}
    else:              defs = {"A": (["X"] + ["0"] * 31, [1] * 32), "B": (["0"] + ["X"] * 31, [1] * 32), "C": (["X"] * 32, [1] * 32)}
    WORDS.clear(); WORDS.update({w: C.cam_cells(kind, st, se) for w, (st, se) in defs.items()})
def bits(w): return [b for b, _ in WORDS[w]]
def prefix():
    d = CFG
    w = "" if d["window"] == 2.5e-9 else f"_w{int(round(d['window']*1e10))}"
    return "mc_col64" if (d["orient"], d["kind"], d["section"], d["variations"], d["window"]) == ("col", "bcam", "mc", "all", 2.5e-9) else f"mc_{d['orient']}64_{d['kind']}_{d['section']}{w}"
configure()

class MCBench(Bench):
    def __init__(self, *a, nruns=0, seed=1, **k):
        super().__init__(*a, **k); self.nruns, self.seed = nruns, seed
    def text(self):
        t = super().text()
        return re.sub(r"tran tran stop=\S+ maxstep=\S+ errpreset=conservative",
                      f"mc1 montecarlo numruns={self.nruns} seed={self.seed} variations={CFG['variations']} savefamilyplots=yes {{\n    tran tran stop={eng(self.tstop)} maxstep={eng(self.maxstep)} errpreset=conservative strobeperiod=50p\n}}", t)

def build(temp, nruns, seed, tag):
    b = MCBench(f"{prefix()}_{tag}", VDD, temp=temp, section=CFG["section"], tstop=TSTOP, maxstep=50e-12, nruns=nruns, seed=seed)
    cap, o = (CV if CFG["orient"] == "col" else CH), CFG["orient"]
    b.vpwl("PRE", "PRE", 0.0, [(T_PRE_ON, VDD), (WL_OFF + 0.2e-9, 0.0)])
    b.vpwl("SL1", "SL1", 0.0, [(WL_ON, VU), (WL_OFF, 0.0)])
    saves = ["PRE", "SL1"]
    for w, cells in WORDS.items():
        b.line(f"La{w}", cap); b.line(f"Lb{w}", cap)
        for i, (bit, wl) in enumerate(cells):
            conn = dict(VBL=f"La{w}", VRBL=f"Lb{w}") if o == "col" else dict(HBL=f"La{w}", HRBL=f"Lb{w}")
            if wl: conn["HWWLL" if o == "col" else "VWWLL"] = wl
            b.cell(f"{w}{i}", bit, **conn)
        saves += [f"La{w}", f"La{w}_s", f"Lb{w}", f"Lb{w}_s"] + [f"{w}{i}_Q" for i in range(64)]
    b.saves = saves
    return b

def analyse(path):
    d = read_tran(path); t = d["time"]
    flips = 0
    for w in WORDS:
        sts = bits(w)
        for i in range(64):
            if (1 if at(t, d[f"{w}{i}_Q"], WL_OFF + 0.9e-9) > VDD / 2 else 0) != sts[i]: flips += 1
    ones = [(w, i) for w in WORDS for i in range(64) if bits(w)[i] == 1]; zeros = [(w, i) for w in WORDS for i in range(64) if bits(w)[i] == 0]
    q1 = min((window_min(d, f"{w}{i}_Q", WL_ON, WL_OFF + 0.1e-9), f"{w}{i}") for w, i in ones)
    q0 = max((window_max(d, f"{w}{i}_Q", WL_ON, WL_OFF + 0.1e-9), f"{w}{i}") for w, i in zeros)
    q1A = window_min(d, "A0_Q", WL_ON, WL_OFF + 0.1e-9)
    ts = WL_OFF - 10e-12
    cr = crossings(t, d["LaB"], VDD / 2, False, WL_ON + TR / 2, WL_OFF); tdet = (cr[0] - WL_ON - TR / 2) if cr else None
    A_s, B_s = at(t, d["LaA_s"], ts), at(t, d["LaB_s"], ts); B_line = at(t, d["LaB"], ts)
    Cmin = min(window_min(d, "LaC", WL_ON, WL_OFF), window_min(d, "LbC", WL_ON, WL_OFF)); Cs = max(window_max(d, "LaC_s", WL_ON, WL_OFF), window_max(d, "LbC_s", WL_ON, WL_OFF))
    A_ok, B_ok, C_ok = A_s > VDD / 2, B_s > VDD / 2, (Cmin > 0.9 * VDD and Cs < VDD / 2)
    return dict(tdet=tdet, flips=flips, q1min=q1[0], q1cell=q1[1], q1A=q1A, q0max=q0[0], A_ok=A_ok, B_ok=B_ok, C_ok=C_ok, B_line=B_line, Cmin=Cmin,
                ok=(flips == 0 and A_ok and B_ok and C_ok), wave=(t, d["A0_Q"], d["LaB"]))

def run_split(a):
    temp, k, per, seed, tag = a
    b = build(temp, per, seed, f"{tag}_s{k}")
    t0 = time.time()
    for _ in range(3):
        try: rd = b.run(); break
        except RuntimeError: time.sleep(5)
    el = time.time() - t0
    runs = [analyse(f) for f in sorted(glob.glob(rd + "/psf/mc1-*_tran.tran.tran"))]
    nom = analyse(rd + "/psf/tran.tran.tran")
    return dict(runs=runs, nominal=nom, rundir=rd, spectre_wall=el, seed=seed)

def run_mc(temp, n, seed0, tag):
    per = n // NSPLIT
    t0 = time.time()
    with ThreadPoolExecutor(NSPLIT) as ex:
        parts = list(ex.map(run_split, [(temp, k, per, seed0 + k, tag) for k in range(NSPLIT)]))
    wall = time.time() - t0
    runs = [r for p in parts for r in p["runs"]]
    return dict(runs=runs, nominal=parts[0]["nominal"], wall=wall, parts=parts, temp=temp, n=len(runs))

def summarise(res):
    r = res["runs"]; n = len(r)
    q = [x["q1min"] for x in r]
    fails = [x for x in r if not x["ok"]]
    return dict(n=n, fails=len(fails), flips=sum(x["flips"] for x in r), A_bad=sum(not x["A_ok"] for x in r), B_bad=sum(not x["B_ok"] for x in r), C_bad=sum(not x["C_ok"] for x in r),
                q1_mean=statistics.mean(q), q1_sd=statistics.stdev(q), q1_min=min(q), q1_max=max(q), q1A_min=min(x["q1A"] for x in r),
                q0max=max(x["q0max"] for x in r), Bline_max=max(x["B_line"] for x in r), Bline_mean=statistics.mean(x["B_line"] for x in r), Cmin_min=min(x["Cmin"] for x in r))

def table(res_list):
    rows = []
    for res in res_list:
        s = summarise(res)
        rows.append([f"{res['temp']:.0f}", s["n"], f"{res['wall']:.0f}", s["flips"], s["A_bad"], s["B_bad"], s["C_bad"], f"{s['fails']}",
                     f"{s['q1_mean']:.3f} / {s['q1_sd']*1e3:.1f} mV", f"{s['q1_min']:.3f}", f"{s['q0max']:.3f}", f"{s['Bline_mean']:.3f} / {s['Bline_max']:.3f}", f"{s['Cmin_min']:.3f}"])
    return md_table(["T [C]", "runs", "wall [s]", "cells flipped (total)", "A mismatch missed", "B mismatch missed", "C false mismatch", "failing runs",
                     "min Q of any stored 1: mean / sigma", "lowest over all runs [V]", "highest Q of any stored 0 [V]", "word B match line at end: mean / max [V]", "word C lowest line [V]"], rows)

def plot(res27, res80, out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 16, "axes.labelsize": 17, "axes.titlesize": 18, "xtick.labelsize": 16, "ytick.labelsize": 16, "legend.fontsize": 16, "axes.linewidth": 1.4})
    fig, ax = plt.subplots(1, 3, figsize=(21, 7.4), facecolor="white")
    for res, col, lab in ((res27, "#0072B2", "27 C"), (res80, "#D55E00", "80 C")):
        for x in res["runs"]:
            t, q, lb = x["wave"]; tt = [v * 1e9 for v in t]
            ax[0].plot(tt, q, color=col, alpha=0.05, lw=1.2); ax[2].plot(tt, lb, color=col, alpha=0.05, lw=1.2)
        ax[0].plot([], [], color=col, lw=4, label=f"{lab}: {res['n']} runs")
        ax[1].hist([x["q1A"] for x in res["runs"]], bins=40, color=col, alpha=0.55, label=f"{lab}")
    t, q, lb = res27["nominal"]["wave"]; tt = [v * 1e9 for v in t]
    ax[0].plot(tt, q, color="black", lw=3, label="nominal"); ax[2].plot(tt, lb, color="black", lw=3, label="nominal")
    for a in (ax[0], ax[2]):
        a.axvspan(WL_ON * 1e9, WL_OFF * 1e9, color="#EEEEEE", lw=0); a.axhline(VDD / 2, color="k", ls=":", lw=1.8); a.set_xlabel("time [ns]"); a.set_xlim(0, 5)
        a.text(0.1, VDD / 2 + 0.03, "VDD/2", fontsize=15); a.text((WL_ON + WL_OFF) / 2 * 1e9, 1.22, "search on", ha="center", fontsize=15); a.set_ylim(-0.1, 1.35)
    ax[0].set_ylabel("Q of the stored 1 [V]"); ax[0].set_title("(a) stored 1, worst-case word", loc="left", fontweight="bold"); ax[0].legend(frameon=False, loc="lower left")
    ax[2].set_ylabel("match line [V]"); ax[2].set_title("(c) single mismatch must fall", loc="left", fontweight="bold"); ax[2].legend(frameon=False, loc="lower left")
    ax[1].set_xlabel("lowest Q of the stored 1 [V]"); ax[1].set_ylabel("runs"); ax[1].axvline(VDD / 2, color="k", ls=":", lw=1.8)
    ax[1].set_title("(b) lowest Q per run", loc="left", fontweight="bold"); ax[1].legend(frameon=False)
    ax[1].text(VDD / 2 + 0.01, ax[1].get_ylim()[1] * 0.85, "flip\nthreshold", fontsize=15)
    for a in ax:
        for sp in ("top", "right"): a.spines[sp].set_visible(False)
    s27, s80 = summarise(res27), summarise(res80)
    fig.suptitle("Monte Carlo of the 64-bit BCAM worst case (stored 10..0, search 11..1)\n"
                 f"gpdk045 process + mismatch, VDD {VDD} V, underdrive {VU} V:   27 C: {s27['n']} runs, {s27['fails']} failures;   80 C: {s80['n']} runs, {s80['fails']} failures",
                 fontsize=19, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.9)); fig.savefig(out, dpi=130, facecolor="white")

def write_csv(path, res):
    with open(path, "w") as f:
        f.write("run,flips,q1min,q1min_cell,q1_wordA,q0max,A_ok,B_ok,C_ok,B_line_end,C_line_min,ok\n")
        for i, x in enumerate(res["runs"]): f.write(f"{i},{x['flips']},{x['q1min']:.4f},{x['q1cell']},{x['q1A']:.4f},{x['q0max']:.4f},{x['A_ok']},{x['B_ok']},{x['C_ok']},{x['B_line']:.4f},{x['Cmin']:.4f},{x['ok']}\n")

def reload(temp, tag):
    """rebuild a result dict from the saved psf files and the CSV (for replotting only)"""
    rows = list(csv.DictReader(open(f"{P}/results/09_monte_carlo_runs_1000_{temp}C.csv"))); runs, nominal = [], None
    for k in range(NSPLIT):
        rd = sorted(glob.glob(f"{P}/sim/mc_col64_{tag}_s{k}/run_*"))[-1]
        if k == 0:
            d = read_tran(rd + "/psf/tran.tran.tran", ["time", "A0_Q", "LaB"]); nominal = {"wave": (d["time"], d["A0_Q"], d["LaB"])}
        for f in sorted(glob.glob(rd + "/psf/mc1-*_tran.tran.tran")):
            d = read_tran(f, ["time", "A0_Q", "LaB"]); runs.append({"wave": (d["time"], d["A0_Q"], d["LaB"])})
    for x, r in zip(runs, rows): x.update(q1A=float(r["q1_wordA"]), ok=(r["ok"] == "True"))
    return dict(runs=runs, nominal=nominal, temp=temp, n=len(runs))

if __name__ == "__main__" and sys.argv[1] == "replot":
    r27, r80 = reload(27, "m1000_27"), reload(80, "m1000_80")
    summarise = lambda r: dict(n=r["n"], fails=sum(not x["ok"] for x in r["runs"]))
    plot(r27, r80, f"{P}/results/09_monte_carlo_fig5.png"); sys.exit(0)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "200":
        r = run_mc(27, 200, 1, "t200")
        write_csv(f"{P}/results/09_monte_carlo_runs_200_27C.csv", r)
        txt = [f"# Monte Carlo timing test: 200 runs at 27 C (gpdk045 mc, process + mismatch), cell md5 {cell_version()}", "", table([r]), "",
               f"Wall time for 200 runs split over {NSPLIT} parallel Spectre processes: {r['wall']:.0f} s (sum of the processes' times: {sum(p['spectre_wall'] for p in r['parts']):.0f} s, i.e. about {sum(p['spectre_wall'] for p in r['parts'])/60:.0f} min if run one after the other)."]
        open(f"{P}/results/09_monte_carlo_200_timing.md", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
    elif mode == "extra2":
        configs = [("ROW64 BCAM, mc, 3.5 ns search pulse (same 200 samples as the 2.5 ns run)", dict(orient="row", kind="bcam", section="mc", variations="all", window=3.5e-9), 300),
                   ("COL64 BCAM, ss corner + mismatch only", dict(orient="col", kind="bcam", section="ss", variations="mismatch"), 600),
                   ("COL64 BCAM, sf corner + mismatch only", dict(orient="col", kind="bcam", section="sf", variations="mismatch"), 700)]
        allr = []
        for label, cfg, seed in configs:
            configure(**cfg); r = run_mc(27, 200, seed, "x200"); r["label"] = label; allr.append(r)
            write_csv(f"{P}/results/09_monte_carlo_runs_extra2_{cfg['orient']}_{cfg['kind']}_{cfg['section']}.csv", r)
            print(label, "done", f"{r['wall']:.0f} s", flush=True)
        rows, drows = [], []
        for r in allr:
            s_ = summarise(r); td = sorted(x["tdet"] for x in r["runs"] if x["tdet"] is not None); nt = sum(x["tdet"] is None for x in r["runs"])
            rows.append([r["label"], s_["n"], f"{r['wall']:.0f}", s_["flips"], s_["A_bad"], s_["B_bad"], s_["C_bad"], s_["fails"], f"{s_['q1_mean']:.3f} / {s_['q1_sd']*1e3:.1f} mV",
                         f"{s_['q1_min']:.3f}", f"{s_['q0max']:.3f}", f"{s_['Bline_mean']:.3f} / {s_['Bline_max']:.3f}", f"{s_['Cmin_min']:.3f}"])
            drows.append([r["label"], f"{statistics.mean(td)*1e12:.0f}", f"{statistics.stdev(td)*1e12:.0f}", f"{td[len(td)//2]*1e12:.0f}", f"{td[int(0.99*len(td))]*1e12:.0f}", f"{td[-1]*1e12:.0f}", nt])
        txt = [f"# Monte Carlo extras 2: ROW64 with a 3.5 ns search pulse, and ss / sf corners with mismatch-only variation (200 runs each, 27 C, VDD {VDD} V, Vu {VU} V), cell md5 {cell_version()}", "",
               "Same three-word test as results/09_monte_carlo_1000.md. The ROW64 row uses the same seeds and number of runs as the 2.5 ns run in results/09_monte_carlo_extra.md, so it re-tests the same 200 process/mismatch samples with the longer pulse. ss / sf rows are COL64 BCAM with the corner fixed and only mismatch varied (the PDK does not allow a corner together with the `mc` section).", "",
               md_table(["configuration", "runs", "wall [s]", "cells flipped (total)", "A mismatch missed", "B mismatch missed", "C false mismatch", "failing runs", "min Q of any stored 1: mean / sigma", "lowest over all runs [V]",
                         "highest Q of any stored 0 [V]", "word B match line at end: mean / max [V]", "word C lowest line [V]"], rows), "",
               "Single-mismatch detection time (word B line crossing VDD/2, from the search wordline 50 % rise; quantised by the 50 ps strobe):", "",
               md_table(["configuration", "mean [ps]", "sigma [ps]", "median [ps]", "99th percentile [ps]", "slowest that crossed [ps]", "no crossing within the pulse"], drows)]
        open(f"{P}/results/09_monte_carlo_extra2.md", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
    elif mode == "extra":
        configs = [("ROW64 BCAM, mc (process + mismatch)", dict(orient="row", kind="bcam", section="mc", variations="all"), 300),
                   ("COL64 TCAM, mc (process + mismatch)", dict(orient="col", kind="tcam", section="mc", variations="all"), 400),
                   ("COL64 BCAM, fs corner + mismatch only", dict(orient="col", kind="bcam", section="fs", variations="mismatch"), 500)]
        allr = []
        for label, cfg, seed in configs:
            configure(**cfg); r = run_mc(27, 200, seed, "x200"); r["label"] = label; allr.append(r)
            write_csv(f"{P}/results/09_monte_carlo_runs_extra_{cfg['orient']}_{cfg['kind']}_{cfg['section']}.csv", r)
            print(label, "done", f"{r['wall']:.0f} s", flush=True)
        rows = []
        for r in allr:
            s_ = summarise(r)
            rows.append([r["label"], s_["n"], f"{r['wall']:.0f}", s_["flips"], s_["A_bad"], s_["B_bad"], s_["C_bad"], s_["fails"], f"{s_['q1_mean']:.3f} / {s_['q1_sd']*1e3:.1f} mV",
                         f"{s_['q1_min']:.3f}", f"{s_['q0max']:.3f}", f"{s_['Bline_mean']:.3f} / {s_['Bline_max']:.3f}", f"{s_['Cmin_min']:.3f}"])
        txt = [f"# Monte Carlo extras, 200 runs each at 27 C, VDD {VDD} V, Vu {VU} V, 2.5 ns search pulse, cell md5 {cell_version()}", "",
               "Same three-word test as results/09_monte_carlo_1000.md (A worst case, B single mismatch, C full match; failure = any of 192 cells changes state, or a wrong match output). TCAM words hold 32 ternary digits (worst case = one X digit among 31 digits stored 0).",
               "The fs row uses the `fs` process corner (fast NMOS, slow PMOS) with Monte Carlo of the mismatch statistics only. The PDK does not allow the `fs` and `mc` sections together (Spectre error SFE-59: parameter `tox_n` already defined, because both sections define the same process parameters).", "",
               md_table(["configuration", "runs", "wall [s]", "cells flipped (total)", "A mismatch missed", "B mismatch missed", "C false mismatch", "failing runs", "min Q of any stored 1: mean / sigma", "lowest over all runs [V]",
                         "highest Q of any stored 0 [V]", "word B match line at end: mean / max [V]", "word C lowest line [V]"], rows)]
        open(f"{P}/results/09_monte_carlo_extra.md", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
    else:
        r27 = run_mc(27, 1000, 100, "m1000_27"); write_csv(f"{P}/results/09_monte_carlo_runs_1000_27C.csv", r27)
        r80 = run_mc(80, 1000, 200, "m1000_80"); write_csv(f"{P}/results/09_monte_carlo_runs_1000_80C.csv", r80)
        plot(r27, r80, f"{P}/results/09_monte_carlo_fig5.png")
        txt = [f"# S3 Monte Carlo of the CAM worst case, 1000 runs at 27 C and at 80 C, cell md5 {cell_version()}", "",
               "Column-wise, COL64, VDD 1.1 V, Vu 0.75 V, 2.5 ns search pulse, gpdk045 section `mc` (variations = process + mismatch). Three 64-cell words on shared search lines: A = stored 10..0 (worst case), B = stored 1..10 (single mismatch), C = stored 1..1 (full match); search 1..1.",
               "Failure = any of the 192 cells in a different state 0.1 ns after the search, or a missing mismatch on A or B, or a false mismatch on C.", "", table([r27, r80]), "",
               f"Model note: Spectre prints CMI-2426 warnings ('Pdiblc1 is negative', about -1e-5) for some samples of the gpdk045 statistical model.",
               "Figure: results/09_monte_carlo_fig5.png"]
        open(f"{P}/results/09_monte_carlo_1000.md", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
