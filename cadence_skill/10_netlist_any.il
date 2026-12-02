; 10_netlist_any.il (READ-ONLY): netlist <NETLIST_LIB>/<NETLIST_CELL>/schematic with Virtuoso's si engine via OCEAN createNetlist (no simulation, no cellview change).
; Prints the netlist directory; scripts/10_array_netlist.sh copies the netlist to netlist/<cell>_<timestamp>.scs
let((lib cell)
  lib = getShellEnvVar("NETLIST_LIB") cell = getShellEnvVar("NETLIST_CELL")
  simulator('spectre)
  design(lib cell "schematic")
  modelFile(list(strcat(getShellEnvVar("PDK_DIR") "/models/spectre/gpdk045.scs") "tt"))
  createNetlist(?recreateAll t ?display nil)
  printf("NETLISTDIR: %s\n" asiGetNetlistDir(asiGetCurrentSession())))
exit()
