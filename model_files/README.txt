Put the Cadence Generic 45 nm PDK here (or point PDK_DIR to it).

Expected kit: GPDK045 version 6.0 (09-September-2019), distributed as gpdk045_v_6_0.tar.gz, extracted so that this folder
contains the kit's top level, i.e. PDK_DIR is the folder that holds:

    gpdk045/                              the Virtuoso library (tech file, pcells, cdsinfo.tag, libInit.il, ...)  -> used by cds.lib
    models/spectre/gpdk045.scs            Spectre corner file (sections tt, ff, ss, fs, sf, mc)                  -> used by all benches
    models/spectre/gpdk045_mos.scs        included by gpdk045.scs (and the other gpdk045_*.scs files next to it)

Use the kit files unmodified.

The kit is licensed by Cadence and is not part of this submission.
Alternative to copying: leave this folder empty and set the environment variable PDK_DIR to an existing kit folder before
sourcing setup.csh / setup.sh, for example:   setenv PDK_DIR /path/to/gpdk045_v_6_0
