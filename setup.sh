# setup.sh -- source this file from bash scripts:   source setup.sh
# Same variables as setup.csh (PROJ_ROOT, PDK_DIR, CADENCE_SETUP, PYTHON). The default of CADENCE_SETUP is read from setup.csh,
# so that file stays the single place where it is set. Also defines cadence "<command>": run a command in the Cadence environment.
_here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PROJ_ROOT="$_here"
export PDK_DIR="${PDK_DIR:-$PROJ_ROOT/model_files}"
if [ -z "$CADENCE_SETUP" ]; then
  CADENCE_SETUP=$(sed -n 's/.*setenv CADENCE_SETUP[[:space:]]\{1,\}//p' "$PROJ_ROOT/setup.csh" | head -1)
  CADENCE_SETUP=$(eval echo "$CADENCE_SETUP")
fi
export CADENCE_SETUP
export PYTHON="${PYTHON:-python3}"
cadence() { csh -f -c "source $CADENCE_SETUP >& /dev/null; $*"; }
unset _here
