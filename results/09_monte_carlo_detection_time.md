# Single-mismatch detection time in the Monte Carlo runs (word B, 63 stored 1s fight the discharge)

t = search wordline 50 % rise to the match line crossing VDD/2 (falling). Window = 2.5 ns search pulse (wordline off at 4.0 ns). Crossing times are quantised by the 50 ps output strobe.

| set | runs | mean [ps] | sigma [ps] | median [ps] | 99th percentile [ps] | slowest that crossed [ps] | no crossing in 2.5 ns |
|:--|:--|:--|:--|:--|:--|:--|:--|
| COL64 BCAM mc, 27 C (1000 runs) | 1000 | 651 | 152 | 617 | 1161 | 1487 | 0 |
| COL64 BCAM mc, 80 C (1000 runs) | 1000 | 744 | 154 | 717 | 1234 | 1584 | 0 |
| ROW64 BCAM mc, 27 C (200 runs) | 200 | 1374 | 310 | 1304 | 2352 | 2361 | 2 |
| COL64 TCAM mc, 27 C (200 runs) | 200 | 614 | 149 | 589 | 1223 | 1385 | 0 |
| COL64 BCAM fs + mismatch, 27 C (200 runs) | 200 | 460 | 32 | 457 | 558 | 570 | 0 |
