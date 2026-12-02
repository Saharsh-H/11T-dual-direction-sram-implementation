# Representative generated testbenches

These are Spectre netlists written by the scripts (`scripts/NN_*.py`), one or two per bench family, copied from the final runs. The scripts regenerate them (and many more) when run; they are shown so that a netlist can be read without running anything.
`<PDK_DIR>` stands for the GPDK045 kit folder and `<PROJ_ROOT>` for the project folder (the generated netlists contain the absolute paths of the machine they were made on). The cell is the subcircuit `cell11t` from `netlist/00_cell11t.scs`.
Monte Carlo files contain an `mc1 montecarlo` analysis with `variations=all` and the model section `mc`.

| File | Bench | What it simulates | Paper item |
|:--|:--|:--|:--|
| `02_or_and_truth_tables__or_col.scs` | `scripts/02_or_and_truth_tables.py` | Column-wise OR, 2 cells x 4 cases | Fig. 1e-f |
| `02_or_and_truth_tables__or_row.scs` | `scripts/02_or_and_truth_tables.py` | Row-wise OR, 2 cells x 4 cases | Fig. 1e-f |
| `02_or_and_truth_tables__and_col_vu750.scs` | `scripts/02_or_and_truth_tables.py` | AND on VBL, underdrive 0.75 V | (extra) |
| `02_or_and_truth_tables__and_row_vu750.scs` | `scripts/02_or_and_truth_tables.py` | AND on HBL, underdrive 0.75 V | (extra) |
| `03_bcam_3x3__bcam_col_vu750.scs` | `scripts/03_bcam_3x3.py` | Column-wise BCAM 3x3, search 110 | Fig. 2 |
| `03_bcam_3x3__bcam_row_vu750.scs` | `scripts/03_bcam_3x3.py` | Row-wise BCAM 3x3, search 110 | Fig. 2 |
| `03_bcam_3x3__bcam_speed_col_vu750.scs` | `scripts/03_bcam_3x3.py` | Speed test: mismatches through the underdriven path only | Fig. 2 (supporting) |
| `04_tcam_pairs__tcam_col_vu750.scs` | `scripts/04_tcam_pairs.py` | Column-wise TCAM pairs, 6 cases | Fig. 2 (TCAM half) |
| `04_tcam_pairs__tcam_row_vu750.scs` | `scripts/04_tcam_pairs.py` | Row-wise TCAM pairs, 6 cases | Fig. 2 (TCAM half) |
| `05_disturb_sweep__disturb_coarse.scs` | `scripts/05_disturb_sweep.py` | One-sided disturb sweep, 0.40-1.10 V, 5 ns plateau | supports the underdrive choice |
| `05_disturb_sweep__disturb_fine_rQ1.scs` | `scripts/05_disturb_sweep.py` | Refinement around the flip voltage, 20 ns plateau | supports the underdrive choice |
| `05_disturb_corners__disturb_corner_fs_27.scs` | `scripts/05_disturb_corners.py` | Disturb sweep at the fs corner | supports the underdrive choice |
| `06_line_read_or_nominal__m4_col64_read_dis_p2_v1100_tt27.scs` | `scripts/06_line_read_or_nominal.py` | COL64 row-wise read, tight self-timed cycles (discharge case) | Fig. 3 (nominal point) |
| `06_line_read_or_nominal__m4_col64_read_leak_p1_v1100_tt27.scs` | `scripts/06_line_read_or_nominal.py` | COL64 read, leakage worst case (victim 0, others 1) | Fig. 3 (supporting) |
| `06_line_read_or_nominal__m4_row64_or_dis_p2_v1100_tt27.scs` | `scripts/06_line_read_or_nominal.py` | ROW64 row-wise OR, tight cycles | Fig. 4 (nominal point) |
| `06_equal_wire_cap__m4_col64_read_dis_p2_v1100_tt27_c13f.scs` | `scripts/06_equal_wire_cap.py` | COL64 read with 13 fF wire cap (equal-cap check) | supporting |
| `08_cam_table1__m5_col64_bcam_single_p2_v1100_tt27.scs` | `scripts/08_cam_table1.py` | COL64 BCAM word, one mismatching bit (slowest), tight cycles | Table I |
| `08_cam_table1__m5_col64_bcam_worst_p1_v1100_tt27.scs` | `scripts/08_cam_table1.py` | COL64 BCAM word, worst case stored 10..0, search 11..1 | Table I / Fig. 5 setup |
| `08_cam_table1__m5_row64_bcam_single_p2_v1100_tt27.scs` | `scripts/08_cam_table1.py` | ROW64 BCAM word, one mismatching bit | Table I |
| `08_cam_table1__m5_col64_tcam_single_p2_v1100_tt27.scs` | `scripts/08_cam_table1.py` | COL64 TCAM word (32 digits), one mismatching digit | Table I |
| `08_cam_table1__m5_col64_bcam_match1_p2_v1100_tt27.scs` | `scripts/08_cam_table1.py` | COL64 BCAM word, full match | Table I |
| `09_monte_carlo__mc_col64_m1000_27_s0.scs` | `scripts/09_monte_carlo.py` | Monte Carlo (mc section): three 64-cell words, 125 runs of the 1000-run set, seed 100 | Fig. 5 |
| `09_monte_carlo__mc_row64_bcam_mc_w35_x200_s0.scs` | `scripts/09_monte_carlo.py` | Monte Carlo, ROW64, 3.5 ns search pulse, 25 runs of the 200-run set | Fig. 5 (supporting) |
| `01_cell_ops_sramsim/` | `scripts/01_cell_ops.sh` | Cell-operations sequence (OCEAN netlist `input.scs`, its stimulus `stimulus.scs`, ADE include `ade_e.scs`): row/column write, hold, row/column read | Fig. 1c-d |
| `01_cell_ops_manual_write_bench/` | `scripts/01_cell_ops.sh` | Row-wise write bench drawn in Virtuoso (`11t_cell_tb_wr`), netlist exported by ADE | Fig. 1c-d |
