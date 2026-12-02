# M3 3x3 BCAM, search 110 (gpdk045 tt, VDD 1.1 V, 27 C), cell md5 879043b113913b4aca5b037025c87889

Underdrive Vu = 0.75 V on HWWLL (column-wise) / VWWLL (row-wise). Window: wordlines on 1.5-3.0 ns, sampled at 2.99 ns.
Match line entries: voltage at end of window / minimum during the window [V]. t_eval = search wordline 50 % to the fastest sense-inverter output 50 % (mismatching columns).

## Column-wise BCAM (columns share VBL/VRBL; stored rows 111, 011, 101)
run: sim/bcam_col_vu750/run_20261117_153620_2962109

| column | stored (top to bottom / left to right) | line a (VBL|HBL) end / min | line b (VRBL|HRBL) end / min | result | expected | t_eval [ps] |  |
|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 101 | 0.099 / 0.099 | 0.000 / 0.000 | mismatch | mismatch | 207 | PASS |
| 1 | 110 | 1.127 / 1.123 | 1.112 / 1.112 | MATCH | match | - | PASS |
| 2 | 111 | 1.127 / 1.123 | 0.000 / 0.000 | mismatch | mismatch | 207 | PASS |
stored bits unchanged after the search: yes (9 of 9)
=> PASS: exactly one match, as expected

## Row-wise BCAM (rows share HBL/HRBL; stored rows 101, 110, 111)
run: sim/bcam_row_vu750/run_20261117_153622_2962328

| row | stored (top to bottom / left to right) | line a (VBL|HBL) end / min | line b (VRBL|HRBL) end / min | result | expected | t_eval [ps] |  |
|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 101 | 0.362 / 0.358 | 0.003 / 0.002 | mismatch | mismatch | 518 | PASS |
| 1 | 110 | 1.109 / 1.108 | 1.104 / 1.104 | MATCH | match | - | PASS |
| 2 | 111 | 1.109 / 1.108 | 0.003 / 0.002 | mismatch | mismatch | 518 | PASS |
stored bits unchanged after the search: yes (9 of 9)
=> PASS: exactly one match, as expected

## Speed test: mismatch through the underdriven path only

Stored vectors (top to bottom / left to right): 100, 010, 111, 110; search 110. Vector 100 and 010 each mismatch only where search = 1 meets stored = 0 (VBL/HBL path, underdriven wordline); 111 mismatches only where search = 0 meets stored = 1 (VRBL/HRBL path, full VDD); 110 matches.
t = search wordline 50 % to sense-inverter output 50 % of the relevant line ('none' = no crossing in the 1.5 ns window). Column-wise: 20 fF is not involved (6 fF lines); row-wise lines carry 20 fF.

| Vu [V] | col: 100 via VBL [ps] | col: 010 via VBL [ps] | col: 111 via VRBL [ps] | col-wise result | bits kept | row: 100 via HBL [ps] | row: 010 via HBL [ps] | row: 111 via HRBL [ps] | row-wise result | bits kept |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0.50 | none | none | 207 | FAIL | yes | none | none | 518 | FAIL | yes |
| 0.55 | none | none | 207 | FAIL | yes | none | none | 518 | FAIL | yes |
| 0.60 | none | none | 207 | FAIL | yes | none | none | 518 | FAIL | yes |
| 0.65 | 995 | 995 | 207 | PASS | yes | none | none | 518 | FAIL | yes |
| 0.70 | 670 | 670 | 207 | PASS | yes | none | none | 518 | FAIL | yes |
| 0.75 | 489 | 489 | 207 | PASS | yes | 1275 | 1275 | 518 | PASS | yes |
| 0.80 | 379 | 379 | 207 | PASS | yes | 978 | 978 | 518 | PASS | yes |
| 0.85 | 309 | 309 | 207 | PASS | yes | 788 | 788 | 518 | PASS | yes |
| 0.90 | 261 | 261 | 207 | PASS | yes | 659 | 659 | 518 | PASS | yes |

## Choice of the underdrive voltage

- One-sided disturb (results/05_disturb_sweep.md): Q = 1 with the bitline held at 0 V flips at Vwl = 0.950 V (tt, 27 C); 0.945 V holds. Row-wise and column-wise are identical.
- Across corners and temperature (results/05_disturb_corners.md) the flip voltage is lowest at fs: 0.875 V; ss 1.000, sf 1.025, ff 0.925; temperature moves it by 25 mV or less.
- Rule used: Vu = (lowest flip voltage over the corners tried) - at least 100 mV, rounded down to 50 mV: 0.875 - 0.100 = 0.775 -> **0.75 V**. That is 200 mV below the tt flip voltage and 125 mV below the worst corner; Q droops to 0.985 V at 0.75 V (tt), 0.895 V (fs).
- Speed check: see the speed-test table above (the lowest Vu with a readable underdriven-path-only mismatch in the 1.5 ns window).
