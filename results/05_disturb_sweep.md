# One-sided disturb sweep (gpdk045 tt, VDD 1.1 V, 27 C), cell md5 879043b113913b4aca5b037025c87889
run: sim/disturb_coarse/run_20261117_152819_2936150

Coarse sweep, 5 ns plateau. Entries: extreme of Q during the pulse / final Q after the wordline falls.
Q1 columns: Q min (bitline at 0 V). Q0 columns: Q max (bitline at VDD).

| Vwl [V] | row Q=1, VBL=0 | col Q=1, HBL=0 | row Q=0, VBL=VDD | col Q=0, HBL=VDD |
|:--|:--|:--|:--|:--|
| 0.40 | 1.099 / 1.100 ok | 1.099 / 1.100 ok | 0.001 / 0.000 ok | 0.001 / 0.000 ok |
| 0.45 | 1.098 / 1.100 ok | 1.098 / 1.100 ok | 0.002 / 0.000 ok | 0.002 / 0.000 ok |
| 0.50 | 1.094 / 1.100 ok | 1.094 / 1.100 ok | 0.003 / 0.000 ok | 0.003 / 0.000 ok |
| 0.55 | 1.088 / 1.100 ok | 1.088 / 1.100 ok | 0.004 / 0.000 ok | 0.004 / 0.000 ok |
| 0.60 | 1.076 / 1.100 ok | 1.076 / 1.100 ok | 0.007 / 0.000 ok | 0.007 / 0.000 ok |
| 0.65 | 1.056 / 1.100 ok | 1.056 / 1.100 ok | 0.012 / 0.000 ok | 0.012 / 0.000 ok |
| 0.70 | 1.026 / 1.100 ok | 1.026 / 1.100 ok | 0.019 / 0.000 ok | 0.019 / 0.000 ok |
| 0.75 | 0.985 / 1.100 ok | 0.985 / 1.100 ok | 0.027 / 0.000 ok | 0.027 / 0.000 ok |
| 0.80 | 0.930 / 1.100 ok | 0.930 / 1.100 ok | 0.037 / 0.000 ok | 0.037 / 0.000 ok |
| 0.85 | 0.858 / 1.100 ok | 0.858 / 1.100 ok | 0.048 / 0.000 ok | 0.048 / 0.000 ok |
| 0.90 | 0.761 / 1.100 ok | 0.761 / 1.100 ok | 0.061 / 0.000 ok | 0.061 / 0.000 ok |
| 0.95 | -0.000 / 0.000 FLIP | -0.000 / 0.000 FLIP | 0.073 / 0.000 ok | 0.073 / 0.000 ok |
| 1.00 | -0.000 / 0.000 FLIP | -0.000 / 0.000 FLIP | 0.087 / 0.000 ok | 0.087 / 0.000 ok |
| 1.05 | -0.000 / 0.000 FLIP | -0.000 / 0.000 FLIP | 0.101 / 0.000 ok | 0.101 / 0.000 ok |
| 1.10 | 0.000 / 0.000 FLIP | 0.000 / 0.000 FLIP | 0.116 / 0.000 ok | 0.116 / 0.000 ok |

Refinement row Q=1 (VBL=0, HWWLL): 5 mV steps 0.905..0.950 V, 20 ns plateau: 0.905:-, 0.910:-, 0.915:-, 0.920:-, 0.925:-, 0.930:-, 0.935:-, 0.940:-, 0.945:-, 0.950:F   (run sim/disturb_fine_rQ1/run_20261117_152824_2936384)
Refinement col Q=1 (HBL=0, VWWLL): 5 mV steps 0.905..0.950 V, 20 ns plateau: 0.905:-, 0.910:-, 0.915:-, 0.920:-, 0.925:-, 0.930:-, 0.935:-, 0.940:-, 0.945:-, 0.950:F   (run sim/disturb_fine_cQ1/run_20261117_152828_2936617)

Flip voltages:
- row Q=1 (VBL=0, HWWLL): flips at 0.950 V (highest non-flip 0.945 V)
- col Q=1 (HBL=0, VWWLL): flips at 0.950 V (highest non-flip 0.945 V)
- row Q=0 (VBL=VDD, HWWLL): no flip up to 1.10 V
- col Q=0 (HBL=VDD, VWWLL): no flip up to 1.10 V
