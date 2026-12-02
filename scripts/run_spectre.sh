#!/bin/bash
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/setup.sh"      # PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON and the cadence() helper
P="$PROJ_ROOT"
# Called by the Python bench drivers, which run it directly: it must keep its executable bit (chmod +x scripts/*.sh after unzipping a copy that lost it,
# otherwise: PermissionError: [Errno 13] ... run_spectre.sh). Needs csh/tcsh and a valid CADENCE_SETUP (see setup.sh).
# usage: run_spectre.sh <bench dir containing tb.scs>
# Copies tb.scs into <bench dir>/run_<timestamp>_<pid>/ (old runs are never overwritten), runs standalone Spectre with
# psfascii output, prints the run dir on the last stdout line. Exit 1 if Spectre did not finish with 0 errors.
B=${1:?bench dir}
R=$B/run_$(date +%Y%m%d_%H%M%S)_$$
mkdir -p "$R/psf" && cp "$B/tb.scs" "$R/tb.scs"
cadence "cd $R && spectre -64 tb.scs +escchars -format psfascii -raw psf =log psf/spectre.out" > /dev/null 2>&1
if ! grep -q 'completes with 0 errors' "$R/psf/spectre.out"; then
  echo "spectre failed, see $R/psf/spectre.out" >&2; echo "$R"; exit 1
fi
echo "$R"
