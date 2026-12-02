# Monte Carlo timing test: 200 runs at 27 C (gpdk045 mc, process + mismatch), cell md5 879043b113913b4aca5b037025c87889

| T [C] | runs | wall [s] | cells flipped (total) | A mismatch missed | B mismatch missed | C false mismatch | failing runs | min Q of any stored 1: mean / sigma | lowest over all runs [V] | highest Q of any stored 0 [V] | word B match line at end: mean / max [V] | word C lowest line [V] |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| 27 | 200 | 392 | 0 | 0 | 0 | 0 | 0 | 0.987 / 33.6 mV | 0.856 | 0.041 | 0.312 / 0.349 | 1.114 |

Wall time for 200 runs split over 8 parallel Spectre processes: 392 s (sum of the processes' times: 3123 s, i.e. about 52 min if run one after the other).
