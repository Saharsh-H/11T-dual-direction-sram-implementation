#!/usr/bin/env python3
"""Sensitivity of the COL64 row-wise read (discharge case, tt, 27 C, 1.1 V, 6 fF) to the assumed precharge width and sense-inverter sizes.
Imports scripts/sramlib.py and scripts/m4lib.py unchanged and only overrides, in this process, (a) Bench.line to use other widths and
(b) Bench.run to write into sim/periphery_sensitivity/<tag>/ instead of sim/<bench>/.
usage: python3 scripts/12_periphery_sensitivity.py <tag> <w_pre> <w_sp> <w_sn>   (widths in nm; prints one RESULT line)
       python3 scripts/12_periphery_sensitivity.py all      (the five cases of results/12_periphery_sensitivity.md, one after the other, about 2 min each)"""
import os, sys, subprocess
ROOT = os.environ.get("PROJ_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # package root
sys.path.insert(0, f"{ROOT}/scripts")
import sramlib, m4lib
CASES = [("pre480_ref", 480, 240, 120), ("pre240", 240, 240, 120), ("pre960", 960, 240, 120), ("inv120_120", 480, 120, 120), ("inv480_240", 480, 480, 240)]
if sys.argv[1] == "all":
    import subprocess
    for c in CASES:
        subprocess.run([sys.executable, os.path.abspath(__file__), c[0], *map(str, c[1:])], check=True)
    sys.exit(0)
tag, WPRE, WSP, WSN = sys.argv[1], *map(float, sys.argv[2:5])

def mos(name, nodes, typ, w):      # same area/perimeter rule as the generator: as = ad = W x 140n, ps = pd = 2W + 280n
    wn = w * 1e-9
    return f"{name} ({nodes}) {typ} w={w:g}n l=45n nf=1 as={wn*140e-9*1e15:.1f}f ad={wn*140e-9*1e15:.1f}f ps={(2*wn+280e-9)*1e9:.0f}n pd={(2*wn+280e-9)*1e9:.0f}n sa=140n sb=140n sd=160n"

def line(self, net, cap, pre="PRE", sense=True):
    self.add(mos(f"MPP_{net}", f"{net} {pre} VDD VDD", "g45p1svt", WPRE))
    self.add(f"C_{net} ({net} 0) capacitor c={cap:g}")
    self.add(mos(f"MPS_{net}", f"{net}_s {net} VDD VDD", "g45p1svt", WSP))
    self.add(mos(f"MNS_{net}", f"{net}_s {net} 0 0", "g45n1svt", WSN))
    self.add(f"C_{net}_s ({net}_s 0) capacitor c=2f")
    self.lines.append(net)

def run(self):
    d = f"{ROOT}/sim/periphery_sensitivity/{tag}/{self.name}"
    os.makedirs(d, exist_ok=True)
    open(f"{d}/tb.scs", "w").write(self.text())
    r = subprocess.run([f"{ROOT}/scripts/run_spectre.sh", d], capture_output=True, text=True)
    if r.returncode != 0: raise RuntimeError(r.stdout + r.stderr)
    self.rundir = r.stdout.strip().splitlines()[-1]
    return self.rundir

sramlib.Bench.line, sramlib.Bench.run = line, run
r = m4lib.run_dis("col", "read", 1.1)
p = r["p2"]
print(f"RESULT {tag} pre={WPRE:g} sp={WSP:g} sn={WSN:g} t_eval_ps={p['t_eval']*1e12:.1f} t_pre_ps={p['t_pre']*1e12:.1f} f_MHz={p['f']/1e6:.1f} E_fJ={p['E']*1e15:.3f} "
      f"E_vdd={p['E_vdd']*1e15:.3f} E_pre={p['E_pre']*1e15:.3f} E_wl={p['E_wl']*1e15:.3f} bits_ok={p['bits_ok']} line_at_off={p['line_at_off']:.3f}")
