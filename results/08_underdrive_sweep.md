# Underdrive sweep on 64-cell BCAM words (VDD 1.1 V, tt, 27 C, 2.5 ns evaluate window), cell md5 879043b113913b4aca5b037025c87889

(a) corruption: stored 10..0, search 11..1 (63 mismatches). Q min = lowest Q of the stored 1 during the search; FLIP = a stored bit changed.
(b) speed: one mismatching bit (stored 1..10, search 1..1) through the underdriven path; t = search wordline 50 % -> first sense output 50 %; 'none' = not readable in the window.

| Vu [V] | COL64 (a) Q min [V] | COL64 (b) t [ps] | ROW64 (a) Q min [V] | ROW64 (b) t [ps] |
|:--|:--|:--|:--|:--|
| 0.55 | 1.088 | none | 1.088 | none |
| 0.60 | 1.077 | none | 1.077 | none |
| 0.65 | 1.058 | 1627 | 1.058 | none |
| 0.70 | 1.029 | 1092 | 1.029 | 2172 |
| 0.75 | 0.988 | 796 | 0.988 | 1563 |
| 0.80 | 0.935 | 619 | 0.935 | 1201 |
| 0.85 | 0.866 | 510 | 0.866 | 971 |
| 0.90 | 0.773 | 446 | 0.773 | 823 |
| 0.95 | 0.633 | 417 | 0.633 | 733 |
| 1.00 | -0.009 FLIP | 430 | -0.008 FLIP | 697 |
| 1.05 | -0.010 FLIP | 518 | -0.009 FLIP | 745 |
| 1.10 | -0.011 FLIP | 866 | -0.009 FLIP | 1062 |

- COL64: lowest Vu with a readable single mismatch = 0.65; lowest Vu at which the worst-case word loses a bit = 1.0
- ROW64: lowest Vu with a readable single mismatch = 0.7; lowest Vu at which the worst-case word loses a bit = 1.0
