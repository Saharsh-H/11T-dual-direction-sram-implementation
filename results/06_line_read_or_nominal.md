# M4 at nominal VDD (gpdk045 tt, 1.1 V, 27 C), cell md5 879043b113913b4aca5b037025c87889

COL64: 64 cells share VRBL (6 fF wire cap + the 64 access-transistor drains + PMOS precharge 480n/45n + sense inverter 240n/120n with 2 fF). ROW64: 64 cells share HRBL (20 fF wire cap).
Discharge case: read = victim Q 1, other 63 Q 0; OR = one operand 1, other operand 0, other 62 Q 0. Leakage case: read = victim 0, other 63 = 1; OR = both operands 0, other 62 = 1.
Tight self-timed cycle: wordline falls and precharge starts when the sense inverter output crosses 50 %; t_eval = wordline 50 % rise -> sense output 50 %; t_pre = PRE 50 % fall -> line at 95 % VDD; f = 1/(t_eval + t_pre).
E = net energy delivered by all sources (VDD, PRE, wordline sources) from wordline 50 % rise until the line is back at 95 % VDD. The PRE and wordline sources are ideal voltage sources, so their gate-charging energy returns to the source on the falling edge and nets to about zero; E_VDD is the energy drawn from the supply.

## Discharge case

| operation | t_eval [ps] | t_pre [ps] | f [MHz] | E per bit [fJ] | E_VDD [fJ] | E_drive net [fJ] | line at wordline-off [V] | bits kept | t_pre from full discharge [ps] | cycle 2 vs 3 change in f / E [%] |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| Row-wise read (COL64, HRWL -> VRBL) | 293 | 93 | 2591 | 11.55 | 11.63 | -0.078 | 0.29 | yes | 115 | 0.0 / 0.0 |
| Column-wise read (ROW64, VRWL -> HRBL) | 590 | 189 | 1283 | 21.03 | 21.12 | -0.087 | 0.37 | yes | 251 | 0.0 / 0.0 |
| Column-wise OR (COL64, two HRWL -> VRBL) | 293 | 93 | 2590 | 11.55 | 11.61 | -0.068 | 0.29 | yes | 115 | 0.0 / 0.0 |
| Row-wise OR (ROW64, two VRWL -> HRBL) | 590 | 189 | 1283 | 21.02 | 21.10 | -0.079 | 0.37 | yes | 252 | 0.0 / 0.0 |

## Leakage case (line must stay high through the whole 2.5 ns evaluate window)

| operation | line minimum [V] | VDD minus line at end of window [mV] (negative = above VDD) | sense output max [V] | bits kept |  |
|:--|:--|:--|:--|:--|:--|
| Row-wise read (COL64, HRWL -> VRBL) | 1.115 | -16.6 | 0.000 | yes | PASS |
| Column-wise read (ROW64, VRWL -> HRBL) | 1.107 | -7.4 | 0.000 | yes | PASS |
| Column-wise OR (COL64, two HRWL -> VRBL) | 1.115 | -18.0 | 0.000 | yes | PASS |
| Row-wise OR (ROW64, two VRWL -> HRBL) | 1.107 | -8.0 | 0.000 | yes | PASS |

## Paper vs ours (nominal VDD; paper: TSMC 65 nm, 1.2 V)

| quantity | paper f [MHz] | ours f [MHz] | paper E [fJ/bit] | ours E [fJ/bit] |
|:--|:--|:--|:--|:--|
| Row-wise read (COL64, HRWL -> VRBL) | 556 | 2591 | 15.73 | 11.55 |
| Column-wise read (ROW64, VRWL -> HRBL) | 543 | 1283 | 15.76 | 21.03 |
| Column-wise OR (COL64, two HRWL -> VRBL) | 595 | 2590 | 17.94 | 11.55 |
| Row-wise OR (ROW64, two VRWL -> HRBL) | 585 | 1283 | 17.98 | 21.02 |
