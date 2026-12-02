# setup.csh -- source this file to set up the project environment (csh / tcsh):   source setup.csh
# Variables set here (the values can be overridden from the environment before sourcing):
#   PROJ_ROOT      directory of this file
#   PDK_DIR        folder of the Cadence GPDK045 kit (default: $PROJ_ROOT/model_files); cds.lib and the scripts use it
#   CADENCE_SETUP  csh file that sets up the Cadence tools (CDSHOME, licence, PATH); sourced by run_virtuoso.csh
#   PYTHON         Python 3 interpreter used by the shell scripts
set _setup_src = ()
if ($?_) set _setup_src = ($_)
if ($#_setup_src >= 2) then
    setenv PROJ_ROOT `dirname $_setup_src[2]`
    setenv PROJ_ROOT `cd $PROJ_ROOT; pwd`
else if ($?PROJ_ROOT) then
    # non-interactive shell: $_ is not available, keep the PROJ_ROOT given by the caller
else if (-f ./setup.csh) then
    setenv PROJ_ROOT `pwd`
else
    echo "setup.csh: cannot find the project folder; cd into it or set PROJ_ROOT first"
endif
if (! $?PDK_DIR) setenv PDK_DIR $PROJ_ROOT/model_files
# Default only: ~/cshrc_new is the Cadence setup file of the lab machine this project was run on. It will not exist on your machine;
# set CADENCE_SETUP to your own site's Cadence setup file (before sourcing this file) to override it.
if (! $?CADENCE_SETUP) setenv CADENCE_SETUP ~/cshrc_new
if (! $?PYTHON) setenv PYTHON python3
unset _setup_src
