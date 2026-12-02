#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/setup.sh"      # PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON and the cadence() helper
P="$PROJ_ROOT"
# Run cadence_skill/01_cell_ops_sramsim.il in batch on sram11t/11t_cell and plot it. Output: sim/sramsim/run_<timestamp>/
# env (optional): SRAMSIM_VDD (1.1), SRAMSIM_CORNER (tt), SRAMSIM_TEMP (27)
mkdir -p "$P/logs"
TS=$(date +%Y%m%d_%H%M%S)
export SRAMSIM_OUT=$P/sim/sramsim/run_$TS
mkdir -p "$SRAMSIM_OUT"
cadence "cd $P/logs && virtuoso -nograph -cdslib $P/cds.lib -log batch_sramsim_$TS.log -replay $P/cadence_skill/01_cell_ops_batch.il" > /dev/null 2>&1
# keep a copy of the OCEAN netlist and re-run it standalone with psfascii output (clean exit status, readable by Python)
N=$(sed -n 's/^\\o NETLISTDIR: //p' "$P/logs/batch_sramsim_$TS.log" | tail -1)
[ -n "$N" ] && [ -f "$N/input.scs" ] || { echo "01_cell_ops: no netlist (see $P/logs/batch_sramsim_$TS.log)"; exit 1; }
mkdir -p "$SRAMSIM_OUT/netlist_copy" "$SRAMSIM_OUT/rerun/psf"
cp "$N/input.scs" "$N/ade_e.scs" "$SRAMSIM_OUT/netlist_copy/"
cp "$N/input.scs" "$N/ade_e.scs" "$SRAMSIM_OUT/rerun/"
sed -i 's#sensfile="[^"]*"##' "$SRAMSIM_OUT/rerun/input.scs"
cadence "cd $SRAMSIM_OUT/rerun && spectre -64 input.scs +escchars -format psfascii -raw psf =log psf/spectre.out" > /dev/null 2>&1
echo "standalone spectre exit=$?: $(grep -E 'completes with' $SRAMSIM_OUT/rerun/psf/spectre.out)"
"$PYTHON" "$P/scripts/01_cell_ops_plot.py" "$SRAMSIM_OUT" "$SRAMSIM_OUT/01_cell_ops.png" && echo "figure: $SRAMSIM_OUT/01_cell_ops.png"
echo "$SRAMSIM_OUT"
grep -E 'SRAMSIM_RESULT|\*Error\*' "$P/logs/batch_sramsim_$TS.log" | cut -c1-200
cat "$SRAMSIM_OUT/report.txt"
