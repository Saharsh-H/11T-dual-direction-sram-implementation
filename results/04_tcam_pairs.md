# S4 TCAM pairs (gpdk045 tt, VDD 1.1 V, 27 C), cell md5 879043b113913b4aca5b037025c87889

Digit = 2 adjacent cells (Q1,Q2): 0 = 00, 1 = 11, X = 10 (D16). Search 1: cell 1 only, underdrive Vu = 0.75 V on HWWLL (col-wise) / VWWLL (row-wise). Search 0: cell 2 only, HRWL (col-wise) / VRWL (row-wise) at VDD.
Match = both match lines of the pair stay high. Entries: end of window / minimum during window [V]. t_eval = search wordline 50 % to sense-inverter output 50 % of the fastest falling line.
Cycle 0 (0-4 ns) = search 1, cycle 1 (4-8 ns) = search 0; window sampled 10 ps before the wordline falls.

## Column-wise TCAM pair (cells in two rows of one column; lines VBL / VRBL)
run: sim/tcam_col_vu750/run_20261117_153731_2966637

| stored digit | (Q1,Q2) | search | VBL end / min | VRBL end / min | result | expected | line(s) that fell | t_eval [ps] |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 00 | 1 | 0.000 / 0.000 | 1.123 / 1.123 | mismatch | mismatch | VBL | 483 | PASS |
| 1 | 11 | 1 | 1.125 / 1.123 | 1.123 / 1.123 | match | match | - | - | PASS |
| X | 10 | 1 | 1.125 / 1.123 | 1.123 / 1.123 | match | match | - | - | PASS |
| 0 | 00 | 0 | 1.123 / 1.123 | 1.112 / 1.112 | match | match | - | - | PASS |
| 1 | 11 | 0 | 1.123 / 1.123 | 0.000 / 0.000 | mismatch | mismatch | VRBL | 205 | PASS |
| X | 10 | 0 | 1.123 / 1.123 | 1.112 / 1.112 | match | match | - | - | PASS |
stored bits unchanged after both searches: yes (6 of 6)
=> ALL 6 CASES PASS

## Row-wise TCAM pair (cells in two columns of one row; lines HBL / HRBL)
run: sim/tcam_row_vu750/run_20261117_153734_2966864

| stored digit | (Q1,Q2) | search | HBL end / min | HRBL end / min | result | expected | line(s) that fell | t_eval [ps] |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0 | 00 | 1 | 0.359 / 0.355 | 1.108 / 1.108 | mismatch | mismatch | HBL | 1270 | PASS |
| 1 | 11 | 1 | 1.109 / 1.108 | 1.108 / 1.108 | match | match | - | - | PASS |
| X | 10 | 1 | 1.109 / 1.108 | 1.108 / 1.108 | match | match | - | - | PASS |
| 0 | 00 | 0 | 1.108 / 1.108 | 1.104 / 1.104 | match | match | - | - | PASS |
| 1 | 11 | 0 | 1.108 / 1.108 | 0.003 / 0.002 | mismatch | mismatch | HRBL | 516 | PASS |
| X | 10 | 0 | 1.108 / 1.108 | 1.104 / 1.104 | match | match | - | - | PASS |
stored bits unchanged after both searches: yes (6 of 6)
=> ALL 6 CASES PASS

OVERALL: ALL PASS
