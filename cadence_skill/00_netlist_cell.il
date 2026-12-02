; 00_netlist_cell.il  (READ-ONLY: createNetlist writes only into the netlist dir, never into the cellview)
; Netlists sram11t/11t_cell/schematic with OCEAN createNetlist
; and prints the netlist directory. scripts/00_netlist_cell.sh then wraps the device lines into subckt cell11t.
simulator('spectre)
design("sram11t" "11t_cell" "schematic")
modelFile(list(strcat(getShellEnvVar("PDK_DIR") "/models/spectre/gpdk045.scs") "tt"))
createNetlist(?recreateAll t ?display nil)
printf("NETLISTDIR: %s\n" asiGetNetlistDir(asiGetCurrentSession()))
exit()
