# Monte Carlo extras, 200 runs each at 27 C, VDD 1.1 V, Vu 0.75 V, 2.5 ns search pulse, cell md5 879043b113913b4aca5b037025c87889

Same three-word test as results/09_monte_carlo_1000.md (A worst case, B single mismatch, C full match; failure = any of 192 cells changes state, or a wrong match output). TCAM words hold 32 ternary digits (worst case = one X digit among 31 digits stored 0).
The fs row uses the `fs` process corner (fast NMOS, slow PMOS) with Monte Carlo of the mismatch statistics only. The PDK does not allow the `fs` and `mc` sections together (Spectre error SFE-59: parameter `tox_n` already defined, because both sections define the same process parameters).

| configuration | runs | wall [s] | cells flipped (total) | A mismatch missed | B mismatch missed | C false mismatch | failing runs | min Q of any stored 1: mean / sigma | lowest over all runs [V] | highest Q of any stored 0 [V] | word B match line at end: mean / max [V] | word C lowest line [V] |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| ROW64 BCAM, mc (process + mismatch) | 200 | 420 | 0 | 0 | 2 | 0 | 2 | 0.984 / 41.7 mV | 0.818 | 0.041 | 0.336 / 0.645 | 1.106 |
| COL64 TCAM, mc (process + mismatch) | 200 | 420 | 0 | 0 | 0 | 0 | 0 | 0.988 / 34.8 mV | 0.877 | 0.042 | 0.280 / 0.317 | 1.115 |
| COL64 BCAM, fs corner + mismatch only | 200 | 417 | 0 | 0 | 0 | 0 | 0 | 0.899 / 22.2 mV | 0.833 | 0.042 | 0.338 / 0.350 | 1.115 |
