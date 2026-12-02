#!/bin/csh
# Start Virtuoso for the 11T SRAM project (interactive session). Usage: ./run_virtuoso.csh   (or: csh run_virtuoso.csh)
set _here = `dirname $0`
setenv PROJ_ROOT `cd $_here; pwd`
source $PROJ_ROOT/setup.csh
mkdir -p $PROJ_ROOT/logs
if (! -f $CADENCE_SETUP) then
    echo "run_virtuoso.csh: Cadence setup file $CADENCE_SETUP not found; set CADENCE_SETUP to your tool setup file"
    exit 1
endif
source $CADENCE_SETUP
setenv CDS_LOG_PATH $PROJ_ROOT/logs
setenv CDS_LOG_VERSION sequential
cd $PROJ_ROOT
virtuoso -cdslib ./cds.lib
