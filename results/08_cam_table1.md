# M5 + S2: CAM on 64-cell words (gpdk045 tt, VDD 1.1 V, Vu 0.75 V, 27 C), cell md5 879043b113913b4aca5b037025c87889

COL64: 64 cells of one column share VBL and VRBL (6 fF each + 64 drains + PMOS 480n/45n precharge + sense inverter 240n/120n, 2 fF). ROW64: HBL / HRBL with 20 fF.
Search bit 1 -> HWWLL (col) / VWWLL (row) at Vu from one source driving all search-1 cells; search bit 0 -> HRWL / VRWL at VDD. A word matches only if both match lines stay high.
Method. (1) Characterisation: two evaluate cycles with a 2.5 ns evaluate window, second one measured; this long pulse is the stress used for the corruption test. (2) The slowest mismatch ('single') is run in 5 tight self-timed cycles (last one measured, pulse refined to 1.03 x its measured t_eval): that sets the common search-pulse width W, because a search wordline is shared by every word of an array and cannot switch off per word. (3) Every other case runs with the same W and the same precharge window.
t_eval = search wordline 50 % -> first sense output 50 % (either line); t_pre = PRE 50 % -> both lines at 95 % VDD; f = 1/(t_eval of 'single' + largest t_pre of any mismatch case), from measured values, not from the window. E = net energy of all sources (VDD, PRE, search wordline sources) over [search wordline 50 % rise, PRE 50 % + that largest t_pre], the same window for every case of an array, for one search of the whole word.
E per bit: BCAM = E / 64. TCAM: E / 32 per ternary digit (a 64-cell column holds 32 digits); the last column of Table I gives E / 64 per cell.
Wall time: 76 s (4 arrays in parallel).

## Column-wise BCAM (COL64; match lines VBL, VRBL)
Common search-pulse width W = 806 ps (1.03 x t_eval of 'single'); largest t_pre of any mismatch case = 124 ps.

| case | what | result | t_eval [ps] | t_pre [ps] | E per search [fJ] | E per bit [fJ] | min Q of a stored 1 [V] | max Q of a stored 0 [V] | all 64 bits kept | long pulse (2.5 ns): min Q of a 1 [V] | long pulse: max Q of a 0 [V] | long pulse: bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| single | 1 mismatching bit, via the underdriven path (slowest; 63 stored 1s fight the discharge) | mismatch | 785 | 91 | 12.53 | 0.196 | 1.096 | 0.028 | yes | 1.096 | 0.028 | yes | PASS |
| single0 | 1 mismatching bit, via the full-VDD read path | mismatch | 124 | 124 | 18.82 | 0.294 | 1.099 | 0.002 | yes | 1.099 | 0.002 | yes | PASS |
| worst | M5 worst case: stored 10..0, search 11..1 (63 mismatches) | mismatch | 40 | 121 | 30.43 | 0.475 | 0.988 | 0.024 | yes | 0.988 | 0.025 | yes | PASS |
| match1 | full match, stored 1..1, search 1..1 | match | - | - | 0.12 | 0.002 | 1.096 | - | yes | 1.096 | - | yes | PASS |
| match0 | full match, stored 0..0, search 0..0 | match | - | - | -0.24 | -0.004 | - | 0.000 | yes | - | 0.000 | yes | PASS |

## Row-wise BCAM (ROW64; match lines HBL, HRBL)
Common search-pulse width W = 1584 ps (1.03 x t_eval of 'single'); largest t_pre of any mismatch case = 262 ps.

| case | what | result | t_eval [ps] | t_pre [ps] | E per search [fJ] | E per bit [fJ] | min Q of a stored 1 [V] | max Q of a stored 0 [V] | all 64 bits kept | long pulse (2.5 ns): min Q of a 1 [V] | long pulse: max Q of a 0 [V] | long pulse: bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| single | 1 mismatching bit, via the underdriven path (slowest; 63 stored 1s fight the discharge) | mismatch | 1542 | 182 | 21.89 | 0.342 | 1.096 | 0.028 | yes | 1.096 | 0.028 | yes | PASS |
| single0 | 1 mismatching bit, via the full-VDD read path | mismatch | 380 | 262 | 35.36 | 0.552 | 1.099 | 0.002 | yes | 1.099 | 0.002 | yes | PASS |
| worst | M5 worst case: stored 10..0, search 11..1 (63 mismatches) | mismatch | 58 | 258 | 58.82 | 0.919 | 0.988 | 0.025 | yes | 0.988 | 0.026 | yes | PASS |
| match1 | full match, stored 1..1, search 1..1 | match | - | - | 0.13 | 0.002 | 1.096 | - | yes | 1.096 | - | yes | PASS |
| match0 | full match, stored 0..0, search 0..0 | match | - | - | -0.26 | -0.004 | - | 0.000 | yes | - | 0.000 | yes | PASS |

## Column-wise TCAM (COL64, 32 digits)
Common search-pulse width W = 767 ps (1.03 x t_eval of 'single'); largest t_pre of any mismatch case = 122 ps.

| case | what | result | t_eval [ps] | t_pre [ps] | E per search [fJ] | E per digit [fJ] | min Q of a stored 1 [V] | max Q of a stored 0 [V] | all 64 bits kept | long pulse (2.5 ns): min Q of a 1 [V] | long pulse: max Q of a 0 [V] | long pulse: bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| single | 1 mismatching digit stored 0, search 1 (underdriven path; slowest) | mismatch | 747 | 88 | 11.47 | 0.359 | 1.096 | 0.028 | yes | 1.096 | 0.028 | yes | PASS |
| single0 | 1 mismatching digit stored 1, search 0 (read path) | mismatch | 200 | 122 | 17.44 | 0.545 | 1.099 | 0.002 | yes | 1.099 | 0.002 | yes | PASS |
| worst | worst case: 31 mismatching digits, one X digit holds Q1 = 1 | mismatch | 55 | 117 | 28.03 | 0.876 | 0.992 | 0.025 | yes | 0.992 | 0.026 | yes | PASS |
| matchX1 | full match, all X, search 1..1 | match | - | - | 0.02 | 0.001 | 1.096 | 0.000 | yes | 1.096 | 0.000 | yes | PASS |
| matchX0 | full match, all X, search 0..0 | match | - | - | -0.17 | -0.005 | 1.100 | 0.000 | yes | 1.100 | 0.000 | yes | PASS |

## Row-wise TCAM (ROW64, 32 digits)
Common search-pulse width W = 1544 ps (1.03 x t_eval of 'single'); largest t_pre of any mismatch case = 258 ps.

| case | what | result | t_eval [ps] | t_pre [ps] | E per search [fJ] | E per digit [fJ] | min Q of a stored 1 [V] | max Q of a stored 0 [V] | all 64 bits kept | long pulse (2.5 ns): min Q of a 1 [V] | long pulse: max Q of a 0 [V] | long pulse: bits kept |  |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| single | 1 mismatching digit stored 0, search 1 (underdriven path; slowest) | mismatch | 1504 | 179 | 20.93 | 0.654 | 1.096 | 0.027 | yes | 1.096 | 0.027 | yes | PASS |
| single0 | 1 mismatching digit stored 1, search 0 (read path) | mismatch | 474 | 258 | 33.68 | 1.053 | 1.099 | 0.002 | yes | 1.099 | 0.002 | yes | PASS |
| worst | worst case: 31 mismatching digits, one X digit holds Q1 = 1 | mismatch | 89 | 254 | 55.57 | 1.737 | 0.992 | 0.026 | yes | 0.992 | 0.026 | yes | PASS |
| matchX1 | full match, all X, search 1..1 | match | - | - | 0.04 | 0.001 | 1.096 | 0.000 | yes | 1.096 | 0.000 | yes | PASS |
| matchX0 | full match, all X, search 0..0 | match | - | - | -0.16 | -0.005 | 1.100 | 0.000 | yes | 1.100 | 0.000 | yes | PASS |

## M5: worst case (stored 10..0 / digits X 0..0, search 1..1): no flip

| array | 2.5 ns pulse: min Q of the stored 1 [V] | 2.5 ns pulse: max Q of a stored 0 [V] | 2.5 ns pulse: bits kept | common pulse W: min Q of the stored 1 [V] | common pulse W: bits kept | match output (expected mismatch) |
|:--|:--|:--|:--|:--|:--|:--|
| Column-wise BCAM (COL64; match lines VBL, VRBL) | 0.988 | 0.025 | yes | 0.988 | yes | mismatch |
| Row-wise BCAM (ROW64; match lines HBL, HRBL) | 0.988 | 0.026 | yes | 0.988 | yes | mismatch |
| Column-wise TCAM (COL64, 32 digits) | 0.992 | 0.026 | yes | 0.992 | yes | mismatch |
| Row-wise TCAM (ROW64, 32 digits) | 0.992 | 0.026 | yes | 0.992 | yes | mismatch |

M5 verdict ('single', 'worst' and match cases, all four arrays, both pulse widths): PASS

## Table I equivalent (paper: column-wise BCAM 407 MHz, 0.62 fJ/bit; column-wise TCAM 407 MHz, 1.38 fJ/bit; 64-bit word, TSMC 65 nm, 1.2 V)

| array | f [MHz] (slowest mismatch) | t_eval + t_pre [ps] | E/bit, single mismatch [fJ] | E/bit, full match [fJ] | E/bit, worst case [fJ] | single mismatch: E / 64 cells [fJ] |
|:--|:--|:--|:--|:--|:--|:--|
| Column-wise BCAM (COL64; match lines VBL, VRBL) | 1100 | 785 + 124 | 0.196 | 0.002 | 0.475 | 0.196 |
| Row-wise BCAM (ROW64; match lines HBL, HRBL) | 554 | 1542 + 262 | 0.342 | 0.002 | 0.919 | 0.342 |
| Column-wise TCAM (COL64, 32 digits) | 1151 | 747 + 122 | 0.359 | 0.001 | 0.876 | 0.179 |
| Row-wise TCAM (ROW64, 32 digits) | 568 | 1504 + 258 | 0.654 | 0.001 | 1.737 | 0.327 |
