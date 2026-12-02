; 01_create_lib.il
; Create project library sram11t at $PROJ_ROOT/cadlib/sram11t and attach it to the gpdk045 tech library.
; Refuses to run if sram11t is already defined.
; Run (from the project folder, after sourcing setup.sh or setup.csh and the Cadence setup):
;   virtuoso -nograph -cdslib $PROJ_ROOT/cds.lib -replay $PROJ_ROOT/cadence_skill/01_create_lib.il
; The shipped library already exists, so this script then only reports that.

let((libName libPath lib)
  libName = "sram11t"
  libPath = strcat(getShellEnvVar("PROJ_ROOT") "/cadlib/sram11t")
  if(ddGetObj(libName) then
    printf("RESULT: ABORT library %s already exists at %s\n" libName ddGetObj(libName)~>readPath)
  else
    createDirHier(strcat(getShellEnvVar("PROJ_ROOT") "/cadlib"))
    lib = ddCreateLib(libName libPath)
    if(lib then
      techSetTechLibName(lib "gpdk045")
      printf("RESULT: created %s at %s\n" libName lib~>readPath)
      printf("RESULT: techLibName -> %L\n" techGetTechLibName(lib))
    else
      printf("RESULT: FAILED ddCreateLib\n")
    )
  )
)
exit()
