# 11T SRAM in gpdk045: summary for the slides

Replication of Wei et al., TCAS-II 71(4), 2024. Paper: TSMC 65 nm, 1.2 V, 64x64 array. Ours: Cadence gpdk045, 1.1 V nominal, tt, 27 C, one 64-cell line or word (COL64 / ROW64) with lumped wire capacitance. We compare trends, not absolute numbers.

## Paper vs ours (nominal VDD)

| Quantity | Paper | Ours (1.1 V) | Note |
|:--|:--|:--|:--|
| Row-wise read, frequency | 556 MHz | 2591 MHz | COL64, 6 fF line |
| Row-wise read, energy | 15.73 fJ/bit | 11.55 fJ/bit | |
| Column-wise read, frequency | 543 MHz | 1283 MHz | ROW64, 20 fF line |
| Column-wise read, energy | 15.76 fJ/bit | 21.03 fJ/bit | |
| Column-wise logic (OR), frequency | 595 MHz | 2590 MHz | COL64 |
| Column-wise logic (OR), energy | 17.94 fJ/bit | 11.55 fJ/bit | |
| Row-wise logic (OR), frequency | 585 MHz | 1283 MHz | ROW64 |
| Row-wise logic (OR), energy | 17.98 fJ/bit | 21.02 fJ/bit | |
| Column-wise BCAM, frequency | 407 MHz | 1100 MHz | slowest mismatch (1 bit, underdriven path); row-wise BCAM 554 MHz |
| Column-wise BCAM, energy | 0.62 fJ/bit | 0.196 fJ/bit | 1-bit mismatch; worst case 0.475; full match 0.002 |
| Column-wise TCAM, frequency | 407 MHz | 1151 MHz | row-wise TCAM 568 MHz |
| Column-wise TCAM, energy | 1.38 fJ/bit | 0.359 fJ/digit | per ternary digit (0.179 per cell) |
| CAM worst case, Monte Carlo | 1000 runs, no flip | 2 x 1000 runs (27 C and 80 C), 0 failures; 200 runs each TCAM, fs, ss, sf corner: 0 failures; ROW64: no flip; 2 of 200 single mismatches need more than 2.5 ns, all resolve with a 3.5 ns search pulse | process + mismatch; lowest Q of a stored 1: mean 0.98 V, worst 0.77 V, flip at 0.55 V |
| Underdrive voltage | not stated | 0.75 V | one-sided flip at 0.95 V (tt), 0.875 V (worst corner) |

With equal wire cap on both directions (13 fF), row-wise and column-wise read and OR are identical: 1705 MHz and 16.4 fJ/bit.

## The four trends

| Trend | Result | Evidence |
|:--|:--|:--|
| Row-wise and column-wise results are close | FAIL as simulated, explained | 2.0x in frequency and 1.8x in energy with the plan's 6 fF vs 20 fF lines. With equal caps (6, 13 or 20 fF) they agree to 0.0 %, so the gap is only the wire-cap assumption |
| Frequency and energy per bit rise with VDD | PASS | 0.7 to 1.2 V: COL64 read 408 to 3149 MHz and 5.1 to 13.5 fJ; ROW64 199 to 1565 MHz and 9.7 to 24.4 fJ |
| CAM is slower than read/logic and uses far less energy per bit | PASS | COL64: 1100 vs 2591 MHz, 0.196 vs 11.55 fJ/bit (59x less, but not like-for-like: the CAM figure is the 12.5 fJ of one whole-word search divided by 64, the read figure is one line with no division); ROW64: 554 vs 1283 MHz, 0.342 vs 21.03 fJ/bit |
| No data flip in the CAM worst case | PASS | stored 1 droops only to 0.988 V (nominal); 3400 Monte Carlo runs (3200 independent samples), no cell flipped. Caveat: on ROW64 (20 fF) the search pulse must be 3.5 ns (2 of 200 runs missed the single mismatch at 2.5 ns); guard-banded ROW64 CAM frequency 304 MHz vs 554 MHz nominal |

## Figures (results/, white background, large fonts)

| File | Caption |
|:--|:--|
| 01_cell_ops.png | The 11T cell writes, holds and reads in both directions: write 0 and 1 by row and by column, hold, row-wise and column-wise read (Q = 1 pulls the read line low, Q = 0 leaves it high). gpdk045 tt, 1.1 V |
| 03_bcam_3x3_match_lines.png | 3x3 BCAM, search 110: only the middle column (stored 110) and the middle row keep both match lines high; the others fall below VDD/2. Underdrive 0.75 V |
| 07_vdd_sweep.png | Frequency and energy per bit of read and OR on 64-cell lines vs VDD (0.7 to 1.2 V; 1.2 V is above nominal). Four curves; read and OR overlap |
| 09_monte_carlo_fig5.png | Monte Carlo of the 64-bit BCAM worst case (stored 10..0, search 11..1): 1000 runs at 27 C and 1000 at 80 C. The stored 1 never gets near the flip threshold; the single mismatch always falls below VDD/2 |
