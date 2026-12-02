#!/usr/bin/env python3
"""M5/S2 library: 64-cell CAM words (BCAM and TCAM), both directions, tight self-timed search cycles. Conda python3, plain bash.
COL64 (orient 'col'): 64 cells of one column share the match lines VBL (La) and VRBL (Lb); row i has its own HWWLL_i / HRWL_i.
ROW64 (orient 'row'): 64 cells of one row share HBL (La) and HRBL (Lb); column j has its own VWWLL_j / VRWL_j.
Search bit 1 -> underdriven write wordline (HWWLL / VWWLL) at Vu from source SL1;  search bit 0 -> read wordline (HRWL / VRWL) at VDD from source SL0.
TCAM: 32 digits in 64 cells, digit k = cells (2k, 2k+1), states 0=(0,0) 1=(1,1) X=(1,0); search 1 drives cell 2k via SL1, search 0 drives cell 2k+1 via SL0.
A word matches only if both match lines stay high.  Timing/energy definitions as in m4lib.  t_eval: search wordline 50 % -> first sense-inverter output 50 % (either line).
t_pre: PRE 50 % fall -> both lines back at 95 % VDD."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m4lib import *

VU = 0.75
DIG = {"0": (0, 0), "1": (1, 1), "X": (1, 0)}

def cam_cells(kind, stored, search):
    if kind == "bcam":
        return [(stored[i], "SL1" if search[i] == 1 else "SL0") for i in range(N)]
    cells = []
    for k in range(N // 2):
        q1, q2 = DIG[stored[k]]
        cells += [(q1, "SL1" if search[k] == 1 else None), (q2, "SL0" if search[k] == 0 else None)]
    return cells

def cam_bench(orient, kind, label, stored, search, vdd, mode, vu=VU, t_eval=None, t_pre_full=None, temp=27, section="tt", extra=""):
    cells = cam_cells(kind, stored, search)
    used = sorted({w for _, w in cells if w})
    b = Bench(f"m5_{orient}64_{kind}_{label}_{mode}_v{int(round(vdd*1000))}_{section}{int(temp)}{extra}", vdd, temp=temp, section=section)
    cap = CV if orient == "col" else CH
    pre_ev, wl_ev = make_timing(b, mode, vdd, t_eval, t_pre_full)
    b.vpwl("PRE", "PRE", 0.0, pre_ev)
    for sl in used:                      # one source drives all cells of that kind (the search wordlines are shared by every word of an array)
        lvl = vu if sl == "SL1" else vdd
        b.vpwl(sl, sl, 0.0, [(t, lvl if v > 0 else 0.0) for t, v in wl_ev])
    for i, (bit, w) in enumerate(cells):
        if orient == "col":
            conn = dict(VBL="La", VRBL="Lb"); conn.update({"HWWLL" if w == "SL1" else "HRWL": w} if w else {})
        else:
            conn = dict(HBL="La", HRBL="Lb"); conn.update({"VWWLL" if w == "SL1" else "VRWL": w} if w else {})
        b.cell(f"x{i}", bit, **conn)
    b.line("La", cap); b.line("Lb", cap)
    b.saves = ["La", "La_s", "Lb", "Lb_s", "PRE", "V_VDD:p", "V_PRE:p"] + used + [f"V_{s}:p" for s in used] + [f"x{i}_{q}" for i in range(N) for q in ("Q", "QB")]
    b.used, b.bits, b.cells_w = used, [bit for bit, _ in cells], cells
    return b

def disturb(d, b, t0, t1):
    ones = [i for i in range(N) if b.bits[i] == 1]; zeros = [i for i in range(N) if b.bits[i] == 0]
    q1 = min((window_min(d, f"x{i}_Q", t0, t1), i) for i in ones) if ones else (None, None)
    q0 = max((window_max(d, f"x{i}_Q", t0, t1), i) for i in zeros) if zeros else (None, None)
    return q1, q0

def cam_p1(b, d, vdd):
    """steady-state characterisation (second of two cycles, 2.5 ns evaluate window = the long-pulse stress for the corruption test)"""
    t = d["time"]; wl50 = b.wl_on + TR / 2; pre50 = b.pre_off2 + TR / 2
    out = {"bits_ok": bits_kept(d, b, vdd, (1.4e-9, b.wl_on - 0.05e-9, b.wl_off + 0.1e-9, b.tstop - 0.1e-9))}
    tcs = [x for x in (t_cross(d, s, vdd / 2, True, wl50, b.wl_off) for s in ("La_s", "Lb_s")) if x]
    out["mismatch"] = bool(tcs)
    out["t_eval"] = (min(tcs) - wl50) if tcs else None
    tp = []
    for ln in ("La", "Lb"):
        if at(t, d[ln], pre50) >= 0.95 * vdd: tp.append(0.0)
        else:
            x = t_cross(d, ln, 0.95 * vdd, True, pre50, b.tstop); tp.append(x - pre50 if x else None)
    out["t_pre_full"] = None if None in tp else max(tp)
    out["lines_min"] = {ln: window_min(d, ln, b.wl_on, b.wl_off) for ln in ("La", "Lb")}
    out["lines_end"] = {ln: at(t, d[ln], b.wl_off - 10e-12) for ln in ("La", "Lb")}
    out["sense_max"] = max(window_max(d, "La_s", b.wl_on, b.wl_off), window_max(d, "Lb_s", b.wl_on, b.wl_off))
    out["q1min"], out["q0max"] = disturb(d, b, b.wl_on, b.wl_off + 0.1e-9)
    return out

def cam_char(orient, kind, label, stored, search, vdd, temp=27, section="tt", vu=VU, extra=""):
    b1 = cam_bench(orient, kind, label, stored, search, vdd, "p1", vu=vu, temp=temp, section=section, extra=extra); b1.run()
    m = cam_p1(b1, b1.load(b1.saves + ["time"]), vdd); m["run"] = b1.rundir
    return m

def cam_p2_run(orient, kind, label, stored, search, vdd, W, t_pre_full, temp=27, section="tt", vu=VU):
    """tight cycles with a common search-pulse width W (WL stays on until W after its 50 % point). returns (bench, data)"""
    b2 = cam_bench(orient, kind, label, stored, search, vdd, "p2", vu=vu, t_eval=W, t_pre_full=t_pre_full, temp=temp, section=section); b2.run()
    return b2, b2.load(b2.saves + ["time"])

def cam_p2_basic(b, d, vdd, W, k=None):
    k = b.ncyc - 1 if k is None else k
    t, P = d["time"], b.period
    sk = S0 + k * P; t_a = sk + TR / 2; pre50 = t_a + W + TR / 2
    tcs = [x for x in (t_cross(d, s, vdd / 2, True, t_a, t_a + W + 2 * TR) for s in ("La_s", "Lb_s")) if x]
    tp = []
    for ln in ("La", "Lb"):
        if at(t, d[ln], pre50) >= 0.95 * vdd: tp.append(0.0)
        else:
            x = t_cross(d, ln, 0.95 * vdd, True, pre50, sk + P); tp.append(x - pre50 if x else None)
    out = {"mismatch": bool(tcs), "t_eval": (min(tcs) - t_a) if tcs else None, "t_pre": None if None in tp else max(tp), "t_a": t_a, "pre50": pre50,
           "bits_ok": bits_kept(d, b, vdd, (1.4e-9, sk - 0.05e-9, pre50 + 0.1e-9, b.tstop - 0.1e-9)),
           "lines_min": {ln: window_min(d, ln, t_a, pre50) for ln in ("La", "Lb")},
           "sense_max": max(window_max(d, "La_s", t_a, pre50), window_max(d, "Lb_s", t_a, pre50))}
    out["q1min"], out["q0max"] = disturb(d, b, t_a, pre50 + 0.1e-9)
    return out

def cam_energy(b, d, vdd, basic, t_pre_cam):
    """net energy of all sources over [WL 50 % rise, PRE 50 % + t_pre_cam]: the same window length for every case of a word"""
    a, e = basic["t_a"], basic["pre50"] + t_pre_cam
    E = {"E_vdd": src_energy(d, "VDD", None, a, e, vdd), "E_pre": src_energy(d, "PRE", "PRE", a, e), "E_sl": sum(src_energy(d, s, s, a, e) for s in b.used)}
    E["E"] = E["E_vdd"] + E["E_pre"] + E["E_sl"]
    return E

def cam_tight(orient, kind, label, stored, search, vdd, g0, t_pre_full, temp=27, section="tt", vu=VU):
    """find the steady-state tight cycle of a mismatch case: 5 cycles, last measured; pulse grown x1.5 if no crossing, then refined once to 1.03 x measured t_eval.
    returns (W, bench, data, basic) of the last successful run, or None"""
    g, last, nsucc = g0, None, 0
    for it in range(8):
        b, d = cam_p2_run(orient, kind, label, stored, search, vdd, g, t_pre_full, temp=temp, section=section, vu=vu)
        m = cam_p2_basic(b, d, vdd, g)
        if m["mismatch"] and m["t_eval"] and m["t_pre"] is not None:
            last = (g, b, d, m); nsucc += 1
            if nsucc >= 2: break
            g = 1.03 * m["t_eval"]
        else:
            if last is not None: break
            g *= 1.5
    return last
