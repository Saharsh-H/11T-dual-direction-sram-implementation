#!/usr/bin/env python3
"""Bench generator and helpers for the 11T SRAM benches (standalone Spectre, psfascii).
Needs Python 3.7+ (subprocess.run(capture_output=...)); no third-party package.  If `python3 --version` shows 3.6 or older, put a newer python first on PATH.  Cell: netlist/00_cell11t.scs (made by scripts/00_netlist_cell.sh)."""
import os, sys, re, subprocess, hashlib, time
if sys.version_info < (3, 7):
    sys.exit("Python 3.7 or newer is required (found %d.%d). Put a newer python first on PATH." % sys.version_info[:2])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psfascii import read_tran, at, crossings

P = os.environ.get("PROJ_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # project root (setup.sh / setup.csh set PROJ_ROOT)
PDK_DIR = os.environ.get("PDK_DIR") or os.path.join(P, "model_files")                              # folder of the GPDK045 kit
MODEL = f"{PDK_DIR}/models/spectre/gpdk045.scs"
CELL_SCS = f"{P}/netlist/00_cell11t.scs"
SCH = f"{P}/cadlib/sram11t/11t_cell/schematic/sch.oa"
PINS = "VDD GND VBL VBLB HBL HBLB VRBL HRBL HWWLL HWWLR VWWLL VWWLR HRWL VRWL Q QB".split()
IDLE_HI = ["VBL", "VBLB", "HBL", "HBLB", "VRBL", "HRBL"]       # D15: bitlines and read lines idle at VDD
IDLE_LO = ["HWWLL", "HWWLR", "VWWLL", "VWWLR", "HRWL", "VRWL"]  # D15: wordlines idle at 0
CV, CH = 6e-15, 20e-15                                          # D9, D10: lumped wire cap, vertical / horizontal lines
# standard search/read cycle (seconds, relative to the cycle start)
TCYC, T_PRE_OFF, T_WL_ON, T_WL_OFF = 4e-9, 1.0e-9, 1.5e-9, 3.0e-9
TR = 20e-12

def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()

def cell_version():
    """md5 of the saved schematic; refuses to run if cell11t.scs was made from another version."""
    m = re.search(r"sch\.oa md5 = (\w+)", open(CELL_SCS).read(600))
    cur = md5(SCH)
    if not m or m.group(1) != cur:
        raise SystemExit("cell11t.scs is stale or missing: run scripts/00_netlist_cell.sh first")
    return cur

def eng(x):
    return f"{x:.6e}"

class Bench:
    def __init__(self, name, vdd=1.1, temp=27, section="tt", tstop=3.5e-9, maxstep=10e-12):
        self.name, self.vdd, self.temp, self.section = name, vdd, temp, section
        self.tstop, self.maxstep = tstop, maxstep
        self.body, self.nodesets, self.cells, self.lines = [], [], {}, []
        self.saves = None          # None -> save=allpub; list -> save only these signals (large benches)
        self.cellmd5 = cell_version()

    def add(self, s):
        self.body.append(s)

    def vdc(self, name, node, v):
        self.add(f"V_{name} ({node} 0) vsource dc={v:g} type=dc")

    def vpwl(self, name, node, init, events, tr=TR):
        """events = [(t, level), ...] in time order; edges take tr."""
        pts, prev, tlast = [(0.0, init)], init, 0.0
        for t, lv in events:
            if t < tlast + 1e-15:
                raise ValueError(f"{name}: event at {t} too close to previous point {tlast}")
            pts += [(t, prev), (t + tr, lv)]
            prev, tlast = lv, t + tr
        txt = " ".join(f"{eng(t)} {v:g}" for t, v in pts)
        self.add(f"V_{name} ({node} 0) vsource type=pwl wave=[ {txt} ]")

    def cell(self, name, bit, **conn):
        c = {p: "VDD" for p in IDLE_HI}
        c.update({p: "0" for p in IDLE_LO})
        c.update(VDD="VDD", GND="0", Q=f"{name}_Q", QB=f"{name}_QB")
        for k in conn:
            assert k in PINS, k
        c.update(conn)
        if c["HRWL"] != "0" and c["VRWL"] != "0":      # rule: never raise HRWL and VRWL of one cell together
            raise ValueError(f"cell {name}: HRWL and VRWL both driven")
        self.add(f"X{name} ({' '.join(c[p] for p in PINS)}) cell11t")
        self.nodesets.append(f"{name}_Q={bit * self.vdd:g} {name}_QB={(1 - bit) * self.vdd:g}")
        self.cells[name] = bit

    def line(self, net, cap, pre="PRE", sense=True):
        """precharge PMOS 480n/45n (D7), lumped wire cap, sense inverter 240n/120n with 2 fF (D8). Sense output = net+'_s'."""
        k = net
        self.add(f"MPP_{k} ({net} {pre} VDD VDD) g45p1svt w=480n l=45n nf=1 as=67.2f ad=67.2f ps=1.24u pd=1.24u sa=140n sb=140n sd=160n")
        self.add(f"C_{k} ({net} 0) capacitor c={cap:g}")
        if sense:
            self.add(f"MPS_{k} ({net}_s {net} VDD VDD) g45p1svt w=240n l=45n nf=1 as=33.6f ad=33.6f ps=760n pd=760n sa=140n sb=140n sd=160n")
            self.add(f"MNS_{k} ({net}_s {net} 0 0) g45n1svt w=120n l=45n nf=1 as=16.8f ad=16.8f ps=520n pd=520n sa=140n sb=140n sd=160n")
            self.add(f"C_{k}_s ({net}_s 0) capacitor c=2f")
        self.lines.append(net)

    def pre_source(self, ncycles=1):
        """PRE low (precharge on) at the start of every cycle, high from T_PRE_OFF to the next cycle."""
        ev = []
        for k in range(ncycles):
            ev.append((k * TCYC + T_PRE_OFF, self.vdd))
            if k < ncycles - 1:
                ev.append(((k + 1) * TCYC, 0.0))
        self.vpwl("PRE", "PRE", 0.0, ev)

    def wl_source(self, name, node, level, cycles=(0,)):
        """wordline pulse to `level` in the given cycles (standard window)."""
        ev = []
        for k in cycles:
            ev += [(k * TCYC + T_WL_ON, level), (k * TCYC + T_WL_OFF, 0.0)]
        self.vpwl(name, node, 0.0, ev)

    def text(self):
        hdr = [f"// bench {self.name}   VDD={self.vdd:g} V  section={self.section}  T={self.temp} C",
               f"// cell11t from sch.oa md5 {self.cellmd5}",
               "simulator lang=spectre",
               f'include "{MODEL}" section={self.section}',
               f'include "{CELL_SCS}"',
               f"V_VDD (VDD 0) vsource dc={self.vdd:g} type=dc"]
        tail = [f"simulatorOptions options temp={self.temp:g} tnom=27 gmin=1e-12 reltol=1e-3 vabstol=1e-6 iabstol=1e-12",
                "nodeset " + " \\\n    ".join(self.nodesets) if self.nodesets else "",
                f"tran tran stop={eng(self.tstop)} maxstep={eng(self.maxstep)} errpreset=conservative",
                ("save " + " \\\n    ".join(self.saves) + "\nsaveOptions options save=selected") if self.saves else "saveOptions options save=allpub"]
        return "\n".join(hdr + self.body + tail) + "\n"

    def run(self):
        d = f"{P}/sim/{self.name}"
        os.makedirs(d, exist_ok=True)
        open(f"{d}/tb.scs", "w").write(self.text())
        r = subprocess.run([f"{P}/scripts/run_spectre.sh", d], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stdout + r.stderr)
        self.rundir = r.stdout.strip().splitlines()[-1]
        if open(f"{self.rundir}/tb.scs").read() != self.text():     # guard against two parallel runs sharing one bench name
            raise RuntimeError(f"tb.scs in {self.rundir} differs from the generated netlist (name clash between parallel runs?)")
        return self.rundir

    def load(self, names=None):
        return read_tran(f"{self.rundir}/psf/tran.tran.tran", names)

def t_cross(d, node, level, rising, t0, t1):
    c = crossings(d["time"], d[node], level, rising, t0, t1)
    return c[0] if c else None

def window_min(d, node, t0, t1):
    return min(v for t, v in zip(d["time"], d[node]) if t0 <= t <= t1)

def window_max(d, node, t0, t1):
    return max(v for t, v in zip(d["time"], d[node]) if t0 <= t <= t1)

def bit_of(d, cellname, t, vdd):
    q, qb = at(d["time"], d[f"{cellname}_Q"], t), at(d["time"], d[f"{cellname}_QB"], t)
    return (1 if q > vdd / 2 else 0), q, qb

def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(":--" for _ in header) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)
