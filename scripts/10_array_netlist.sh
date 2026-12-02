#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/setup.sh"      # PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON and the cadence() helper
P="$PROJ_ROOT"
# usage: 10_array_netlist.sh <lib> <cell>  -> netlist/<cell>_<timestamp>.scs (new file every time) + prints the md5 check of the schematic before/after
LIB=${1:?lib}; CELL=${2:?cell}
mkdir -p "$P/logs"
TS=$(date +%Y%m%d_%H%M%S); LOG=$P/logs/netlist_${CELL}_$TS.log
LIBDIR=$(awk -v l="$LIB" '$1=="DEFINE" && $2==l {print $3}' "$P/cds.lib"); LIBDIR=$(eval echo "$LIBDIR")
[ "${LIBDIR#/}" = "$LIBDIR" ] && LIBDIR=$P/${LIBDIR#./}
SCH=$LIBDIR/$CELL/schematic/sch.oa
M1=$(md5sum "$SCH" | cut -d' ' -f1)
NETLIST_LIB=$LIB NETLIST_CELL=$CELL cadence "cd $P/logs && virtuoso -nograph -cdslib $P/cds.lib -log $LOG -replay $P/cadence_skill/10_netlist_any.il" > /dev/null 2>&1
ND=$(sed -n 's/^\\o NETLISTDIR: //p' "$LOG" | tail -1)
[ -n "$ND" ] && [ -f "$ND/netlist" ] || { echo "10_array_netlist: no netlist (see $LOG)"; exit 1; }
cp -n "$ND/netlist" "$P/netlist/${CELL}_$TS.scs" && echo "$P/netlist/${CELL}_$TS.scs"
echo "schematic md5 before=$M1 after=$(md5sum "$SCH" | cut -d' ' -f1)"
