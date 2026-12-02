#!/usr/bin/env python3
"""M4 library: 64-cell lines (COL64 / ROW64), read and OR, two-pass measurement (conda python3, plain bash).
COL64: 64 cells in one column share VRBL (sensed, 6 fF + PMOS precharge + sense inverter); cell i has its own HRWL_i.   -> row-wise read / column-wise OR
ROW64: 64 cells in one row share HRBL (sensed, 20 fF); cell j has its own VRWL_j.                                      -> column-wise read / row-wise OR
Cases: 'dis'  = discharge case (read: victim Q=1, other 63 Q=0; OR: one operand 1, other 0, the other 62 Q=0)
       'leak' = leakage worst case (read: victim Q=0, other 63 Q=1; OR: both operands 0, the other 62 Q=1): the line must stay high.
Pass 1 (long windows) gives t_eval and the full-swing t_pre.  Pass 2 runs tight self-timed cycles: the wordline falls and PRE falls at the instant the
sense output crosses 50 %; PRE stays low for t_pre_full; five cycles (NCYC), the last one is measured.
  t_eval = wordline 50 % rise -> sense inverter output 50 %          t_pre = PRE 50 % fall -> line back at 95 % VDD
  f = 1/(t_eval + t_pre)       E = net energy delivered by all sources from wordline 50 % rise until the line is back at 95 % VDD
"""
import os, sys, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sramlib import *

N = 64
WL_ON, WL_OFF, PRE_ON_END, PRE_OFF2 = 1.5e-9, 4.0e-9, 1.0e-9, 4.2e-9      # pass 1 timing (2.5 ns evaluate window)
GAP, S0 = 0.5e-9, 2.0e-9
NCYC = 5                                                                  # tight cycles in pass 2; the last one is measured (X nodes of unselected-by-data cells settle)                                                  # pass 2: idle gap per cycle, first cycle start

def integrate(t, y, a, b):
    i0, i1 = bisect.bisect_right(t, a), bisect.bisect_left(t, b)
    pts = [(a, at(t, y, a))] + list(zip(t[i0:i1], y[i0:i1])) + [(b, at(t, y, b))]
    return sum(0.5 * (y1 + y2) * (t2 - t1) for (t1, y1), (t2, y2) in zip(pts, pts[1:]))

def src_energy(d, src, node, a, b, vdd=None):
    """energy delivered by vsource `src` (current into + terminal is negative when delivering) between a and b"""
    v = [vdd] * len(d["time"]) if node is None else d[node]
    p = [-vv * ii for vv, ii in zip(v, d[f"V_{src}:p"])]
    return integrate(d["time"], p, a, b)

def stored_bits(op, case):
    nact = 1 if op == "read" else 2
    return nact, ([1] + [0] * (N - 1) if op == "read" else [1, 0] + [0] * (N - 2)) if case == "dis" else \
                 ([0] + [1] * (N - 1) if op == "read" else [0, 0] + [1] * (N - 2))

def make_timing(b, mode, vdd, t_eval=None, t_pre_full=None):
    """pass 1: two identical evaluate/precharge cycles (warm-up + measured), windows grow at low VDD (2.5 ns evaluate window at VDD >= 1.1 V).
    pass 2: five tight cycles (NCYC); each wordline pulse stays fully on until the guessed crossing time t_eval after its 50 % point, then PRE and the wordline switch together."""
    sc = max(1.0, (1.1 / vdd) ** 2)
    W1, DP = 2.5e-9 * sc, 4.0e-9 * sc
    pre_ev, wl_ev = [(PRE_ON_END, vdd)], []
    if mode == "p1":
        t = WL_ON
        for k in range(2):
            wl_on, wl_off = t, t + W1; pre_off = wl_off + 0.2e-9
            wl_ev += [(wl_on, vdd), (wl_off, 0.0)]
            pre_ev += [(pre_off, 0.0), (pre_off + DP, vdd)]
            t = pre_off + DP + 0.5e-9
        b.wl_on, b.wl_off, b.pre_off2 = wl_on, wl_off, pre_off
        b.tstop, b.period = pre_off + DP + 0.1e-9, None
    else:
        P = t_eval + t_pre_full + GAP + TR
        b.ncyc = NCYC
        for k in range(NCYC):
            sk = S0 + k * P
            e = sk + TR / 2 + t_eval
            wl_ev += [(sk, vdd), (e, 0.0)]
            pre_ev += [(e, 0.0), (e + t_pre_full, vdd)]
        b.tstop, b.period = S0 + NCYC * P + 0.2e-9, P
    return pre_ev, wl_ev

def line_bench(orient, op, case, vdd, mode, t_eval=None, t_pre_full=None, temp=27, section="tt", cap=None):
    nact, bits = stored_bits(op, case)
    b = Bench(f"m4_{orient}64_{op}_{case}_{mode}_v{int(round(vdd*1000))}_{section}{int(temp)}" + (f"_c{int(round(cap*1e15))}f" if cap else ""), vdd, temp=temp, section=section)
    cap = cap or (CV if orient == "col" else CH)
    pre_ev, wl_ev = make_timing(b, mode, vdd, t_eval, t_pre_full)
    b.vpwl("PRE", "PRE", 0.0, pre_ev)
    for j in range(nact):
        b.vpwl(f"WL{j}", f"WL{j}", 0.0, wl_ev)
    for i in range(N):
        wl = f"WL{i}" if i < nact else "0"
        if orient == "col": b.cell(f"x{i}", bits[i], VRBL="L", HRWL=wl)
        else:               b.cell(f"x{i}", bits[i], HRBL="L", VRWL=wl)
    b.line("L", cap)
    b.saves = ["L", "L_s", "PRE", "V_VDD:p", "V_PRE:p"] + [f"WL{j}" for j in range(nact)] + [f"V_WL{j}:p" for j in range(nact)] + \
              [f"x{i}_{q}" for i in range(N) for q in ("Q", "QB")]
    b.nact, b.bits = nact, bits
    return b

def bits_kept(d, b, vdd, times):
    return all(bit_of(d, f"x{i}", t, vdd)[0] == b.bits[i] for i in range(N) for t in times)

def measure_p1(b, d, vdd):
    t = d["time"]; wl50 = b.wl_on + TR / 2; pre50 = b.pre_off2 + TR / 2
    out = {"bits_ok": bits_kept(d, b, vdd, (1.4e-9, b.wl_on - 0.05e-9, b.tstop - 0.1e-9))}
    out["line_min"] = window_min(d, "L", b.wl_on, b.wl_off); out["line_end"] = at(t, d["L"], b.wl_off - 10e-12)
    out["sense_max"] = window_max(d, "L_s", b.wl_on, b.wl_off)
    tc = t_cross(d, "L_s", vdd / 2, True, wl50, b.wl_off)
    out["t_eval"] = tc - wl50 if tc else None
    tr_ = t_cross(d, "L", 0.95 * vdd, True, pre50, b.tstop)
    out["t_pre_full"] = tr_ - pre50 if tr_ else None
    return out

def measure_p2(b, d, vdd, t_eval, k=None):
    k = b.ncyc - 1 if k is None else k
    t, P = d["time"], b.period
    sk = S0 + k * P
    t_a = sk + TR / 2
    tc = t_cross(d, "L_s", vdd / 2, True, t_a, t_a + t_eval + 2 * TR)
    pre50 = sk + TR / 2 + t_eval + TR / 2
    tr_ = t_cross(d, "L", 0.95 * vdd, True, pre50, sk + P)
    out = {"bits_ok": bits_kept(d, b, vdd, (1.4e-9, sk - 0.05e-9, b.tstop - 0.1e-9)),
           "t_eval": (tc - t_a) if tc else None, "t_pre": (tr_ - pre50) if tr_ else None}
    if tc and tr_:
        t_b = tr_
        out["f"] = 1.0 / (out["t_eval"] + out["t_pre"])
        out["E_vdd"] = src_energy(d, "VDD", None, t_a, t_b, vdd)
        out["E_pre"] = src_energy(d, "PRE", "PRE", t_a, t_b)
        out["E_wl"] = sum(src_energy(d, f"WL{j}", f"WL{j}", t_a, t_b) for j in range(b.nact))
        out["E"] = out["E_vdd"] + out["E_pre"] + out["E_wl"]
        out["line_at_off"] = at(t, d["L"], pre50)
        out["window"] = (t_a, t_b)
    return out

def run_dis(orient, op, vdd, temp=27, section="tt", cap=None):
    """pass 1 (characterisation, gives t_pre_full and a first guess) -> pass 2 (5 tight cycles, last one measured). The wordline pulse is made 10 % longer
    than the guess; if no sense crossing is found it is grown x1.5; once a crossing is found it is refined once to 1.03 x the measured steady-state t_eval."""
    b1 = line_bench(orient, op, "dis", vdd, "p1", temp=temp, section=section, cap=cap); b1.run(); m1 = measure_p1(b1, b1.load(b1.saves + ["time"]), vdd)
    runs = [b1.rundir]
    if m1["t_eval"] is None or m1["t_pre_full"] is None:
        return {"p1": m1, "p2": None, "runs": runs}
    g, last, nsucc = 1.10 * m1["t_eval"], None, 0
    for it in range(8):
        b2 = line_bench(orient, op, "dis", vdd, "p2", g, m1["t_pre_full"], temp=temp, section=section, cap=cap); b2.run(); runs.append(b2.rundir)
        d2 = b2.load(b2.saves + ["time"])
        m2 = measure_p2(b2, d2, vdd, g)
        if "f" in m2:
            m2["prev"] = measure_p2(b2, d2, vdd, g, k=b2.ncyc - 2); m2["guess"] = g; last = m2; nsucc += 1
            if nsucc >= 2: break
            g = 1.03 * m2["t_eval"]
        else:
            if last is not None: break
            g *= 1.5
    return {"p1": m1, "p2": last, "runs": runs}

def run_leak(orient, op, vdd, temp=27, section="tt", cap=None):
    b1 = line_bench(orient, op, "leak", vdd, "p1", temp=temp, section=section, cap=cap); b1.run(); m1 = measure_p1(b1, b1.load(b1.saves + ["time"]), vdd)
    m1["ok"] = m1["bits_ok"] and m1["line_min"] > 0.9 * vdd and m1["sense_max"] < vdd / 2
    return {"p1": m1, "runs": (b1.rundir,)}
