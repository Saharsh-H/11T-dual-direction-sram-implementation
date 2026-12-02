# Monte Carlo extras 2: ROW64 with a 3.5 ns search pulse, and ss / sf corners with mismatch-only variation (200 runs each, 27 C, VDD 1.1 V, Vu 0.75 V), cell md5 879043b113913b4aca5b037025c87889

Same three-word test as results/09_monte_carlo_1000.md. The ROW64 row uses the same seeds and number of runs as the 2.5 ns run in results/09_monte_carlo_extra.md, so it re-tests the same 200 process/mismatch samples with the longer pulse. ss / sf rows are COL64 BCAM with the corner fixed and only mismatch varied (the PDK does not allow a corner together with the `mc` section).

| configuration | runs | wall [s] | cells flipped (total) | A mismatch missed | B mismatch missed | C false mismatch | failing runs | min Q of any stored 1: mean / sigma | lowest over all runs [V] | highest Q of any stored 0 [V] | word B match line at end: mean / max [V] | word C lowest line [V] |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| ROW64 BCAM, mc, 3.5 ns search pulse (same 200 samples as the 2.5 ns run) | 200 | 502 | 0 | 0 | 0 | 0 | 0 | 0.984 / 41.7 mV | 0.818 | 0.041 | 0.315 / 0.477 | 1.106 |
| COL64 BCAM, ss corner + mismatch only | 200 | 521 | 0 | 0 | 0 | 0 | 0 | 1.044 / 8.0 mV | 1.020 | 0.020 | 0.272 / 0.353 | 1.115 |
| COL64 BCAM, sf corner + mismatch only | 200 | 495 | 0 | 0 | 0 | 0 | 0 | 1.034 / 7.9 mV | 1.001 | 0.027 | 0.288 / 0.300 | 1.115 |

Single-mismatch detection time (word B line crossing VDD/2, from the search wordline 50 % rise; quantised by the 50 ps strobe):

| configuration | mean [ps] | sigma [ps] | median [ps] | 99th percentile [ps] | slowest that crossed [ps] | no crossing within the pulse |
|:--|:--|:--|:--|:--|:--|:--|
| ROW64 BCAM, mc, 3.5 ns search pulse (same 200 samples as the 2.5 ns run) | 1389 | 341 | 1321 | 2615 | 3028 | 0 |
| COL64 BCAM, ss corner + mismatch only | 1303 | 160 | 1291 | 1710 | 1747 | 0 |
| COL64 BCAM, sf corner + mismatch only | 926 | 88 | 918 | 1169 | 1191 | 0 |
