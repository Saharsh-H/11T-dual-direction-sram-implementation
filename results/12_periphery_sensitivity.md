# Sensitivity of the COL64 row-wise read to the assumed periphery sizes (supporting run, not a paper item)

Bench: COL64 row-wise read, discharge case (victim Q = 1, 63 other cells Q = 0), gpdk045 tt, 27 C, VDD 1.1 V, 6 fF wire capacitance; same two-pass tight self-timed measurement as `06_line_read_or_nominal` (5 cycles, the last one measured). Script: `scripts/12_periphery_sensitivity.py`. Only the widths of the precharge PMOS (`g45p1svt`, W/45n) and of the sense inverter (PMOS/NMOS, 45n) were changed; the 2 fF load, the wire capacitance and the stimulus are the same. The raw output lines are shipped as `12_periphery_sensitivity.txt`.

| case | W precharge | W sense P / N | t_eval [ps] | t_pre [ps] | f [MHz] | f vs reference | E per bit [fJ] | E vs reference | line at wordline-off [V] | stored bits kept |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| reference: precharge 480n, sense inverter 240n / 120n | 480n | 240n / 120n | 293.2 | 92.7 | 2591.2 | - | 11.553 | - | 0.290 | True |
| precharge 240n | 240n | 240n / 120n | 289.1 | 169.7 | 2179.6 | -15.9 % | 11.519 | -0.3 % | 0.290 | True |
| precharge 960n | 960n | 240n / 120n | 300.8 | 50.5 | 2846.7 | +9.9 % | 11.859 | +2.6 % | 0.290 | True |
| sense inverter 120n / 120n | 480n | 120n / 120n | 320.2 | 96.5 | 2399.7 | -7.4 % | 12.057 | +4.4 % | 0.227 | True |
| sense inverter 480n / 240n | 480n | 480n / 240n | 279.7 | 91.6 | 2693.5 | +3.9 % | 11.552 | -0.0 % | 0.339 | True |

Frequency moves by -15.9 % to +9.9 % over these four changes, energy per bit by at most 4.4 % (largest for the smallest sense inverter, +4.4 %; the precharge width changes the energy by -0.3 % and +2.6 %).

What the table shows: a wider precharge shortens t_pre (169.7, 92.7, 50.5 ps for 240n, 480n, 960n) and lengthens t_eval a little (289.1, 293.2, 300.8 ps). A smaller sense inverter (120n / 120n) is slower (t_eval +9 %) and trips with the line lower (0.227 V at wordline-off against 0.290 V); a larger one (480n / 240n) is faster (t_eval -5 %) and trips with the line higher (0.339 V). Only the COL64 row-wise read was run; the other lines were not re-run with these sizes.

The paper gives no precharge or sense-amplifier sizes, so the absolute frequency of this work depends on our choice (decisions D7 and D8); see `docs/periphery.md`.
