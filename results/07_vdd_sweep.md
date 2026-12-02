# S1: VDD sweep, read and OR (gpdk045 tt, 27 C), cell md5 879043b113913b4aca5b037025c87889

Same cases and definitions as results/06_line_read_or_nominal.md (tight self-timed cycle; E = net energy of all sources from wordline 50 % rise until the line is back at 95 % VDD).
Pass-1 windows grow at low VDD (x (1.1/VDD)^2). 1.2 V is above the 1.1 V nominal of the devices. Last column: leakage worst case (line must stay above 0.9 VDD, sense output must not toggle, all bits kept) for the same VDD.
Wall time for 48 sweeps runs (4 in parallel): 170 s.

| VDD [V] | operation | t_eval [ps] | t_pre [ps] | f [MHz] | E per bit [fJ] | line at wordline-off [V] | bits kept | leakage case |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 0.7 | Row-wise read (COL64) | 2070 | 380 | 408 | 5.11 | 0.11 | yes | PASS |
| 0.7 | Column-wise read (ROW64) | 4214 | 799 | 199 | 9.74 | 0.16 | yes | PASS |
| 0.7 | Column-wise logic = OR (COL64) | 2072 | 380 | 408 | 5.10 | 0.11 | yes | PASS |
| 0.7 | Row-wise logic = OR (ROW64) | 4215 | 799 | 199 | 9.73 | 0.16 | yes | PASS |
| 0.8 | Row-wise read (COL64) | 962 | 206 | 856 | 6.54 | 0.15 | yes | PASS |
| 0.8 | Column-wise read (ROW64) | 1967 | 431 | 417 | 12.41 | 0.20 | yes | PASS |
| 0.8 | Column-wise logic = OR (COL64) | 963 | 206 | 855 | 6.53 | 0.15 | yes | PASS |
| 0.8 | Row-wise logic = OR (ROW64) | 1968 | 431 | 417 | 12.40 | 0.20 | yes | PASS |
| 0.9 | Row-wise read (COL64) | 566 | 142 | 1412 | 8.09 | 0.19 | yes | PASS |
| 0.9 | Column-wise read (ROW64) | 1152 | 294 | 691 | 15.13 | 0.25 | yes | PASS |
| 0.9 | Column-wise logic = OR (COL64) | 567 | 142 | 1411 | 8.08 | 0.19 | yes | PASS |
| 0.9 | Row-wise logic = OR (ROW64) | 1152 | 294 | 691 | 15.13 | 0.25 | yes | PASS |
| 1.0 | Row-wise read (COL64) | 388 | 111 | 2004 | 9.74 | 0.24 | yes | PASS |
| 1.0 | Column-wise read (ROW64) | 785 | 228 | 987 | 17.99 | 0.31 | yes | PASS |
| 1.0 | Column-wise logic = OR (COL64) | 388 | 111 | 2003 | 9.73 | 0.24 | yes | PASS |
| 1.0 | Row-wise logic = OR (ROW64) | 785 | 228 | 987 | 17.99 | 0.31 | yes | PASS |
| 1.1 | Row-wise read (COL64) | 293 | 93 | 2591 | 11.55 | 0.29 | yes | PASS |
| 1.1 | Column-wise read (ROW64) | 590 | 189 | 1283 | 21.03 | 0.37 | yes | PASS |
| 1.1 | Column-wise logic = OR (COL64) | 293 | 93 | 2590 | 11.55 | 0.29 | yes | PASS |
| 1.1 | Row-wise logic = OR (ROW64) | 590 | 189 | 1283 | 21.02 | 0.37 | yes | PASS |
| 1.2 (above nominal) | Row-wise read (COL64) | 237 | 81 | 3149 | 13.49 | 0.34 | yes | PASS |
| 1.2 (above nominal) | Column-wise read (ROW64) | 474 | 165 | 1565 | 24.35 | 0.43 | yes | PASS |
| 1.2 (above nominal) | Column-wise logic = OR (COL64) | 237 | 81 | 3148 | 13.49 | 0.34 | yes | PASS |
| 1.2 (above nominal) | Row-wise logic = OR (ROW64) | 475 | 165 | 1564 | 24.35 | 0.43 | yes | PASS |
