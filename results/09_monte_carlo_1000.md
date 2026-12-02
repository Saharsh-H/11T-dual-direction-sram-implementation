# S3 Monte Carlo of the CAM worst case, 1000 runs at 27 C and at 80 C, cell md5 879043b113913b4aca5b037025c87889

Column-wise, COL64, VDD 1.1 V, Vu 0.75 V, 2.5 ns search pulse, gpdk045 section `mc` (variations = process + mismatch). Three 64-cell words on shared search lines: A = stored 10..0 (worst case), B = stored 1..10 (single mismatch), C = stored 1..1 (full match); search 1..1.
Failure = any of the 192 cells in a different state 0.1 ns after the search, or a missing mismatch on A or B, or a false mismatch on C.

| T [C] | runs | wall [s] | cells flipped (total) | A mismatch missed | B mismatch missed | C false mismatch | failing runs | min Q of any stored 1: mean / sigma | lowest over all runs [V] | highest Q of any stored 0 [V] | word B match line at end: mean / max [V] | word C lowest line [V] |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 27 | 1000 | 1886 | 0 | 0 | 0 | 0 | 0 | 0.982 / 38.3 mV | 0.771 | 0.049 | 0.313 / 0.376 | 1.113 |
| 80 | 1000 | 1899 | 0 | 0 | 0 | 0 | 0 | 0.979 / 36.0 mV | 0.827 | 0.048 | 0.330 / 0.378 | 1.112 |

Model note: Spectre prints CMI-2426 warnings ('Pdiblc1 is negative', about -1e-5) for some samples of the gpdk045 statistical model.
Figure: results/09_monte_carlo_fig5.png
