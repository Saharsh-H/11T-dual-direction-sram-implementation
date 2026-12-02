# 11T SRAM cell with dual-direction in-array logic and CAM operations (Cadence gpdk045)

Replication of Wei, Cui, Zhang, Zhang, "An 11T SRAM Cell for the Dual-Direction In-Array Logic/CAM Operations", IEEE TCAS-II 71(4), April 2024, [doi:10.1109/TCSII.2023.3337119](https://doi.org/10.1109/TCSII.2023.3337119).
This is a re-implementation of a published design for a course project, not original circuit work, and it is not affiliated with the paper's authors.
The paper uses TSMC 65 nm at 1.2 V; we use the Cadence generic 45 nm kit (GPDK045) at 1.1 V, so **trends are compared, not absolute numbers**.

![11T cell schematic](images/11t_cell.png)

## What is here

- **Cell and array** (Virtuoso library `cadlib/sram11t`): the 11T cell (schematic, symbol, floorplan-only layout), `row64`, and the 64x64 `array64x64`.
- **Verified by Spectre simulation** (tt, 27 C, 1.1 V): write, hold and read in both directions; OR/AND of two cells; 3x3 BCAM and TCAM; the one-sided disturb limit and the underdrive voltage (0.75 V); read, OR and CAM frequency and energy on 64-cell lines and words; VDD sweep 0.7 to 1.2 V; Monte Carlo of the CAM worst case (3400 runs, no cell flipped).
- **Five Virtuoso/Maestro testbenches** with a drawn precharge and sense stage (`sense_stage`), matching the generated Spectre benches within 0.11 %.
- **Not done:** routed/DRC-checked layout, electrical simulation of the full 64x64 array (it is checked structurally only), the paper's process-corner table.

## Headline results (paper vs ours, nominal VDD)

| Quantity | Paper | Ours |
|:--|:--|:--|
| Row-wise read frequency / energy | 556 MHz / 15.73 fJ per bit | 2591 MHz / 11.55 fJ per bit |
| Column-wise read frequency / energy | 543 MHz / 15.76 fJ per bit | 1283 MHz / 21.03 fJ per bit |
| BCAM (column-wise) frequency / energy | 407 MHz / 0.62 fJ per bit | 1100 MHz / 0.196 fJ per bit |
| CAM worst case, Monte Carlo | 1000 runs, no flip | 3400 runs, 0 failures |

Trends reproduced: frequency and energy rise with VDD; CAM is slower than read/logic and its energy per bit is far lower (the CAM figure is one whole-word search divided by 64 bits, so this is not like-for-like with read energy); no data flip in the CAM worst case.
The row-wise and column-wise results differ by about 2x only because of our assumed wire capacitance (6 fF vs 20 fF); with equal capacitance they agree.
Full tables: `results/00_summary.md` and `docs/decisions_and_limitations.md`.

## Assumptions the paper leaves open

Precharge is one PMOS 480n/45n per sensed line; sensing is an inverter (PMOS 240n/45n, NMOS 120n/45n, 2 fF load); wire capacitance is lumped (6 fF vertical, 20 fF horizontal). Frequency and energy definitions are ours. Details and sensitivity: `docs/periphery.md`, `docs/decisions_and_limitations.md`.

## Quick start

Needs:
- Cadence Virtuoso/Spectre (IC 23.1) and a `csh`/`tcsh` binary (the scripts call Cadence through `csh -f`).
- The GPDK045 v6.0 kit from Cadence (not included).
- Python 3.7 or newer (checked on 3.11 and 3.14). On some Linux machines the default `python3` is older (RHEL/CentOS 8 has 3.6): check with `python3 --version`, and if it is too old put a newer one first on `PATH` (conda, or a venv) before running anything below.
- matplotlib, only for the figures. The Spectre benches (e.g. script 02) need no extra package.

```
python3 -m pip install -r requirements.txt
export PDK_DIR=/path/to/gpdk045_v_6_0          # folder that contains gpdk045/ and models/; skip if the kit is unpacked into model_files/
export CADENCE_SETUP=/path/to/cadence_setup.csh  # YOUR site's csh file that sets CDSHOME, PATH and the licence
python3 scripts/02_or_and_truth_tables.py 0.75   # about 1 to 2 minutes; ends with "OVERALL ... ALL PASS"
```

Notes for a first run:
- `CADENCE_SETUP` must be set. If it is not, the default is `~/cshrc_new` (the lab machine this was run on), which will not exist on your machine. In csh/tcsh use `setenv` instead of `export`.
- The scripts load `setup.sh` themselves and can be started from any folder. `setup.csh` is only for csh users who want the same variables in their shell: `cd` into this folder first, then `source setup.csh`.
- Every script **overwrites** its report in `results/` (the shipped copy), and the new file can contain the absolute path of your run folder (script 02 does). Keep the shipped numbers with `git checkout results/` (or a copy of the folder) before re-running.
- Run output goes to `sim/` and `logs/` and is ignored by git.
- `scripts/11_virtuoso_testbench.sh` also writes outside this folder, to `~/simulation/sram11t/<cell>/maestro/results/`; an existing `Interactive.0` run there is replaced.
- Interactive work: `./run_virtuoso.csh` (set `PDK_DIR` and `CADENCE_SETUP` in the same shell first). The Maestro setups find the model file through `$PDK_DIR`, so Virtuoso must be started from a shell where `PDK_DIR` is set, otherwise the model path `$PDK_DIR/models/spectre/gpdk045.scs` cannot be resolved.
- If a script says `cell11t.scs is stale or missing`, run `scripts/00_netlist_cell.sh` first (it rebuilds the cell netlist from the saved schematic).
- All benches and outputs: `docs/technical_details.md`.

## Folder layout

```
cadlib/sram11t/   Virtuoso library (cells, symbols, Maestro testbenches)
netlist/          cell subcircuit and verified 64x64 array netlist
scripts/          numbered bench drivers (00 to 12) and helper modules
testbenches/      representative generated Spectre netlists (see INDEX.md)
results/          result tables (.md/.csv) and figures (.png)
docs/             decisions and limitations, periphery, technical details (setup and reproduction guide)
cadence_skill/, virtuoso_testbench_skill/   batch SKILL scripts
images/, model_files/, sim/, logs/   figures, PDK location, run output
```

## More

- `docs/technical_details.md`: environment, every bench, definitions, Monte Carlo seeds, hierarchy, Virtuoso testbenches.
- `docs/decisions_and_limitations.md`: decisions D1 to D17, why we chose them, the detailed paper-versus-ours table, and the limitations.

---

This project was implemented as part of the **Digital CMOS VLSI Design course at IIIT Bangalore**.

**Contributors:**
- Abel B Aliyas
- Karan Kandpal
- Pranava Swarup
- Saharsh S Hiremath
- Shashiraj Y Rao
- Yash Sultania
