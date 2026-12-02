# Periphery used in this work: precharge and sensing

The paper does not give the size of any precharge device or sense amplifier. Everything below is our assumption, chosen once and used in every bench. Absolute frequencies therefore depend on these choices (decisions D7 and D8 in `docs/decisions_and_limitations.md`; D8 is a team decision of 2026-11-17; D7, 480n/45n, is used in all benches).

## What is assumed

| Element | Value | Where |
|:--|:--|:--|
| Precharge | one PMOS `g45p1svt`, W/L = 480n/45n, per sensed line; gate = PRE (low = precharge on), source and bulk = VDD, drain = the line | D7 |
| Sense inverter | one inverter per single-ended sensed line: PMOS `g45p1svt` 240n/45n, NMOS `g45n1svt` 120n/45n, input = the line, 2 fF capacitor on its output | D8 |
| Wire capacitance | lumped on the sensed line, in addition to the 64 cells' own access-transistor drain capacitance: 6 fF on vertical lines (VBL, VRBL), 20 fF on horizontal lines (HBL, HRBL) | D9, D10 |
| Sources | ideal pulse sources (20 ps edges) for PRE, the wordlines and the search lines; ideal VDD. No decoders, drivers or timing generator | |
| Sensed lines | read: VRBL (row-wise) or HRBL (column-wise); OR: the same; CAM: both match lines of a word (VBL and VRBL column-wise, HBL and HRBL row-wise), each with its own precharge and sense inverter | |

The geometry written for the three periphery devices is single-finger with sa = sb = 140n, sd = 160n; as = ad = W x 140n and ps = pd = 2 x (W + 140n) (precharge 67.2f / 1.24u, sense PMOS 33.6f / 760n, sense NMOS 16.8f / 520n).

## `g45p1svt` / `g45n1svt` are `pmos1v` / `nmos1v`

The Virtuoso cells `gpdk045/pmos1v` and `gpdk045/nmos1v` netlist to the Spectre models `g45p1svt` and `g45n1svt` (in `netlist/00_cell11t.scs` the instances of the drawn cell appear with the model names `g45p1svt` and `g45n1svt`). The text benches use the model names directly; the schematics use the Virtuoso cell names. They are the same devices.

## Where the periphery exists as a drawn circuit and where it is text

- **Drawn in Virtuoso only in `sram11t/sense_stage`** (schematic and symbol; pins VDD GND LINE PRE SENSE; the wire capacitance is the cell parameter `cwire`, default 6f). The five Virtuoso testbenches (`tb_col64_read`, `tb_row64_read`, `tb_col64_or`, `tb_row64_or`, `tb_bcam3x3_col`) instantiate it.
- **Inline in the generated Spectre benches:** `Bench.line()` in `scripts/sramlib.py` (lines 73 to 83) writes the precharge PMOS, the wire capacitor, the sense inverter and its 2 fF load as plain device lines. Every result in `results/00` to `results/10` was made this way. The Virtuoso testbenches reproduce the generated benches within 0.11 % (`results/11_virtuoso_tb.md`).
- The cell, `row64` and `array64x64` contain no periphery.

## The AND of the two match lines is not a gate

A CAM word has two match lines. Column-wise they are VBL and VRBL; the word matches only if both stay high. There is no AND gate or any other combining circuit in the design: each line has its own sense inverter, and the decision "both lines stayed above VDD/2 at the sample time, so the word matches" is made in the measurement scripts after the simulation (for example `match = all(...)` in `scripts/03_bcam_3x3.py`; the 64-bit words in `scripts/m5lib.py` take the earliest sense-output crossing of either line as the mismatch). The Virtuoso BCAM testbench reports the lower of the two line voltages per column (`ML_min_c`) for the same reason.

## Where the line is when the sense output crosses 50 %

On the COL64 row-wise read (tt, 27 C, VDD 1.1 V, 6 fF) the sense output crosses 0.55 V (50 % of VDD) when the line has fallen to about 0.32 V, i.e. by about 71 % of VDD (0.3158 to 0.3169 V in each of the five cycles, measured from the psf of the reference run). This is not the inverter's static switching point: a DC sweep gives 0.564 V for the 240n/120n inverter (0.545 V for 120n/120n, 0.561 V for 480n/240n; the sweep files are not part of this repository). On COL64 the output reaches 50 % about 104 ps after the line passes that level (161 ps on ROW64), and the line keeps falling in the meantime. With 120n/120n the line is lower and with 480n/240n it is higher when the wordline ends (table below), so the line level at the crossing moves with the inverter size.

## Sensitivity to the assumed sizes

COL64 row-wise read, discharge case, tt, 27 C, 1.1 V, 6 fF, same measurement as `results/06_line_read_or_nominal.md` (`scripts/12_periphery_sensitivity.py`, `results/12_periphery_sensitivity.md`):

| case | W precharge | W sense P / N | t_eval [ps] | t_pre [ps] | f [MHz] | f vs reference | E per bit [fJ] | E vs reference |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| reference | 480n | 240n / 120n | 293.2 | 92.7 | 2591.2 | - | 11.553 | - |
| precharge 240n | 240n | 240n / 120n | 289.1 | 169.7 | 2179.6 | -15.9 % | 11.519 | -0.3 % |
| precharge 960n | 960n | 240n / 120n | 300.8 | 50.5 | 2846.7 | +9.9 % | 11.859 | +2.6 % |
| sense inverter 120n / 120n | 480n | 120n / 120n | 320.2 | 96.5 | 2399.7 | -7.4 % | 12.057 | +4.4 % |
| sense inverter 480n / 240n | 480n | 480n / 240n | 279.7 | 91.6 | 2693.5 | +3.9 % | 11.552 | 0.0 % |

Frequency moves by -16 % to +10 %; energy per bit by at most 4.4 % (the smallest sense inverter) and by 3 % or less in the other three cases. Only this one line type was re-run. The difference between the paper's technology and ours is larger than this spread, so the comparison with the paper is by trend only.
