# Technical details

Full technical reference for the repository (environment, how to run every bench, definitions, Monte Carlo seeds, hierarchy, Virtuoso testbenches, periphery). Paths are relative to the repository root. The short overview is in the top-level `README.md`.

Replication of Wei, Cui, Zhang, Zhang, "An 11T SRAM Cell for the Dual-Direction In-Array Logic/CAM Operations", IEEE TCAS-II 71(4), April 2024.
Course project (DCMOS), team of six. This is a re-implementation of a published design, not original circuit work, and it is not affiliated with the paper's authors. The paper uses TSMC 65 nm at 1.2 V and a 64x64 array. We use the Cadence generic 45 nm kit (GPDK045) at 1.1 V
nominal, so trends are compared, not absolute numbers.

## 1. Summary

- **Cell.** The 11T cell is drawn in Virtuoso (`cadlib/sram11t/11t_cell`: schematic, symbol, and a floorplan-only layout view). Sizes: P1/P2 120n/45n, N3/N4 240n/45n, all other NMOS 120n/45n.
- **Verified by simulation (Spectre, tt, 27 C, 1.1 V):** write, hold and read in both directions; OR and AND on two cells; 3x3 BCAM and TCAM pairs in both directions; the one-sided disturb limit of the underdriven wordline and the choice of the underdrive voltage (0.75 V); read and OR on 64-cell lines; frequency and energy against VDD (0.7 to 1.2 V); frequency and energy of 64-bit BCAM and 32-digit TCAM words; Monte Carlo of the CAM worst case (process + mismatch, 27 C and 80 C, 3400 runs in total, no cell flipped).
- **Array.** The 64x64 schematic (`array64x64` = 64 x `row64` = 4096 cells) is verified structurally from its netlist (instance count, pin wiring, no dangling nets). It is not simulated electrically; the electrical results come from 64-cell line and word benches.
- **Not done:** cell layout beyond a floorplan (not routed, not DRC-checked, area not measured), electrical simulation of the 64x64 array, the paper's process-corner table (Table II).
- **Periphery and Virtuoso testbenches (added 2026-11-25).** The precharge PMOS and the sense inverter are assumptions of ours (the paper gives no sizes); they are drawn in Virtuoso as `sense_stage` and used in five Maestro testbenches that reproduce the generated Spectre benches within 0.11 % (sections 20 and 21 below, `docs/periphery.md`).
- Headline numbers and the paper-versus-ours table: `results/00_summary.md` and `docs/decisions_and_limitations.md`.

## 2. Folder layout

```
README.md                      short overview (this guide is docs/technical_details.md)
setup.csh, setup.sh            environment variables (csh / bash): PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON
cds.lib                        library definitions (sram11t, gpdk045, analogLib, basic), paths from the environment
run_virtuoso.csh               start Virtuoso on this project
requirements.txt               Python packages
model_files/                   put the GPDK045 kit here (or set PDK_DIR); see model_files/README.txt
cadlib/sram11t/                the Virtuoso library: 11t_cell, row64, array64x64, 11t_cell_tb_wr, sense_stage and the five Virtuoso testbenches tb_* (schematic, symbol, maestro; no Maestro history or results)
cadence_skill/                 batch SKILL scripts of the original work (netlisting, cell-operations sequence, library creation)
virtuoso_testbench_skill/      batch SKILL scripts of the Virtuoso testbenches (build the cells, write the Maestro setups, read results back); NOT the same as cadence_skill/
scripts/                       numbered bench drivers (00 to 12), common modules (sramlib, m4lib, m5lib, psfascii, run_spectre.sh) and the generators gen_vtb.py, gen_mae.py, gen_bcam_vtb.py
netlist/                       00_cell11t.scs (cell subcircuit), 10_array64x64.scs (verified array netlist)
results/                       numbered result files (.md, .csv) and the four figures (.png); 11_virtuoso_tb.md, 12_periphery_sensitivity.md are the new ones
testbenches/                   representative generated Spectre netlists with an index
docs/                          decisions_and_limitations.md, periphery.md, technical_details.md
images/                        11t_cell.png (11T cell schematic screenshot), sram_array64x64.png (64x64 array schematic screenshot)
sim/                           sim/virtuoso_tb/ holds the nodeset and stimulus files of the Virtuoso testbenches; the scripts write raw simulation runs here
logs/                          empty; the scripts write logs here
```

## 3. Environment

| Item | Value used for the results |
|:--|:--|
| Tools | Cadence Virtuoso IC 23.1 (IC23.1-64b.ISR15.37), Spectre 23.1.0.275.isr2 (standalone runs: `spectre -64 ... -format psfascii`) |
| PDK | Cadence GPDK045 v6.0 (09-Sep-2019), model file `models/spectre/gpdk045.scs`, `include "<PDK_DIR>/models/spectre/gpdk045.scs" section=<name>` |
| Model sections | `tt` for all nominal results; `mc` (process + mismatch statistics) for Monte Carlo; `fs`, `ss`, `sf`, `ff` for corner checks; fs, ss and sf Monte Carlo use mismatch-only variation (the kit does not allow a corner and `mc` together) |
| Python | 3.14.7 (conda), standard library only, plus matplotlib 3.11.2 for the figures. Needs Python 3.7 or newer (static check; run on 3.11 and 3.14); the system `python3` of some Linux machines is 3.6 and fails with `TypeError: ... 'capture_output'` |
| Tool setup | a csh file that sets CDSHOME, PATH and the licence (`CADENCE_SETUP`); all Cadence commands are run as `csh -f -c 'source $CADENCE_SETUP; <command>'` |
| Licences used | Spectre (`Virtuoso_Multi_mode_Simulation`) for every bench; a batch Virtuoso session (Virtuoso framework licences) for netlisting (`00`, `01`, `10`) and for the Maestro testbenches (`11`) |

## 4. Setup on another machine

1. Get the GPDK045 v6.0 kit from Cadence. Either extract it into `model_files/` (so that `model_files/gpdk045/` and `model_files/models/spectre/gpdk045.scs` exist), or leave `model_files/` empty and set `PDK_DIR` to the kit folder (`setenv PDK_DIR /path/to/gpdk045_v_6_0` in csh, `export PDK_DIR=...` in bash).
2. Make `CADENCE_SETUP` point to your site's Cadence setup file (a csh file that sets `CDSHOME`, the PATH and the licence variables). The default is set in `setup.csh`; override it by setting the variable before sourcing.
3. In the project folder: `source setup.csh` (csh) or `source setup.sh` (bash). The bench scripts source `setup.sh` themselves, so they also work from a plain shell without this step.
4. Interactive work: `./run_virtuoso.csh` opens Virtuoso with `./cds.lib`; the library `sram11t` appears in the Library Manager.
5. Check: `scripts/00_netlist_cell.sh` should print "sch.oa unchanged during netlisting" and rebuild `netlist/00_cell11t.scs`; `python3 scripts/02_or_and_truth_tables.py` should reproduce `results/02_or_and_truth_tables.md`.

Python needs 3.7 or newer and matplotlib (figures only); `csh` must be installed (the Cadence commands go through `csh -f`). All scripts find the project folder from their own location (or from `PROJ_ROOT`), so they can be started from any directory.

## 5. Running the benches and regenerating the figures

Every script writes its report into `results/` (replacing the shipped file of the same name; copy the shipped file first if you want to keep it) and its raw runs into `sim/<bench>/run_<timestamp>/`. Times are approximate, on one machine, one Spectre licence at a time unless noted.

| Step | Command | Time | Output |
|:--|:--|:--|:--|
| 00 cell netlist | `scripts/00_netlist_cell.sh` (needed only after editing the cell) | 15 s | `netlist/00_cell11t.scs` |
| 01 cell operations | `scripts/01_cell_ops.sh` | 1 min | `sim/sramsim/run_<timestamp>/report.txt` (all slots pass) and `01_cell_ops.png`; `python3 scripts/01_cell_ops_plot.py <run dir> <out.png>` redraws the figure |
| 02 OR / AND | `python3 scripts/02_or_and_truth_tables.py 0.75` | 2 min | `results/02_or_and_truth_tables.md` |
| 03 BCAM 3x3 | `python3 scripts/03_bcam_3x3.py 0.75` (`--replot` redraws the figure from the last runs) | 1 min | `results/03_bcam_3x3.md`, `03_bcam_3x3_match_lines.png` |
| 04 TCAM pairs | `python3 scripts/04_tcam_pairs.py 0.75` | 20 s | `results/04_tcam_pairs.md` |
| 05 disturb and underdrive | `python3 scripts/05_disturb_sweep.py`, `python3 scripts/05_disturb_corners.py` | 1 min each | `results/05_disturb_sweep.md`, `05_disturb_corners.md` |
| 06 read / OR on 64-cell lines | `python3 scripts/06_line_read_or_nominal.py`, `python3 scripts/06_equal_wire_cap.py` | 2 and 4 min | `results/06_line_read_or_nominal.md/.csv`, `06_equal_wire_cap.md` |
| 07 VDD sweep | `python3 scripts/07_vdd_sweep.py` (`--replot` redraws the figure) | 2 min, 4 runs in parallel | `results/07_vdd_sweep.md/.csv/.png` |
| 08 CAM words (Table I) | `python3 scripts/08_cam_table1.py`, `python3 scripts/08_underdrive_sweep.py` | 2 min each | `results/08_cam_table1.md/.csv`, `08_underdrive_sweep.md` |
| 09 Monte Carlo | `python3 scripts/09_monte_carlo.py 200` (timing test), `... 1000` (27 C and 80 C), `... extra`, `... extra2`; `... replot` redraws the figure; `python3 scripts/09_monte_carlo_detection_time.py` | 7 min, 65 min, 25 min, 26 min; 8 Spectre processes in parallel | `results/09_monte_carlo_*.md`, per-run `09_monte_carlo_runs_*.csv`, `09_monte_carlo_fig5.png` |
| 10 array structure | `scripts/10_array_netlist.sh sram11t array64x64`, then `python3 scripts/10_array_netlist_report.py netlist/<new file> results/<report>.md` | 20 s | new netlist and a structure report (4096 cells, per-signal wiring check) |
| 11 Virtuoso testbenches | `scripts/11_virtuoso_testbench.sh <cell> run` (cell: `tb_col64_read`, `tb_row64_read`, `tb_col64_or`, `tb_row64_or`, `tb_bcam3x3_col`); setup only: without `run` | 10 to 20 s per cell | prints `t_eval`, `t_pre`, `f_MHz` (BCAM: `ML_min_0..2`); the run stays in `~/simulation/sram11t/<cell>/maestro/results/maestro/` |
| 12 periphery sensitivity | `python3 scripts/12_periphery_sensitivity.py all` (or one case: `<tag> <w_pre> <w_sp> <w_sn>`) | 20 s per case | one `RESULT` line per case; table in `results/12_periphery_sensitivity.md` |

The shipped array netlist `netlist/10_array64x64.scs` was made with step 10 from the shipped library; its checks (4096 `11t_cell` instances, 45056 MOS devices, 770 pin bits, no single-terminal nets, each of the 12 signal buses wired to the `row64` port of the same name) are listed in `results/10_array_structure.md`.

## 6. Paper-item map

| Paper item | What it shows | Bench | Results and figure |
|:--|:--|:--|:--|
| Fig. 1c-d | write, hold and read of the cell in both directions | `01_cell_ops` | `results/01_cell_ops.png` |
| Fig. 1e-f | OR of two cells, all four input cases, both directions (AND as an extra) | `02_or_and_truth_tables` | `results/02_or_and_truth_tables.md` |
| Fig. 2 (BCAM half) | 3x3 BCAM, search word 110, both directions | `03_bcam_3x3` | `results/03_bcam_3x3.md`, `03_bcam_3x3_match_lines.png` |
| Fig. 2 (TCAM half) | TCAM digit pairs, 3 stored states x 2 search values, both directions | `04_tcam_pairs` | `results/04_tcam_pairs.md` |
| Fig. 3, Fig. 4 | read and logic (OR) frequency and energy against VDD | `07_vdd_sweep` (nominal points: `06_*`) | `results/07_vdd_sweep.png/.md/.csv`, `06_line_read_or_nominal.md`, `06_equal_wire_cap.md` |
| Table I | CAM (BCAM and TCAM) frequency and energy per bit | `08_cam_table1` | `results/08_cam_table1.md/.csv`, `08_underdrive_sweep.md` |
| Fig. 5 | Monte Carlo of the CAM worst case | `09_monte_carlo` | `results/09_monte_carlo_fig5.png`, `09_monte_carlo_1000.md`, `..._extra.md`, `..._extra2.md`, `..._detection_time.md` |
| (not in the paper) | one-sided disturb limit and the underdrive choice | `05_disturb_*`, `08_underdrive_sweep` | `results/05_disturb_sweep.md`, `05_disturb_corners.md` |
| (not in the paper) | structure of the 64x64 array | `10_array_netlist` | `netlist/10_array64x64.scs`, `results/10_array_structure.md` |
| (not in the paper) | Virtuoso/Maestro testbenches with the drawn periphery, and the sensitivity to the periphery sizes | `gen_vtb.py`, `gen_mae.py`, `gen_bcam_vtb.py`, `11_virtuoso_testbench.sh`, `12_periphery_sensitivity.py` | `results/11_virtuoso_tb.md`, `results/12_periphery_sensitivity.md`, `docs/periphery.md` |
| Table II | process corners | not done | |

## 7. Results

- Summary and the four trend checks: `results/00_summary.md`.
- Paper-versus-ours table and the decisions (D1-D17): `docs/decisions_and_limitations.md`.
- Every number comes from a standalone Spectre run reproducible with the scripts above; the Monte Carlo per-run data are in `results/09_monte_carlo_runs_*.csv`.

## 8. Definitions

t_eval is measured from the wordline (or search line) 50 % rise to the sense-inverter output 50 % crossing. t_pre is measured from the precharge switching on (50 %) to the line back at 95 % of VDD. f = 1/(t_eval + t_pre) on a tight self-timed cycle: the wordline and the precharge switch when the sense output crosses 50 %, five cycles are run and the last one is measured. Energy is the net energy delivered by all sources from the wordline 50 % rise until the line is back at 95 % of VDD; for CAM words it is one search of the whole word divided by 64 bits (BCAM) or 32 ternary digits (TCAM). Details and all other choices the paper leaves open: `docs/decisions_and_limitations.md`.

## 9. Limitations

The main points (the choices behind them are in `docs/decisions_and_limitations.md`):

1. Different technology and supply from the paper (gpdk045, 1.1 V, against TSMC 65 nm, 1.2 V): trends only.
2. Ideal periphery (ideal pulse sources, one PMOS precharge, inverter sensing, no decoders or drivers); one 64-cell line or word stands in for the 64x64 array, with lumped wire capacitance (6 fF vertical lines, 20 fF horizontal lines) that we chose.
3. Horizontal-line speed and energy depend on the 20 fF assumption: with equal wire capacitance on both directions the results agree to 0.0 %, so the 2x difference in the main table is this assumption only.
4. The row-wise underdriven path is marginal at the worst corner. A 3.5 ns search pulse resolves every sample of the row-wise Monte Carlo (2 of 200 missed the single mismatch at 2.5 ns); the ROW64 CAM frequency is 554 MHz measured and about 304 MHz guard-banded (an estimate, 1 / (3028 ps slowest Monte Carlo crossing at the 3.5 ns pulse + 262 ps nominal t_pre), computed by hand; the two times use slightly different t_eval definitions).
5. Monte Carlo: tt/`mc` at 27 C and 80 C for the column-wise worst case; 200 runs each for ROW64, TCAM, and the fs, ss, sf corners (mismatch only); ss and sf were not run on ROW64.
6. Layout floorplanned, not routed or DRC-checked; area is an estimate, not measured. The 64x64 array is verified structurally, not simulated electrically.
7. Frequency and energy definitions are ours (the paper gives none).

## 10. Notes on the contents

- Raw simulation output (about 6 GB of psf files) is not included; `testbenches/` holds representative generated netlists.
- `cadlib/sram11t` contains the four cells used in the report (`11t_cell`, `row64`, `array64x64`, `11t_cell_tb_wr`) and, added on 2026-11-25, `sense_stage` and the five Virtuoso testbenches `tb_*`. Its `data.dm` is the library's database file; Virtuoso rebuilds it when the library is opened.
- `cadence_skill/01_create_lib.il` created the library; in this package the library already exists.
- `11t_cell_tb_wr` is the row-wise write testbench drawn in Virtuoso. Its Maestro setup refers to `$PDK_DIR` (model file) and `$HOME/simulation` (results folder); start Virtuoso with `./run_virtuoso.csh` so `PDK_DIR` is set, or set the model file in Maestro to `$PDK_DIR/models/spectre/gpdk045.scs`, section `tt`.

## 11. Tool versions (queried on the machine that produced the results)

| Item | Value |
|:--|:--|
| Operating system | Red Hat Enterprise Linux release 8.10 (Ootpa), kernel 4.18.0-553 (x86_64) |
| Cadence IC (Virtuoso) | IC23.1-64b.ISR15.37 |
| Spectre | 23.1.0.275.isr2 (64-bit, standalone `spectre -64`) |
| Python | 3.14.7 |
| Python packages | `requirements.txt`: matplotlib 3.11.2 and numpy 2.5.4 (matplotlib's dependency; no script imports numpy directly). No other third-party package is imported |

Install the packages with `pip install -r requirements.txt`.

## 12. PDK

| Item | Value |
|:--|:--|
| Kit | Cadence GPDK045, version 6.0 (09-Sep-2019), `gpdk045_v_6_0` |
| `PDK_DIR` layout | `gpdk045/` (Virtuoso library, used by `cds.lib`), `models/spectre/gpdk045.scs` (corner file), `models/spectre/gpdk045_mos.scs` (included by it), `docs/` (model report, reference manual) |
| Model file used | `$PDK_DIR/models/spectre/gpdk045.scs` (benches include it with `section=<name>`) |
| Sections defined | `tt`, `ff`, `ss`, `fs`, `sf`, `mc` |
| `tt` | every nominal result (01 to 08 and the nominal runs inside 09) |
| `mc` | Monte Carlo sets with process + mismatch variation (09: COL64 1000 runs at 27 C and 80 C, the 200-run timing test, ROW64, TCAM, ROW64 with the 3.5 ns pulse) |
| `fs`, `ss`, `sf` | 09 mismatch-only Monte Carlo (200 runs each); 05 disturb corners (`tt`, `ff`, `ss`, `fs`, `sf` at 27 C, plus `tt` 0 and 80 C, `fs` 0 and 80 C, `ff` 0 C) |
| `ff` | only the 05 disturb corner runs |
| Devices | `g45n1svt` (NMOS) and `g45p1svt` (PMOS), 1.1 V standard-Vt devices; Virtuoso cells `nmos1v` / `pmos1v` of the `gpdk045` library |
| Minimum size | W 120 nm, L 45 nm (model bins start at wmin = 120 nm); every device in this design uses L = 45 nm and W of 120 nm or larger |
| `gsclib045` | Not referenced by any shipped cellview or netlist and not needed. |

Use the kit files unmodified.

## 13. Cadence libraries referenced by the shipped cellviews

Read from the instance masters of every cellview (read-only query in a batch Virtuoso session):

| Cellview | Masters (library / cell / view) |
|:--|:--|
| `sram11t/11t_cell/schematic` | `gpdk045/nmos1v/symbol`, `gpdk045/pmos1v/symbol`, `basic/ipin/symbol`, `basic/opin/symbol`, `basic/iopin/symbolr` |
| `sram11t/11t_cell/layout` (floorplan) | `gpdk045/nmos1v/layout`, `gpdk045/pmos1v/layout` |
| `sram11t/11t_cell/symbol` | none (no instances) |
| `sram11t/row64/schematic` | `sram11t/11t_cell/symbol`, `basic/ipin/symbol`, `basic/iopin/symbolr` |
| `sram11t/array64x64/schematic` | `sram11t/row64/symbol`, `basic/ipin/symbol`, `basic/iopin/symbolr` |
| `sram11t/11t_cell_tb_wr/schematic` | `sram11t/11t_cell/symbol`, `analogLib/vdc/symbol`, `analogLib/vpulse/symbol`, `analogLib/gnd/symbol` |
| `sram11t/sense_stage/schematic` | `gpdk045/pmos1v/symbol`, `gpdk045/nmos1v/symbol`, `analogLib/cap/symbol`, `basic/ipin/symbol`, `basic/opin/symbol`, `basic/iopin/symbolr` |
| `sram11t/tb_col64_read`, `tb_col64_or` (schematic) | `sram11t/11t_cell/symbol`, `sram11t/sense_stage/symbol`, `analogLib/vdc/symbol`, `analogLib/vpwl/symbol` |
| `sram11t/tb_row64_read`, `tb_row64_or` (schematic) | `sram11t/row64/symbol`, `sram11t/sense_stage/symbol`, `analogLib/vdc/symbol`, `analogLib/vpwl/symbol` |
| `sram11t/tb_bcam3x3_col` (schematic) | `sram11t/11t_cell/symbol`, `sram11t/sense_stage/symbol`, `analogLib/vdc/symbol`, `analogLib/vpwl/symbol` |

`analogLib` and `basic` are the standard Cadence libraries under `$CDSHOME/tools/dfII/etc/cdslib/artist/analogLib` and `$CDSHOME/tools/dfII/etc/cdslib/basic`; `cds.lib` defines them through `$CDSHOME`. `analogLib` is used by the write test bench `11t_cell_tb_wr`, by `sense_stage` (capacitors) and by the five Virtuoso testbenches (sources). The Spectre text benches under `testbenches/` do not use `analogLib`: their sources are Spectre built-in `vsource` (dc and pwl) and `capacitor` instances, and the cell is the subcircuit in `netlist/00_cell11t.scs`.

## 14. Licence features

| Use | Feature as reported by the tools |
|:--|:--|
| Spectre runs (every bench) | `Virtuoso_Multi_mode_Simulation` (listed in the "Feature usage summary" of the Spectre log) |
| Batch Virtuoso (netlisting in `00`, `01`, `10`; schematic reading) | "Virtuoso Framework License (111)" (checked out by `virtuoso -nograph`) |
| Virtuoso Schematic editor (GUI, to edit the cells) | not determined (no GUI session was logged in this package) |
| ADE / Maestro (the Virtuoso testbenches `tb_*`) | `Virtuoso_ADE_Assembler` and `Virtuoso_Adv_Node_Framework` are listed in the feature summary of the batch Virtuoso log of a Maestro run; the Spectre run inside it uses `Virtuoso_Multi_mode_Simulation`. `11t_cell_tb_wr` contains a Maestro setup that was not run for these results |

No licence server address or host name is part of the package.

## 15. Design parameters

| Parameter | Value |
|:--|:--|
| Cell transistors | table in section 18 (P1, P2 120n/45n; N3, N4 240n/45n; N5 to N11 120n/45n) |
| VDD | 1.1 V nominal; sweep 0.7, 0.8, 0.9, 1.0, 1.1 V plus 1.2 V (above rating, labelled so) |
| Underdrive voltage Vu (HWWLL / VWWLL during a search) | 0.75 V; sweep 0.55 to 1.10 V in 50 mV steps (08 underdrive) |
| Idle state | wordlines 0 V; bitlines and read lines at VDD, precharged |
| Wire capacitance, lumped on the sensed line | 6 fF on vertical lines (VBL, VRBL), 20 fF on horizontal lines (HBL, HRBL); 13 fF on both in the equal-cap check (06) |
| Precharge | one PMOS `g45p1svt` 480n/45n per sensed line, gate = PRE |
| Sense inverter (per sensed line) | PMOS 240n/45n, NMOS 120n/45n, 2 fF load on its output |
| Pulse edges | 20 ps rise and fall on every source |
| Standard cycle (read, OR, CAM characterisation pass) | PRE low (precharge on) until 1.0 ns of each cycle, then high; wordline on at 1.5 ns, off at 3.0 ns, cycle 4 ns (`sramlib.py`); 2.5 ns evaluate window for the CAM and Monte Carlo (wordline 1.5 to 4.0 ns, PRE off at 1.0 ns) |
| Tight self-timed cycles (frequency) | 5 cycles (read, OR and CAM), last one measured; wordline and PRE switch at the sense-output 50 % crossing; pulse = 1.03 x the measured t_eval |
| Search pulse width, CAM | 2.5 ns for all results; 3.5 ns for the ROW64 re-test |
| Temperatures | 27 C for all results; 80 C for the COL64 Monte Carlo and some corner checks; 0 C in some corner checks |
| Stored data | set by `nodeset` on Q and QB of every cell (VDD or 0) |
| Spectre analysis | `tran`, `errpreset=conservative`, `maxstep` 10 ps (20 ps and 50 ps in some benches), `save=allpub` or selected signals |

## 16. Spectre command line and options

```
spectre -64 tb.scs +escchars -format psfascii -raw psf =log psf/spectre.out
```

Run in a fresh `run_<timestamp>_<pid>/` folder by `scripts/run_spectre.sh`. A run counts only if the log contains "completes with 0 errors". Options line of the generated benches:

```
simulatorOptions options temp=<27|80|0> tnom=27 gmin=1e-12 reltol=1e-3 vabstol=1e-6 iabstol=1e-12
tran tran stop=<..> maxstep=<..> errpreset=conservative
```

The cell-operations bench (`testbenches/01_cell_ops_sramsim/input.scs`, made by Virtuoso) uses its own options (`temp=27 tnom=27 gmin=1e-12 scalem=1.0 scale=1.0`, `tran stop=40n errpreset=moderate`).

## 17. Monte Carlo reproducibility

The seeds were fixed. Each set is split over 8 parallel Spectre processes (`NSPLIT = 8`); process k uses `seed = seed0 + k` and `numruns` = (runs / 8), so a set is reproducible with the same Spectre version and model files. Statement: `montecarlo numruns=<n> seed=<s> variations=<v> savefamilyplots=yes`, with `tran ... errpreset=conservative strobeperiod=50p` inside it, Vu 0.75 V, VDD 1.1 V.

| Set | Section | `variations` | Temp | Runs | Search pulse | `seed0` (seeds used) | numruns per process |
|:--|:--|:--|:--|:--|:--|:--|:--|
| COL64 BCAM timing test | `mc` | `all` | 27 C | 200 | 2.5 ns | 1 (1 to 8) | 25 |
| COL64 BCAM | `mc` | `all` | 27 C | 1000 | 2.5 ns | 100 (100 to 107) | 125 |
| COL64 BCAM | `mc` | `all` | 80 C | 1000 | 2.5 ns | 200 (200 to 207) | 125 |
| ROW64 BCAM | `mc` | `all` | 27 C | 200 | 2.5 ns | 300 (300 to 307) | 25 |
| COL64 TCAM | `mc` | `all` | 27 C | 200 | 2.5 ns | 400 (400 to 407) | 25 |
| COL64 BCAM | `fs` | `mismatch` | 27 C | 200 | 2.5 ns | 500 (500 to 507) | 25 |
| ROW64 BCAM | `mc` | `all` | 27 C | 200 | 3.5 ns | 300 (300 to 307) | 25 |
| COL64 BCAM | `ss` | `mismatch` | 27 C | 200 | 2.5 ns | 600 (600 to 607) | 25 |
| COL64 BCAM | `sf` | `mismatch` | 27 C | 200 | 2.5 ns | 700 (700 to 707) | 25 |

Total 3400 runs. Seed blocks 1, 100, 200, 300, 400, 500, 600, 700 are distinct, so those sets are independent of each other; only the ROW64 3.5 ns set re-uses seeds 300 to 307 and so re-tests the same 200 samples as the 2.5 ns ROW64 set (checked: the minimum-Q column of the two per-run CSVs is identical in 200 of 200 rows). 3400 runs therefore contain 3200 independent samples. The `mc` section cannot be combined with a corner section (Spectre error SFE-59), hence the mismatch-only sets for `fs`, `ss`, `sf`. Spectre warns that the model parameter Pdiblc1 goes slightly negative (about -1e-5) for some samples.

## 18. Rebuild by hand

Subcircuit `cell11t`, pin order (as in `netlist/00_cell11t.scs`):

`VDD GND VBL VBLB HBL HBLB VRBL HRBL HWWLL HWWLR VWWLL VWWLR HRWL VRWL Q QB`

Internal node: `X` (floating when Q = 0 and the read path is off). All devices are `g45n1svt` (NMOS) or `g45p1svt` (PMOS), L = 45 nm, nf = 1, bulk = VDD for PMOS and GND for NMOS.

| Device | Type | Gate | Drain - source | W / L |
|:--|:--|:--|:--|:--|
| P1 | PMOS | QB | Q - VDD | 120n / 45n |
| P2 | PMOS | Q | QB - VDD | 120n / 45n |
| N3 | NMOS | QB | Q - GND | 240n / 45n |
| N4 | NMOS | Q | QB - GND | 240n / 45n |
| N5 | NMOS | HWWLL | VBL - Q | 120n / 45n |
| N6 | NMOS | HWWLR | VBLB - QB | 120n / 45n |
| N7 | NMOS | VWWLL | HBL - Q | 120n / 45n |
| N8 | NMOS | VWWLR | HBLB - QB | 120n / 45n |
| N9 | NMOS | Q | X - GND | 120n / 45n |
| N10 | NMOS | HRWL | VRBL - X | 120n / 45n |
| N11 | NMOS | VRWL | HRBL - X | 120n / 45n |

Eleven devices. P1/N3 and P2/N4 are the two cross-coupled inverters (output Q and QB). The shipped netlist also carries the layout-dependent parameters (as, ad, ps, pd, sa, sb, sd, sca, scb, scc, nrd, nrs) of the saved schematic; they are not needed for a functional rebuild.

Hierarchy (pin order of the schematic symbols):

- `11t_cell`: the 16 pins above (VDD, GND, the 6 bit/read lines, 4 write wordlines, 2 read wordlines, Q, QB).
- `row64` (392 ports): 64 instances `I<63:0>` of `11t_cell`. Six single ports HBL, HBLB, HRBL, HRWL, HWWLL, HWWLR are tied to the same pin of all 64 cells (they run along the row). Six buses VBL<63:0>, VBLB<63:0>, VRBL<63:0>, VRWL<63:0>, VWWLL<63:0>, VWWLR<63:0> give cell `I<k>` bit k. VDD and GND are shared. Q and QB are internal to the cells and are not ports (6 + 6 x 64 + 2 = 392).
- `array64x64` (770 pin bits): 64 instances `R<63:0>` of `row64`. Row `R<i>` connects HBL, HBLB, HRBL, HRWL, HWWLL, HWWLR to bit i of the array buses of the same name (each bus 64 bits), and connects each V bus straight through, bit for bit, to the array bus of the same name. VDD and GND are single array pins. Cell (row i, column k) is `R<i>.I<k>`.

The exact bus-by-bus wiring of both is listed (and was checked) in `results/10_array_structure.md`; the shipped schematic in `cadlib/sram11t` is the reference. Counts: 4096 `11t_cell` instances, 45056 MOS devices, 770 pin bits.

## 19. Run order and what was re-run from this package

| Step | Script | Approx. time | Re-run from this package |
|:--|:--|:--|:--|
| 00 | `scripts/00_netlist_cell.sh` | 15 s | yes (same netlist) |
| 01 | `scripts/01_cell_ops.sh` | 1 min | yes (same report) |
| 02 | `scripts/02_or_and_truth_tables.py 0.75` | 1 to 2 min (52 s measured) | yes (identical apart from the run: lines) |
| 03 | `scripts/03_bcam_3x3.py 0.75` | 1 min | no |
| 04 | `scripts/04_tcam_pairs.py` | not timed | no |
| 05 | `scripts/05_disturb_sweep.py`, `05_disturb_corners.py` | 1 min each | no |
| 06 | `scripts/06_line_read_or_nominal.py`, `06_equal_wire_cap.py` | 2 and 4 min | no |
| 07 | `scripts/07_vdd_sweep.py` | 2 min | no |
| 08 | `scripts/08_cam_table1.py`, `08_underdrive_sweep.py` | 2 min each | no |
| 09 | `scripts/09_monte_carlo.py 200 / 1000 / extra / extra2`, `09_monte_carlo_detection_time.py` | 7, 65, 25, 26 min | no |
| 10 | `scripts/10_array_netlist.sh` + `10_array_netlist_report.py` | 20 s | yes (same netlist and report) |
| 11 | `scripts/11_virtuoso_testbench.sh <cell> run` and the shipped Maestro setups opened as they are | 10 to 20 s per cell | yes, from an unzipped copy in another folder, for `tb_col64_read`, `tb_row64_read` and `tb_bcam3x3_col` (identical values to the working folder: t_eval 293.16 ps, t_pre 92.75 ps, f 2591.26 MHz; 589.80 / 189.67 / 1282.93; ML_min_1 = 1.1118 V); the generators `gen_vtb.py`, `gen_bcam_vtb.py` and `gen_mae.py` reproduce the shipped scripts byte for byte |
| 12 | `scripts/12_periphery_sensitivity.py` | 20 s per case | yes for `pre240` (289.1 ps, 169.7 ps, 2179.6 MHz, 11.519 fJ, as in the table); the other four cases were not repeated from the package |

Steps 03 to 09 were run in the working folder from which this package was copied; the package changes only paths (and the files are otherwise the same), but those steps were not repeated from the package. The results in `results/` are those runs.

## 20. Virtuoso testbenches (added 2026-11-25)

The Spectre benches of sections 5 to 19 are generated text. To look at the circuits and waveforms in Virtuoso and Maestro (ADE), the periphery cell `sense_stage` and five testbench schematics were added to the library `sram11t` as new cells. No existing cell was changed.

| Cell | Views | What it is |
|:--|:--|:--|
| `sense_stage` | schematic, symbol | one sensed line: precharge PMOS 480n/45n (gate PRE), wire capacitor `cwire` (cell parameter, default 6f), sense inverter PMOS 240n/45n + NMOS 120n/45n, 2 fF on the output. Pins VDD GND LINE PRE SENSE |
| `tb_col64_read` | schematic, maestro | COL64 row-wise read: 64 `11t_cell` on a shared VRBL (victim Q = 1, 63 cells Q = 0), `sense_stage` with 6 fF |
| `tb_row64_read` | schematic, maestro | ROW64 column-wise read with the cell `row64` (shared HRBL), `sense_stage` with 20 fF |
| `tb_col64_or` | schematic, maestro | COL64 column-wise OR (operand A = 1, B = 0, 62 cells Q = 0), 6 fF |
| `tb_row64_or` | schematic, maestro | ROW64 row-wise OR, `row64`, 20 fF |
| `tb_bcam3x3_col` | schematic, maestro | 3x3 column-wise BCAM, stored rows 111 / 011 / 101, search 110 (rows 0 and 1 at Vu = 0.75 V on HWWLL, row 2 HRWL = VDD), two `sense_stage` per column |

**How to open one.**
1. Start Virtuoso with `./run_virtuoso.csh` (or export `PROJ_ROOT` and `PDK_DIR` yourself, see section 4). The Maestro setups refer to `$PROJ_ROOT` and `$PDK_DIR`; if Virtuoso is started without them the model file and the nodeset file are not found.
2. If the library was already open, or after copying the folder: Library Manager, View > Refresh.
3. Library `sram11t`, pick the cell, open the view `schematic` (the circuit) or `maestro` (ADE Assembler/Explorer with the test `tran1`). Run it from the Maestro window or with `scripts/11_virtuoso_testbench.sh <cell> run` (batch, no GUI, prints the values).

**Stored bits are not in the schematic.** They are Spectre `nodeset` statements in `sim/virtuoso_tb/nodesets_<cell>.scs` (victim or operand A stores 1, every other cell 0; the BCAM file lists all nine bits), attached to the test as a definition file (Setup > Simulation Files > Definition Files). analogLib has no nodeset cell. The stimulus (PWL points of PRE and of the wordlines, stop time) was copied from the last measured run of the generated Spectre bench and is in the source parameters of the `vpwl` sources; the same numbers are in `sim/virtuoso_tb/stim_<cell>.json`.

**Setup of each test.** Models `$PDK_DIR/models/spectre/gpdk045.scs` section `tt`, 27 C, VDD 1.1 V, `tran` with the stop time of the reference run, `maxstep` 10 ps, `errpreset` conservative. Outputs: PRE, the wordline(s), LINE, SENSE and the stored Q of the victim; the read and OR tests have the expressions `t_eval = cross(SENSE, 0.55, 5, rising) - cross(WL0, 0.55, 5, rising)`, `t_pre = cross(LINE, 1.045, 5, rising) - cross(PRE, 0.55, 5, falling)` and `f_MHz = 1e-6/(t_eval + t_pre)` on cycle 5 of 5 (the steady-state cycle, as in the generated benches); the BCAM test has `ML_min_0..2`, the lower match-line voltage of each column at 2.99 ns. The thresholds are fixed for VDD = 1.1 V.

**Which Maestro run is the final one.** The package ships the setups without any history or results. The first run you make is `Interactive.0` (results go to `~/simulation/sram11t/<cell>/maestro/results/maestro/`, and the history list in the GUI). In the working folder where the numbers below were made each cell has several runs; the final run of each cell is the one with the highest `Interactive.N` (it is the one that gives the numbers of `results/11_virtuoso_tb.md`).

| Test | t_eval [ps] | t_pre [ps] | f [MHz] | generated Spectre bench: t_eval / t_pre / f |
|:--|:--|:--|:--|:--|
| tb_col64_read | 293.2 | 92.8 | 2591.3 | 293.2 / 92.7 / 2591.2 |
| tb_row64_read | 589.8 | 189.7 | 1282.9 | 590.0 / 189.5 / 1282.9 |
| tb_col64_or | 293.3 | 92.7 | 2590.6 | 293.4 / 92.7 / 2590.0 |
| tb_row64_or | 589.9 | 189.6 | 1282.8 | 590.2 / 189.4 / 1282.7 |

`tb_bcam3x3_col`: only column 1 (stored 110) keeps both match lines high (ML_min_1 = 1.112 V; columns 0 and 2: about 0 V), as in `results/03_bcam_3x3.md`. Details and the comparison table: `results/11_virtuoso_tb.md`.

**Regenerating.** `scripts/gen_vtb.py` (testbench schematics, as SKILL scripts `virtuoso_testbench_skill/11_tb_*.il`), `scripts/gen_bcam_vtb.py` (BCAM schematic script, Maestro setup and nodeset file) and `scripts/gen_mae.py` (Maestro setups `21_mae_*.il` and nodeset files). Without the reference runs (not shipped) they take the numbers from `sim/virtuoso_tb/stim_*.json`. The scripts that create a cell refuse to overwrite an existing cell. `sense_stage` is created by `virtuoso_testbench_skill/10_create_sense_stage.il`; in this package all cells already exist.

**Known limits.** (1) The precharge and sense devices drawn in Virtuoso carry the PDK parameters `sca`, `scb`, `scc` (226.0, 0.117, 0.028, the defaults of a 120n device) and `nrd`, `nrs`, which the inline devices of the generated benches leave out; batch SKILL cannot run the PDK callback that recomputes them for 480n and 240n. The effect is inside the deviations above. (2) The Maestro setups keep `$PROJ_ROOT` and `$PDK_DIR` unexpanded; Virtuoso writes them into the netlist and Spectre expands them (checked by running the shipped setups from an unzipped copy in another folder). The `projectDir` field stored in the setup (`$HOME/simulation/...`) is only a default; a run goes to `~/simulation` of the shell that started Virtuoso. (3) A testbench with the whole `array64x64` and a row-wise 3x3 BCAM testbench were not built.

## 21. Periphery (precharge and sensing)

The paper gives no precharge or sense-amplifier sizes, so these are our assumptions (details in `docs/periphery.md`):

- Precharge: one PMOS 480n/45n per sensed line (decision D7, used in all benches).
- Sensing: one inverter per single-ended line, PMOS 240n/45n and NMOS 120n/45n, with 2 fF on its output (D8, team decision 2026-11-17, used in all benches).
- Wire capacitance, lumped on the sensed line: 6 fF on vertical lines, 20 fF on horizontal lines (D9, D10).
- The periphery is drawn in Virtuoso only in `sense_stage`; in the generated Spectre benches it is written inline by `Bench.line()` in `scripts/sramlib.py`. `g45p1svt` / `g45n1svt` are the Spectre model names of the same devices as the Virtuoso cells `pmos1v` / `nmos1v`.
- The AND of the two match lines of a CAM word is not a gate: each line has its own sense inverter and the "both lines stayed high" decision is made in the post-processing scripts.
- The sense output crosses 50 % of VDD when the line is at about 0.32 V (about 71 % down). This is not the inverter's static switching point (about 0.56 V from a DC sweep): the output reaches 50 % about 104 ps (COL64; 161 ps on ROW64) after the line passes it, and the line keeps falling meanwhile (see `docs/periphery.md`).
- Sensitivity (COL64 row-wise read, `results/12_periphery_sensitivity.md`): precharge 240n / 960n changes f by -15.9 % / +9.9 % and E by -0.3 % / +2.6 %; sense inverter 120n/120n and 480n/240n change f by -7.4 % / +3.9 % and E by +4.4 % / 0.0 %. So f moves by -16 % to +10 % and E by at most 4.4 %.
