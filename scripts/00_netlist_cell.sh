#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/setup.sh"      # PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON and the cadence() helper
P="$PROJ_ROOT"
# Regenerate netlist/00_cell11t.scs from the SAVED schematic sram11t/11t_cell (read-only for the cell).
mkdir -p "$P/logs"
TS=$(date +%Y%m%d_%H%M%S); LOG=$P/logs/netlist_cell_$TS.log
SCH=$P/cadlib/sram11t/11t_cell/schematic/sch.oa
M1=$(md5sum "$SCH" | cut -d' ' -f1)
cadence "cd $P/logs && virtuoso -nograph -cdslib $P/cds.lib -log $LOG -replay $P/cadence_skill/00_netlist_cell.il" > /dev/null 2>&1
ND=$(sed -n 's/^\\o NETLISTDIR: //p' "$LOG" | tail -1)
[ -n "$ND" ] && [ -f "$ND/netlist" ] || { echo "00_netlist_cell: no netlist (see $LOG)"; exit 1; }
cp "$ND/netlist" "$P/logs/raw_netlist_cell11t_$TS.scs"
"$PYTHON" "$P/scripts/make_subckt.py" "$P/logs/raw_netlist_cell11t_$TS.scs" "$P/netlist/00_cell11t.scs" "$SCH" || exit 1
[ "$M1" = "$(md5sum "$SCH" | cut -d' ' -f1)" ] && echo "sch.oa unchanged during netlisting" || echo "WARNING: sch.oa changed"
