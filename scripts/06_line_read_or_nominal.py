#!/usr/bin/env python3
"""Block F: M4 at nominal VDD 1.1 V: COL64 / ROW64, read and OR, discharge case + leakage case."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import m4lib as M
from sramlib import *

VDD = 1.1
CASES = [("col", "read", "Row-wise read (COL64, HRWL -> VRBL)"), ("row", "read", "Column-wise read (ROW64, VRWL -> HRBL)"),
         ("col", "or", "Column-wise OR (COL64, two HRWL -> VRBL)"), ("row", "or", "Row-wise OR (ROW64, two VRWL -> HRBL)")]
PAPER = {("col", "read"): (556, 15.73), ("row", "read"): (543, 15.76), ("col", "or"): (595, 17.94), ("row", "or"): (585, 17.98)}

if __name__ == "__main__":
    out = [f"# M4 at nominal VDD (gpdk045 tt, {VDD} V, 27 C), cell md5 {cell_version()}", "",
           "COL64: 64 cells share VRBL (6 fF wire cap + the 64 access-transistor drains + PMOS precharge 480n/45n + sense inverter 240n/120n with 2 fF). ROW64: 64 cells share HRBL (20 fF wire cap).",
           "Discharge case: read = victim Q 1, other 63 Q 0; OR = one operand 1, other operand 0, other 62 Q 0. Leakage case: read = victim 0, other 63 = 1; OR = both operands 0, other 62 = 1.",
           "Tight self-timed cycle: wordline falls and precharge starts when the sense inverter output crosses 50 %; t_eval = wordline 50 % rise -> sense output 50 %; t_pre = PRE 50 % fall -> line at 95 % VDD; f = 1/(t_eval + t_pre).",
           "E = net energy delivered by all sources (VDD, PRE, wordline sources) from wordline 50 % rise until the line is back at 95 % VDD. The PRE and wordline sources are ideal voltage sources, so their gate-charging energy returns to the source on the falling edge and nets to about zero; E_VDD is the energy drawn from the supply.", ""]
    rows, csv, res = [], ["op,orient,t_eval_ps,t_pre_ps,f_MHz,E_fJ,E_vdd_fJ,E_drive_fJ,line_at_wl_off_V,bits_ok"], {}
    for orient, op, label in CASES:
        r = M.run_dis(orient, op, VDD); p, m1 = r["p2"], r["p1"]; res[(orient, op)] = r
        pv = p["prev"]
        rows.append([label, f"{p['t_eval']*1e12:.0f}", f"{p['t_pre']*1e12:.0f}", f"{p['f']/1e6:.0f}", f"{p['E']*1e15:.2f}", f"{p['E_vdd']*1e15:.2f}", f"{(p['E_pre']+p['E_wl'])*1e15:+.3f}",
                     f"{p['line_at_off']:.2f}", "yes" if p["bits_ok"] else "NO", f"{m1['t_pre_full']*1e12:.0f}", f"{abs(pv['f']/p['f']-1)*100:.1f} / {abs(pv['E']/p['E']-1)*100:.1f}"])
        csv.append(f"{op},{orient},{p['t_eval']*1e12:.2f},{p['t_pre']*1e12:.2f},{p['f']/1e6:.1f},{p['E']*1e15:.3f},{p['E_vdd']*1e15:.3f},{(p['E_pre']+p['E_wl'])*1e15:.3f},{p['line_at_off']:.3f},{p['bits_ok']}")
    out += ["## Discharge case", "", md_table(["operation", "t_eval [ps]", "t_pre [ps]", "f [MHz]", "E per bit [fJ]", "E_VDD [fJ]", "E_drive net [fJ]", "line at wordline-off [V]", "bits kept",
                                              "t_pre from full discharge [ps]", "cycle 2 vs 3 change in f / E [%]"], rows), ""]
    lrows = []
    for orient, op, label in CASES:
        r = M.run_leak(orient, op, VDD); m = r["p1"]
        lrows.append([label, f"{m['line_min']:.3f}", f"{(VDD - m['line_end'])*1e3:.1f}", f"{m['sense_max']:.3f}", "yes" if m["bits_ok"] else "NO", "PASS" if m["ok"] else "FAIL"])
    out += ["## Leakage case (line must stay high through the whole 2.5 ns evaluate window)", "",
            md_table(["operation", "line minimum [V]", "VDD minus line at end of window [mV] (negative = above VDD)", "sense output max [V]", "bits kept", ""], lrows), ""]
    out += ["## Paper vs ours (nominal VDD; paper: TSMC 65 nm, 1.2 V)", "",
            md_table(["quantity", "paper f [MHz]", "ours f [MHz]", "paper E [fJ/bit]", "ours E [fJ/bit]"],
                     [[lab, PAPER[(o, p)][0], f"{res[(o, p)]['p2']['f']/1e6:.0f}", PAPER[(o, p)][1], f"{res[(o, p)]['p2']['E']*1e15:.2f}"] for o, p, lab in CASES])]
    open(f"{P}/results/06_line_read_or_nominal.md", "w").write("\n".join(out) + "\n"); open(f"{P}/results/06_line_read_or_nominal.csv", "w").write("\n".join(csv) + "\n")
    print("\n".join(out))
