# Netlist report: 10_array64x64.scs

## Subcircuits

| subckt | ports | instances | masters used |
|:--|:--|:--|:--|
| sram11t_11t_cell_schematic | 16 | 11 | {'g45p1svt': 2, 'g45n1svt': 9} |
| row64 | 392 | 64 | {'sram11t_11t_cell_schematic': 64} |
| (top level: array64x64, not wrapped in a subckt) | - | 64 | {'row64': 64} |

Hierarchy: array64x64 -> 64 x row64 -> 64 x 11t_cell (`sram11t_11t_cell_schematic`) -> 11 MOS devices. **11t_cell instances = 64 x 64 = 4096**; MOS devices = 45056.

Flattened: 45056 MOS devices, 13058 distinct nets.

## Single-terminal nets (flattened, after counting every MOS terminal)

Nets with exactly one device terminal: **0**

Top-level nets with no device terminal at all: **0**

## Pins of array64x64 (top-level nets): 770 bits in 14 names

| pin / bus | bits |
|:--|:--|
| GND | 1 |
| HBL | 64 |
| HBLB | 64 |
| HRBL | 64 |
| HRWL | 64 |
| HWWLL | 64 |
| HWWLR | 64 |
| VBL | 64 |
| VBLB | 64 |
| VDD | 1 |
| VRBL | 64 |
| VRWL | 64 |
| VWWLL | 64 |
| VWWLR | 64 |

## What each top-level pin bus touches in the 11t cells (per bit), against the plan

| array pin | terminals per bit (device.terminal x count) | expected from the plan | match |
|:--|:--|:--|:--|
| GND | 49152 terminals in total (bulk, sources) | supply | - |
| HBL | N7.d x64 | N7.d x64 | yes |
| HBLB | N8.d x64 | N8.d x64 | yes |
| HRBL | N11.d x64 | N11.d x64 | yes |
| HRWL | N10.g x64 | N10.g x64 | yes |
| HWWLL | N5.g x64 | N5.g x64 | yes |
| HWWLR | N6.g x64 | N6.g x64 | yes |
| VBL | N5.d x64 | N5.d x64 | yes |
| VBLB | N6.d x64 | N6.d x64 | yes |
| VDD | 16384 terminals in total (bulk, sources) | supply | - |
| VRBL | N10.d x64 | N10.d x64 | yes |
| VRWL | N11.g x64 | N11.g x64 | yes |
| VWWLL | N7.g x64 | N7.g x64 | yes |
| VWWLR | N8.g x64 | N8.g x64 | yes |

Buses that do not match the plan: **none**

## Index checks

- Row instances R<i> (64 checked, 384 H-type port connections): H-type ports of row64 connect to a net with the same index i: yes
- V-bus ports (24576 connections checked): VBL, VBLB, VRBL, VRWL, VWWLL, VWWLR connect bit for bit to the array nets of the same name: yes
- Inside row64 (64 cell instances checked, 1024 connections): cell I<k> gets Q<k>, QB<k>, V*<k> and the shared H-signals, GND, VDD: yes

row64 port -> array net (instance R<63> as example; the same in every instance):

| row64 port | connected to array net | straight? |
|:--|:--|:--|
| HBL | HBL<i> | yes |
| HBLB | HBLB<i> | yes |
| HRBL | HRBL<i> | yes |
| HRWL | HRWL<i> | yes |
| HWWLL | HWWLL<i> | yes |
| HWWLR | HWWLR<i> | yes |

Row64 ports Q<k> and QB<k> are not ports of row64: the storage nodes of the 4096 cells are internal (reach them as R<i>.I<k>.Q).

## Per-signal check: array pin vs row64 port of the same name

H signals: in each of the 64 rows R<i>, row64 port NAME must connect to array net NAME<i> (checked = 64 row connections). V signals: for each of the 64 bits j, row64 port NAME<j> must connect to array net NAME<j> in each of the 64 rows (checked = 64 bits x 64 rows = 4096 connections).

| signal | kind | bits found in top nets | connections checked | matched | result |
|:--|:--|:--|:--|:--|:--|
| HBL | H (per row) | 64 | 64 | 64 | OK |
| HBLB | H (per row) | 64 | 64 | 64 | OK |
| HRBL | H (per row) | 64 | 64 | 64 | OK |
| HRWL | H (per row) | 64 | 64 | 64 | OK |
| HWWLL | H (per row) | 64 | 64 | 64 | OK |
| HWWLR | H (per row) | 64 | 64 | 64 | OK |
| VBL | V (per column) | 64 | 4096 | 4096 | OK |
| VBLB | V (per column) | 64 | 4096 | 4096 | OK |
| VRBL | V (per column) | 64 | 4096 | 4096 | OK |
| VRWL | V (per column) | 64 | 4096 | 4096 | OK |
| VWWLL | V (per column) | 64 | 4096 | 4096 | OK |
| VWWLR | V (per column) | 64 | 4096 | 4096 | OK |

H connections checked per signal: 64 rows (6 signals x 64 = 384); V bits checked per signal: 64 (6 signals x 64 = 384 bit pins, each in 64 rows). **All 12 buses match their same-name row64 port: YES**
