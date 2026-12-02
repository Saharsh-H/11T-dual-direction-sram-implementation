# F2: read and OR at 1.1 V with equal wire capacitance on both directions (gpdk045 tt, 27 C), cell md5 879043b113913b4aca5b037025c87889

Same method as results/06_line_read_or_nominal.md; only the lumped wire cap on the sensed line is changed (it comes on top of the 64 cells' drain capacitance, the precharge PMOS and the sense inverter).

## Wire cap 6 fF on both directions

| operation | t_eval [ps] | t_pre [ps] | f [MHz] | E per bit [fJ] | leakage case |
|:--|:--|:--|:--|:--|:--|
| Row-wise read (COL64, VRBL) | 293 | 93 | 2591 | 11.55 | PASS |
| Column-wise read (ROW64, HRBL) | 293 | 93 | 2591 | 11.55 | PASS |
| Column-wise OR (COL64, VRBL) | 293 | 93 | 2590 | 11.55 | PASS |
| Row-wise OR (ROW64, HRBL) | 293 | 93 | 2590 | 11.55 | PASS |

## Wire cap 13 fF on both directions

| operation | t_eval [ps] | t_pre [ps] | f [MHz] | E per bit [fJ] | leakage case |
|:--|:--|:--|:--|:--|:--|
| Row-wise read (COL64, VRBL) | 444 | 142 | 1705 | 16.40 | PASS |
| Column-wise read (ROW64, HRBL) | 444 | 142 | 1705 | 16.40 | PASS |
| Column-wise OR (COL64, VRBL) | 445 | 142 | 1705 | 16.37 | PASS |
| Row-wise OR (ROW64, HRBL) | 445 | 142 | 1705 | 16.37 | PASS |

## Wire cap 20 fF on both directions

| operation | t_eval [ps] | t_pre [ps] | f [MHz] | E per bit [fJ] | leakage case |
|:--|:--|:--|:--|:--|:--|
| Row-wise read (COL64, VRBL) | 590 | 189 | 1283 | 21.03 | PASS |
| Column-wise read (ROW64, HRBL) | 590 | 189 | 1283 | 21.03 | PASS |
| Column-wise OR (COL64, VRBL) | 590 | 189 | 1283 | 21.02 | PASS |
| Row-wise OR (ROW64, HRBL) | 590 | 189 | 1283 | 21.02 | PASS |

## Summary: ROW64 (column-wise) relative to COL64 (row-wise) at equal cap

| wire cap [fF] | operation | f ROW64 / COL64 [MHz] | f difference | E ROW64 / COL64 [fJ] | E difference |
|:--|:--|:--|:--|:--|:--|
| 6 | read | 2591 / 2591 | -0.0 % | 11.55 / 11.55 | +0.0 % |
| 6 | or | 2590 / 2590 | +0.0 % | 11.55 / 11.55 | -0.0 % |
| 13 | read | 1705 / 1705 | -0.0 % | 16.40 / 16.40 | +0.0 % |
| 13 | or | 1705 / 1705 | -0.0 % | 16.37 / 16.37 | +0.0 % |
| 20 | read | 1283 / 1283 | -0.0 % | 21.03 / 21.03 | +0.0 % |
| 20 | or | 1283 / 1283 | -0.0 % | 21.02 / 21.02 | +0.0 % |
