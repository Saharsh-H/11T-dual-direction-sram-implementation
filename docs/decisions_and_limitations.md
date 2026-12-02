# Decisions, choices and limitations

What the original paper leaves open, what we chose, how our results compare with the paper's, and the limitations. Decision IDs D1 to D17 are used throughout the repository. Result files are in `results/`; the short results table is `results/00_summary.md`.

## 1. Decisions the paper leaves to us (D1 to D17)

| ID | Item | Starting value | Final value | Status |
|:--|:--|:--|:--|:--|
| D1 | Sizes P1, P2 (W/L) | 120n / 45n (gpdk045 min W 120n, min L 45n) | 120n / 45n (P1, P2; fingers 1) | decided (v1) |
| D2 | Sizes N3, N4 | 240n / 45n (gpdk045 min W 120n, min L 45n) | 240n / 45n (N3, N4; fingers 1) | decided (v1) |
| D3 | Sizes N5–N8 (all four equal) | 120n / 45n (gpdk045 min W 120n, min L 45n) | 120n / 45n (N5, N6, N7, N8; fingers 1) | decided (v1) |
| D4 | Sizes N9–N11 (paper: minimum) | 120n / 45n (gpdk045 min W 120n, min L 45n) | 120n / 45n (N9, N10, N11; fingers 1) | decided (v1) |
| D5 | Nominal VDD and sweep range | 1.0 V; sweep 0.6–1.0 V | 1.1 V nominal (gpdk045 Model Report); sweep 0.7–1.1 V in 0.1 V steps, plus 1.2 V labelled "above nominal" | decided 2026-11-13 |
| D6 | CAM/AND underdrive voltage on HWWLL / VWWLL | sweep 0.4 V to VDD in 50 mV steps | 0.75 V | decided: 0.75 V (team, 2026-11-17) |
| D7 | Precharge device | one PMOS per line, 480n / 45n | 480n / 45n used in all benches | used in all benches |
| D8 | Sense circuit | inverter on each single-ended line | pmos1v 240n/45n, nmos1v 120n/45n, 2 fF load on the output (team decision 2026-11-17) | decided |
| D9 | Wire capacitance, vertical lines (VBL, VBLB, VRBL) | 6 fF lumped | 6 fF used (on top of the 64 cells' own drain capacitance) | used |
| D10 | Wire capacitance, horizontal lines (HBL, HBLB, HRBL) | 20 fF lumped | 20 fF used; all horizontal-line speeds depend on this assumption | used |
| D11 | Frequency definition | f = 1 / (t_pre + t_eval), see section 6 | as defined, on a tight self-timed cycle (wordline and PRE switch when the sense output crosses 50 %; t_pre from the line level at that moment to 95 % VDD); CAM: t_eval of the slowest mismatch + the largest t_pre | used |
| D12 | Energy-per-bit definition | see section 6 | net energy delivered by all sources from wordline 50 % rise until the line is back at 95 % VDD (ideal PRE/wordline sources net to about zero, so this is nearly the supply energy); CAM: whole word, one search, divided by 64 (BCAM) or 32 digits (TCAM) | used |
| D13 | Monte Carlo: runs, what varies, pass rule | 200 then 1000 runs; process + mismatch; no flip and correct match output. gpdk045.scs has section `mc` (process); mismatch stats are included in every corner incl. `tt` | 200 runs at 27 C (timing), then 1000 runs at 27 C and 1000 at 80 C; Spectre `montecarlo variations=all` with section `mc` (process + mismatch); pass = none of 192 cells changes state and mismatch/match outputs are correct | done 2026-11-17, 0 failures |
| D14 | Temperatures | 27 °C and 80 °C | 27 C for all results; 80 C for the Monte Carlo and a few corner checks | used |
| D15 | Idle state of unused lines | all wordlines 0; all bitlines and read lines held at VDD | used in all benches (unused lines tied to VDD / 0) | used |
| D16 | TCAM organisation | 2 adjacent cells per ternary digit; 0 = (0,0), 1 = (1,1), X = (Q1=1, Q2=0) | confirmed on 2-cell pairs, both directions: search 1 drives cell 1 only (HWWLL/VWWLL at Vu, mismatch iff Q1=0), search 0 drives cell 2 only (HRWL/VRWL at VDD, mismatch iff Q2=1); match = both match lines high | verified 2026-11-17 (results/04_tcam_pairs.md) |
| D17 | Which operation "logic" in Fig. 4 means | OR | OR for the frequency/energy results; AND truth tables on VBL and HBL are separate (S5) | used |

## 2. What the paper does not specify and the basis for our choices

Same decisions as above, with the reason for each, plus the choices that have no D number (data pattern, CAM worst case, array size, stored data, simulator).

| Item | Paper | Our choice | Basis |
|:--|:--|:--|:--|
| Technology and supply | TSMC 65 nm, 1.2 V | Cadence gpdk045, VDD 1.1 V nominal (D5); sweep 0.7 to 1.1 V in 0.1 V steps plus 1.2 V labelled "above nominal" | gpdk045 Model Report lists 1.1 V devices |
| Transistor sizes (D1 to D4) | minimum size for the read stack; others not given | P1, P2 120n/45n; N3, N4 240n/45n; N5 to N8 120n/45n; N9 to N11 120n/45n | gpdk045 minimum W 120 nm, L 45 nm; cross-checked from the saved schematic |
| Precharge (D7) | not given | one PMOS 480n/45n per sensed line | our choice |
| Sensing (D8) | not given | inverter on each single-ended line: pmos 240n/45n, nmos 120n/45n, 2 fF load | team decision 2026-11-17 |
| Wire capacitance (D9, D10) | not given | 6 fF on vertical lines, 20 fF on horizontal lines, lumped, on top of the 64 cells' own drain capacitance | plan values; with equal caps the two directions agree to 0.0 % (results/06_equal_wire_cap.md) |
| Underdrive voltage on HWWLL / VWWLL (D6) | not stated | 0.75 V | worst-corner one-sided flip voltage (0.875 V at fs) minus at least 100 mV, rounded down to 50 mV; tt flip is 0.950 V (results/05_disturb_sweep.md); lowest readable single mismatch 0.65 V (column-wise) / 0.70 V (row-wise) in a 2.5 ns window (results/08_underdrive_sweep.md) |
| Frequency (D11) | not defined | f = 1/(t_eval + t_pre) on a tight self-timed cycle: wordline and precharge switch when the sense-inverter output crosses 50 %; t_eval = wordline 50 % rise to sense output 50 %; t_pre = PRE 50 % to the line at 95 % VDD; five cycles, last one measured | plan section 6; CAM: t_eval of the slowest mismatch plus the largest t_pre |
| Energy per bit (D12) | not defined | net energy delivered by all sources from wordline 50 % rise until the line is back at 95 % VDD, for the discharging case; ideal PRE and wordline sources net to about zero, so this is nearly the supply energy. CAM: one search of the whole 64-cell word, divided by 64 (BCAM) or by 32 ternary digits (TCAM) | plan section 6 |
| Data pattern for read and OR | not given | discharge case: victim 1, other 63 cells 0 (OR: one operand 1, other 0); leakage case: victim 0 (OR: both operands 0), other cells 1; the line must stay high for 2.5 ns | worst cases for delay and for leakage |
| CAM worst case | stored 10..0, search 11..1 | same; plus a single mismatch (stored 1..10) for the speed and a full match for the no-false-mismatch check | results/08_cam_table1.md |
| Idle state (D15) | not given | wordlines 0; bitlines and read lines held at VDD; read lines precharged | plan |
| TCAM organisation (D16) | 2 cells per digit | 0 = (0,0), 1 = (1,1), X = (1,0); search 1 drives cell 1 only (underdriven write wordline, mismatch iff Q1 = 0), search 0 drives cell 2 only (read wordline, mismatch iff Q2 = 1) | verified on pairs and on 32-digit words (results/04_tcam_pairs.md, 08_cam_table1.md) |
| "Logic" operation (D17) | OR (and AND) | OR for the frequency and energy results; AND truth table on VBL and HBL with underdriven wordlines | results/02_or_and_truth_tables.md |
| Array size | 64x64 | one 64-cell line or word: COL64 (shared VBL, VBLB, VRBL) and ROW64 (shared HBL, HBLB, HRBL); 64 explicit instances of the cell subcircuit | plan |
| Temperatures (D14) | 300 K | 27 C for all results; 80 C for the Monte Carlo (and a few corner checks) | plan |
| Monte Carlo (D13) | 1000 runs, no flip | gpdk045 `mc` section (process + mismatch): 1000 runs at 27 C and 1000 at 80 C on the column-wise worst case; 200 runs each on the row-wise worst case, the TCAM worst case, and the fs corner with mismatch only. Pass = no cell changes state and the match outputs are correct | results/09_monte_carlo_1000.md, 09_monte_carlo_extra.md, 09_monte_carlo_extra2.md |
| Stored data | written by the array | set by `nodeset` at the start of each run (write operations are shown separately in results/01_cell_ops.png) | simulation setup |
| Simulator | not given | standalone Spectre 23.1, psfascii output, `errpreset=conservative`, ideal pulse sources with 20 ps edges | |

## 3. Results: paper vs ours (nominal VDD)

| Quantity | Paper | Ours (nominal VDD) | Notes |
|:--|:--|:--|:--|
| Row-wise read frequency | 556 MHz | 2591 MHz | COL64 (VRBL, 6 fF); tight self-timed cycle, t_eval 293 ps + t_pre 93 ps; 1.1 V tt 27 C; results/06_line_read_or_nominal.md |
| Row-wise read energy | 15.73 fJ/bit | 11.55 fJ/bit | COL64 (VRBL, 6 fF); net energy of all sources over the cycle (E_VDD 11.63 fJ); leakage case passes |
| Column-wise read frequency | 543 MHz | 1283 MHz | ROW64 (HRBL, 20 fF); tight self-timed cycle, t_eval 590 ps + t_pre 189 ps; 1.1 V tt 27 C; results/06_line_read_or_nominal.md |
| Column-wise read energy | 15.76 fJ/bit | 21.03 fJ/bit | ROW64 (HRBL, 20 fF); net energy of all sources over the cycle (E_VDD 21.12 fJ); leakage case passes |
| Column-wise logic frequency | 595 MHz | 2590 MHz | COL64 (VRBL, 6 fF); tight self-timed cycle, t_eval 293 ps + t_pre 93 ps; 1.1 V tt 27 C; results/06_line_read_or_nominal.md |
| Column-wise logic energy | 17.94 fJ/bit | 11.55 fJ/bit | COL64 (VRBL, 6 fF); net energy of all sources over the cycle (E_VDD 11.61 fJ); leakage case passes |
| Row-wise logic frequency | 585 MHz | 1283 MHz | ROW64 (HRBL, 20 fF); tight self-timed cycle, t_eval 590 ps + t_pre 189 ps; 1.1 V tt 27 C; results/06_line_read_or_nominal.md |
| Row-wise logic energy | 17.98 fJ/bit (printed as "J/bit") | 21.02 fJ/bit | ROW64 (HRBL, 20 fF); net energy of all sources over the cycle (E_VDD 21.10 fJ); leakage case passes |
| Column-wise BCAM frequency | 407 MHz | 1100 MHz | COL64, slowest mismatch (1 bit via the underdriven path), 785 + 124 ps; Vu 0.75 V; row-wise BCAM (ROW64): 554 MHz measured, 304 MHz guard-banded (slowest of 200 Monte Carlo runs 3.03 ns + t_pre 0.26 ns, needs a 3.5 ns search pulse); results/08_cam_table1.md, 09_monte_carlo_extra2.md |
| Column-wise BCAM energy | 0.62 fJ/bit | 0.196 fJ/bit | COL64, 1-bit mismatch; worst case (63 mismatches) 0.475, full match 0.002; row-wise BCAM 0.342 fJ/bit |
| Column-wise TCAM frequency | 407 MHz | 1151 MHz | COL64, 32 digits, slowest mismatch 747 + 122 ps; row-wise TCAM (ROW64): 568 MHz |
| Column-wise TCAM energy | 1.38 fJ/bit | 0.359 fJ/digit | E per ternary digit (0.179 fJ per cell); worst case 0.876, full match 0.001; row-wise TCAM 0.654 fJ/digit |
| Monte Carlo, CAM worst case | 1000 runs, no flip | 1000 runs at 27 C and 1000 at 80 C, no flip, no wrong match output | column-wise COL64, three 64-cell words (worst case 10..0, single mismatch 1..10, full match 1..1), gpdk045 `mc` (process + mismatch), Vu 0.75 V, 2.5 ns pulse. Lowest Q of a stored 1: mean 0.982 V, sigma 38 mV, worst 0.771 V (27 C); 0.979 V, 36 mV, 0.827 V (80 C). Single-mismatch line ends at 0.31 V mean, 0.38 V worst (trip 0.55 V). results/09_monte_carlo_1000.md |
| Cell area | 1.424 µm² (2.26 × 0.63 µm) | not measured (layout dropped, see limitation 12); estimate only | stretch |
| Underdrive voltage | not stated | 0.75 V | one-sided disturb flips at 0.950 V (tt); corruption on COL64/ROW64 first at Vu >= 1.00 V; lowest readable single mismatch 0.65 V (COL64) / 0.70 V (ROW64) in a 2.5 ns window; results/08_underdrive_sweep.md |

## 4. Limitations

1. Different technology (gpdk045, a generic PDK, 1.1 V) from the paper (TSMC 65 nm, 1.2 V): only trends can be compared, not absolute numbers. Our frequencies are higher than the paper's, probably in part because the periphery is ideal (not verified).
2. The periphery is idealised: ideal pulse sources for wordlines and data, one PMOS precharge, inverter sensing, no decoders, timing generator or drivers. Energy therefore excludes driver energy.
3. One 64-cell line or word stands in for the 64x64 array, with lumped wire capacitance estimated by us, not extracted from a layout. The cell layout is floorplanned (placement of all 11 devices), not routed or DRC-checked, and the area is an estimate, not measured.
4. Frequency and energy definitions are ours (the paper gives none). The tight self-timed cycle gives an upper bound on frequency.
5. Horizontal-line speed and energy (column-wise read and OR, row-wise CAM) depend on our 20 fF wire-capacitance assumption. With equal caps on both directions the results are identical to 0.0 %; the 2x asymmetry in the main table is only this assumption.
6. The row-wise underdriven path is marginal. The one-sided flip voltage drops from 0.950 V (tt) to 0.875 V (fs) while Vu is 0.75 V (125 mV margin), and on ROW64 a single mismatch takes 1.4 ns on average (sigma 0.31 ns) of the 2.5 ns window. In the row-wise Monte Carlo 2 of 200 runs did not resolve the single mismatch within a 2.5 ns window (no cell flipped); with a 3.5 ns window all 200 resolve (slowest 3.03 ns, mean 1.39 ns, sigma 0.34 ns). The ss corner is about 2x slower than tt on COL64 (mean 1.30 ns vs 0.65 ns), so ROW64 at ss would probably not resolve within 3.5 ns; it was not run. A CAM search pulse is shared by every word of an array, so the ROW64 CAM frequency has to be set by the slowest word: 554 MHz measured nominally, about 304 MHz guard-banded to the slowest of 200 runs (266 MHz if set by the 3.5 ns window). The column-wise Monte Carlo sets (2 x 1000 runs, 200 TCAM, 200 fs + mismatch) had no such case.
7. The Monte Carlo covers the tt/mc statistical model at 27 C and 80 C for the column-wise worst case, and 200 runs each for ROW64, TCAM and fs + mismatch only. The PDK does not allow the `fs` corner and the `mc` section together, so process skew and random process variation were not combined. ss and sf were run with mismatch-only Monte Carlo on COL64 (200 runs each, no failures), not on ROW64. Spectre warns that the model parameter Pdiblc1 goes slightly negative (about -1e-5) for some samples of the PDK's statistical model.
8. Floating internal nodes of cells with Q = 0 and a read wordline on keep history, so the read-path mismatch time depends on the previous searches. The CAM frequency uses the underdriven-path mismatch, which does not involve these nodes.
9. The stored data are set by `nodeset`, not written through the array in the large benches. The write operation itself is verified on a single cell (results/01_cell_ops.png).
10. The TCAM energy normalisation (per ternary digit, 32 per column) is our reading; the paper's "32-bit" TCAM search does not obviously follow from the cell pairing (R6).
11. The 1.2 V point is above the 1.1 V rating of the devices and is labelled as such.
12. Not done from the Stretch tier: 64x64 electrical simulation (the array is verified structurally from its netlist), cell layout (floorplanned: placement of all 11 devices, not routed or DRC-checked; area is an estimate, not measured), process-corner columns for the paper's Table II.
