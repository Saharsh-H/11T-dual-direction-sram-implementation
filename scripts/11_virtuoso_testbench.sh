#!/bin/bash
# usage: scripts/11_virtuoso_testbench.sh <cell> [run]
#   <cell> = tb_col64_read | tb_row64_read | tb_col64_or | tb_row64_or | tb_bcam3x3_col
#   Opens the Maestro view of sram11t/<cell> in a batch Virtuoso session (no GUI), rewrites its setup from virtuoso_testbench_skill/21_mae_<cell>.il
#   and, with "run", simulates it and prints the output values (t_eval / t_pre / f_MHz, or ML_min_0..2 for the BCAM).
# Needs PROJ_ROOT, PDK_DIR and CADENCE_SETUP (source setup.sh does it). The Maestro setup refers to $PROJ_ROOT and $PDK_DIR, so it works from any folder.
# Maestro writes the run into ~/simulation/sram11t/<cell>/maestro/results/maestro/Interactive.N, i.e. OUTSIDE this folder; the first run of a fresh copy
# is Interactive.0 and replaces an Interactive.0 that is already there. Run it from a shell where PDK_DIR and CADENCE_SETUP are set.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/setup.sh"
CELL=${1:?cell}; MODE=${2:-setup}
mkdir -p "$PROJ_ROOT/logs"
LOG="$PROJ_ROOT/logs/virtuoso_tb_${CELL}_$(date +%Y%m%d_%H%M%S).log"
[ "$MODE" = run ] && export MAE_RUN=1
cadence "cd $PROJ_ROOT && virtuoso -nograph -cdslib ./cds.lib -log $LOG -replay $PROJ_ROOT/virtuoso_testbench_skill/21_mae_${CELL}.il" > /dev/null 2>&1
grep -E '^\\o MAE: (history|RESULT)|\*Error' "$LOG"
echo "log: $LOG"
