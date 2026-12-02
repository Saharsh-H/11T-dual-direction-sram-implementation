# M2 OR and S5 AND truth tables (gpdk045 tt, VDD 1.1 V, 27 C), cell md5 879043b113913b4aca5b037025c87889

Line: PMOS precharge 480n/45n, lumped cap 6 fF (vertical lines) / 20 fF (horizontal lines), sense inverter 240n/120n + 2 fF.
Window: precharge until 1.0 ns, wordlines on 1.5-3.0 ns, sampled at 2.99 ns. AND underdrive Vu = 0.75 V on HWWLL / VWWLL.
OR: line falls = 1. AND: line stays high = 1. t_eval = wordline 50 % to sense-inverter output 50 %.

## M2 column-wise OR (2 cells on VRBL, HRWL of both raised)
run: sim/or_col/run_20261117_152947_2939290

| A | B | line V at end of window [V] | line V min in window [V] | sense out [V] | result | t_eval [ps] | stored bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 0 | 1.100 | 1.100 | -0.000 | 0 (exp 0) | - | yes | PASS |
| 0 | 1 | 0.000 | 0.000 | 1.100 | 1 (exp 1) | 205 | yes | PASS |
| 1 | 0 | 0.000 | 0.000 | 1.100 | 1 (exp 1) | 205 | yes | PASS |
| 1 | 1 | 0.000 | 0.000 | 1.100 | 1 (exp 1) | 121 | yes | PASS |
=> ALL 4 CASES PASS

## M2 row-wise OR (2 cells on HRBL, VRWL of both raised)
run: sim/or_row/run_20261117_152950_2939507

| A | B | line V at end of window [V] | line V min in window [V] | sense out [V] | result | t_eval [ps] | stored bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 0 | 1.101 | 1.101 | -0.000 | 0 (exp 0) | - | yes | PASS |
| 0 | 1 | 0.003 | 0.003 | 1.100 | 1 (exp 1) | 516 | yes | PASS |
| 1 | 0 | 0.003 | 0.003 | 1.100 | 1 (exp 1) | 516 | yes | PASS |
| 1 | 1 | 0.000 | 0.000 | 1.100 | 1 (exp 1) | 288 | yes | PASS |
=> ALL 4 CASES PASS

## S5 AND on VBL (2 cells, HWWLL of both at 0.75 V)
run: sim/and_col_vu750/run_20261117_152952_2939725

| A | B | line V at end of window [V] | line V min in window [V] | sense out [V] | result | t_eval [ps] | stored bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 0 | 0.000 | 0.000 | 1.100 | 0 (exp 0) | 272 | yes | PASS |
| 0 | 1 | 0.099 | 0.099 | 1.100 | 0 (exp 0) | 485 | yes | PASS |
| 1 | 0 | 0.099 | 0.099 | 1.100 | 0 (exp 0) | 485 | yes | PASS |
| 1 | 1 | 1.127 | 1.123 | 0.000 | 1 (exp 1) | - | yes | PASS |
=> ALL 4 CASES PASS

## S5 AND on HBL (2 cells, VWWLL of both at 0.75 V)
run: sim/and_row_vu750/run_20261117_152954_2939944

| A | B | line V at end of window [V] | line V min in window [V] | sense out [V] | result | t_eval [ps] | stored bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 0 | 0.010 | 0.009 | 1.100 | 0 (exp 0) | 691 | yes | PASS |
| 0 | 1 | 0.360 | 0.356 | 1.097 | 0 (exp 0) | 1272 | yes | PASS |
| 1 | 0 | 0.360 | 0.356 | 1.097 | 0 (exp 0) | 1272 | yes | PASS |
| 1 | 1 | 1.109 | 1.108 | 0.000 | 1 (exp 1) | - | yes | PASS |
=> ALL 4 CASES PASS

## AND vs underdrive voltage (all 4 cases must pass; slowest discharge in the window)

| Vu [V] | AND on VBL | slowest t_eval [ps] | AND on HBL | slowest t_eval [ps] |
|:--|:--|:--|:--|:--|
| 0.50 | FAIL | 0 | FAIL | 0 |
| 0.55 | FAIL | 0 | FAIL | 0 |
| 0.60 | FAIL | 869 | FAIL | 0 |
| 0.65 | PASS | 986 | FAIL | 1423 |
| 0.70 | PASS | 664 | FAIL | 952 |
| 0.75 | PASS | 485 | PASS | 1272 |
| 0.80 | PASS | 376 | PASS | 975 |
| 0.85 | PASS | 307 | PASS | 785 |
| 0.90 | PASS | 259 | PASS | 657 |

OVERALL (OR x2 and AND x2 at Vu = 0.75 V): ALL PASS
