#!/usr/bin/env python3
"""Block H: M5 (CAM worst case: no flip, full match) and S2 (CAM frequency and energy per bit, BCAM and TCAM, both directions) on COL64 / ROW64 at VDD 1.1 V, Vu 0.75 V."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import m5lib as C
from sramlib import *
from concurrent.futures import ThreadPoolExecutor

VDD, VU = 1.1, C.VU
def bcam_cases():
    return {"single": ([1] * 63 + [0], [1] * 64, True, "1 mismatching bit, via the underdriven path (slowest; 63 stored 1s fight the discharge)"),
            "single0": ([0] * 63 + [1], [0] * 64, True, "1 mismatching bit, via the full-VDD read path"),
            "worst": ([1] + [0] * 63, [1] * 64, True, "M5 worst case: stored 10..0, search 11..1 (63 mismatches)"),
            "match1": ([1] * 64, [1] * 64, False, "full match, stored 1..1, search 1..1"),
            "match0": ([0] * 64, [0] * 64, False, "full match, stored 0..0, search 0..0")}
def tcam_cases():
    return {"single": (["0"] + ["X"] * 31, [1] * 32, True, "1 mismatching digit stored 0, search 1 (underdriven path; slowest)"),
            "single0": (["1"] + ["X"] * 31, [0] * 32, True, "1 mismatching digit stored 1, search 0 (read path)"),
            "worst": (["X"] + ["0"] * 31, [1] * 32, True, "worst case: 31 mismatching digits, one X digit holds Q1 = 1"),
            "matchX1": (["X"] * 32, [1] * 32, False, "full match, all X, search 1..1"),
            "matchX0": (["X"] * 32, [0] * 32, False, "full match, all X, search 0..0")}

def retry(fn, *a, **k):
    for _ in range(3):
        try: return fn(*a, **k)
        except RuntimeError: time.sleep(5)
    raise RuntimeError("failed after 3 attempts")

def do_combo(a):
    orient, kind = a
    cases = (bcam_cases if kind == "bcam" else tcam_cases)()
    # stage A: steady-state characterisation of every case (second of two cycles; 2.5 ns evaluate window = long-pulse stress)
    ch = {n: retry(C.cam_char, orient, kind, n, c[0], c[1], VDD) for n, c in cases.items()}
    tpf = max(ch[n]["t_pre_full"] for n, c in cases.items() if c[2])
    # stage B: slowest mismatch ('single') in tight cycles -> common search-pulse width W (a search wordline is shared by every word of an array)
    sc = cases["single"]
    W, b, d, m = retry(C.cam_tight, orient, kind, "single", sc[0], sc[1], VDD, 1.10 * ch["single"]["t_eval"], tpf)
    res = {"single": (b, d, m)}
    # stage C: all other cases with the same W
    for n, c in cases.items():
        if n == "single": continue
        bb, dd = retry(C.cam_p2_run, orient, kind, n, c[0], c[1], VDD, W, tpf)
        res[n] = (bb, dd, C.cam_p2_basic(bb, dd, VDD, W))
    t_pre_cam = max(res[n][2]["t_pre"] for n, c in cases.items() if c[2] and res[n][2]["t_pre"] is not None)
    for n in cases:
        bb, dd, mm = res[n]; mm.update(C.cam_energy(bb, dd, VDD, mm, t_pre_cam))
    return a, dict(cases=cases, ch=ch, res=res, W=W, t_pre_cam=t_pre_cam, t_eval=m["t_eval"])

if __name__ == "__main__":
    combos = [("col", "bcam"), ("row", "bcam"), ("col", "tcam"), ("row", "tcam")]
    t0 = time.time()
    with ThreadPoolExecutor(4) as ex: allres = dict(ex.map(do_combo, combos))
    wall = time.time() - t0
    names = {("col", "bcam"): "Column-wise BCAM (COL64; match lines VBL, VRBL)", ("row", "bcam"): "Row-wise BCAM (ROW64; match lines HBL, HRBL)",
             ("col", "tcam"): "Column-wise TCAM (COL64, 32 digits)", ("row", "tcam"): "Row-wise TCAM (ROW64, 32 digits)"}
    out = [f"# M5 + S2: CAM on 64-cell words (gpdk045 tt, VDD {VDD} V, Vu {VU} V, 27 C), cell md5 {cell_version()}", "",
           "COL64: 64 cells of one column share VBL and VRBL (6 fF each + 64 drains + PMOS 480n/45n precharge + sense inverter 240n/120n, 2 fF). ROW64: HBL / HRBL with 20 fF.",
           "Search bit 1 -> HWWLL (col) / VWWLL (row) at Vu from one source driving all search-1 cells; search bit 0 -> HRWL / VRWL at VDD. A word matches only if both match lines stay high.",
           "Method. (1) Characterisation: two evaluate cycles with a 2.5 ns evaluate window, second one measured; this long pulse is the stress used for the corruption test. (2) The slowest mismatch ('single') is run in 5 tight self-timed cycles (last one measured, pulse refined to 1.03 x its measured t_eval): that sets the common search-pulse width W, because a search wordline is shared by every word of an array and cannot switch off per word. (3) Every other case runs with the same W and the same precharge window.",
           "t_eval = search wordline 50 % -> first sense output 50 % (either line); t_pre = PRE 50 % -> both lines at 95 % VDD; f = 1/(t_eval of 'single' + largest t_pre of any mismatch case), from measured values, not from the window. E = net energy of all sources (VDD, PRE, search wordline sources) over [search wordline 50 % rise, PRE 50 % + that largest t_pre], the same window for every case of an array, for one search of the whole word.",
           "E per bit: BCAM = E / 64. TCAM: E / 32 per ternary digit (a 64-cell column holds 32 digits); the last column of Table I gives E / 64 per cell.",
           f"Wall time: {wall:.0f} s (4 arrays in parallel).", ""]
    m5rows, t1rows, csv = [], [], ["orient,kind,case,mismatch,t_eval_ps,t_pre_ps,E_fJ,E_per_bit_fJ,q1min_V,q0max_V,bits_ok,longpulse_q1min_V,longpulse_q0max_V,longpulse_bits_ok"]
    m5pass = True
    for (orient, kind), R in allres.items():
        cases, ch, res = R["cases"], R["ch"], R["res"]
        div = 64 if kind == "bcam" else 32
        rows = []
        for name, (st, se, mism, desc) in cases.items():
            b, d, p = res[name]; c = ch[name]
            lm = min(p["lines_min"].values()); lmc = min(c["lines_min"].values())
            fn = (p["mismatch"] == mism) and p["bits_ok"] and (mism or (lm > 0.9 * VDD and p["sense_max"] < VDD / 2))
            fnc = (c["mismatch"] == mism) and c["bits_ok"] and (mism or (lmc > 0.9 * VDD and c["sense_max"] < VDD / 2))
            q1, q0 = p["q1min"][0], p["q0max"][0]; q1c, q0c = c["q1min"][0], c["q0max"][0]
            nf = lambda a1, a0, ok: ok and (a1 is None or a1 > VDD / 2) and (a0 is None or a0 < VDD / 2)
            ok_all = fn and fnc and nf(q1, q0, p["bits_ok"]) and nf(q1c, q0c, c["bits_ok"])
            if name == "worst" or name.startswith("match") or name == "single": m5pass &= ok_all
            f_ = lambda x: f"{x:.3f}" if x is not None else "-"
            rows.append([name, desc, "mismatch" if p["mismatch"] else "match", f"{p['t_eval']*1e12:.0f}" if p["mismatch"] else "-", f"{p['t_pre']*1e12:.0f}" if p["mismatch"] else "-",
                         f"{p['E']*1e15:.2f}", f"{p['E']/div*1e15:.3f}", f_(q1), f_(q0), "yes" if p["bits_ok"] else "NO", f_(q1c), f_(q0c), "yes" if c["bits_ok"] else "NO", "PASS" if ok_all else "FAIL"])
            csv.append(f"{orient},{kind},{name},{p['mismatch']},{(p['t_eval'] or 0)*1e12:.1f},{(p['t_pre'] or 0)*1e12:.1f},{p['E']*1e15:.3f},{p['E']/div*1e15:.4f},{q1},{q0},{p['bits_ok']},{q1c},{q0c},{c['bits_ok']}")
        out += [f"## {names[(orient, kind)]}", f"Common search-pulse width W = {R['W']*1e12:.0f} ps (1.03 x t_eval of 'single'); largest t_pre of any mismatch case = {R['t_pre_cam']*1e12:.0f} ps.", "",
                md_table(["case", "what", "result", "t_eval [ps]", "t_pre [ps]", "E per search [fJ]", f"E per {'bit' if kind == 'bcam' else 'digit'} [fJ]", "min Q of a stored 1 [V]", "max Q of a stored 0 [V]", "all 64 bits kept",
                          "long pulse (2.5 ns): min Q of a 1 [V]", "long pulse: max Q of a 0 [V]", "long pulse: bits kept", ""], rows), ""]
        w, s_ = res["worst"], res["single"]
        mt = res[[k for k in res if k.startswith("match")][0]][2]
        t1rows.append([names[(orient, kind)], f"{1/(R['t_eval']+R['t_pre_cam'])/1e6:.0f}", f"{R['t_eval']*1e12:.0f} + {R['t_pre_cam']*1e12:.0f}", f"{s_[2]['E']/div*1e15:.3f}", f"{mt['E']/div*1e15:.3f}", f"{w[2]['E']/div*1e15:.3f}",
                       f"{s_[2]['E']/64*1e15:.3f}"])
        m5rows.append([names[(orient, kind)], f"{ch['worst']['q1min'][0]:.3f}", f"{ch['worst']['q0max'][0]:.3f}", "yes" if ch["worst"]["bits_ok"] else "NO", f"{w[2]['q1min'][0]:.3f}", "yes" if w[2]["bits_ok"] else "NO",
                       "mismatch" if w[2]["mismatch"] else "match (WRONG)"])
    out += ["## M5: worst case (stored 10..0 / digits X 0..0, search 1..1): no flip", "",
            md_table(["array", "2.5 ns pulse: min Q of the stored 1 [V]", "2.5 ns pulse: max Q of a stored 0 [V]", "2.5 ns pulse: bits kept", "common pulse W: min Q of the stored 1 [V]", "common pulse W: bits kept", "match output (expected mismatch)"], m5rows), "",
            f"M5 verdict ('single', 'worst' and match cases, all four arrays, both pulse widths): {'PASS' if m5pass else 'FAIL'}", "",
            "## Table I equivalent (paper: column-wise BCAM 407 MHz, 0.62 fJ/bit; column-wise TCAM 407 MHz, 1.38 fJ/bit; 64-bit word, TSMC 65 nm, 1.2 V)", "",
            md_table(["array", "f [MHz] (slowest mismatch)", "t_eval + t_pre [ps]", "E/bit, single mismatch [fJ]", "E/bit, full match [fJ]", "E/bit, worst case [fJ]", "single mismatch: E / 64 cells [fJ]"], t1rows)]
    open(f"{P}/results/08_cam_table1.md", "w").write("\n".join(out) + "\n"); open(f"{P}/results/08_cam_table1.csv", "w").write("\n".join(csv) + "\n")
    print("\n".join(out))
