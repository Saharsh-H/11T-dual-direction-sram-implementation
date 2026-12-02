; tb_lib.il - helpers for building NEW schematics in sram11t from batch SKILL (loaded by 10_create_sense_stage.il and 11_tb_*.il).
; Nothing here opens an existing cellview for write. s11Guard refuses to touch a cell that already exists.

procedure(s11Center(bb)
  list((xCoord(car(bb)) + xCoord(cadr(bb))) / 2.0  (yCoord(car(bb)) + yCoord(cadr(bb))) / 2.0))

; stub = short wire from terminal termName of inst, pointing away from the instance centre, carrying net label netName
procedure(s11Stub(cv inst termName netName @optional (len 0.25))
  let((term pinBB pc ic dx dy p2 wires sx sy)
    term = car(setof(x inst~>master~>terminals x~>name == termName))
    unless(term error("no terminal %s on %s/%s" termName inst~>libName inst~>cellName))
    pinBB = dbTransformBBox(car(term~>pins)~>fig~>bBox inst~>transform)
    pc = s11Center(pinBB)
    ic = s11Center(inst~>bBox)
    dx = car(pc) - car(ic)  dy = cadr(pc) - cadr(ic)
    sx = if(dx >= 0 then len else 0.0 - len)
    sy = if(dy >= 0 then len else 0.0 - len)
    if(abs(dx) >= abs(dy)
      then p2 = list(xCoord(pc) + sx yCoord(pc))
      else p2 = list(xCoord(pc) yCoord(pc) + sy))
    wires = schCreateWire(cv "draw" "full" list(pc p2) 0.0625 0.0625 0.0)
    schCreateWireLabel(cv car(wires) p2 netName "lowerLeft" "R0" "stick" 0.0625 nil)
    nil))

; set one CDF parameter value of an instance (runs no callback unless runCb)
procedure(s11SetParam(inst pname val)
  let((cdf prm)
    cdf = cdfGetInstCDF(inst)
    cdfgData = cdf  cdfgForm = nil
    prm = get(cdf pname)
    unless(prm error("instance %s (%s/%s) has no CDF parameter %s" inst~>name inst~>libName inst~>cellName pname))
    prm->value = val
    nil))

; MOS with the explicit geometry used by scripts/sramlib.py Bench.line (single finger, sa = sb = 140n, sd = 160n).
; CDF callbacks cannot run in batch (PasCdfCommitValue), so every size-dependent parameter is set here: w fw l as ad ps pd nrd nrs.
; sca scb scc stay at their CDF defaults (same values as in the 11t_cell devices).
procedure(s11SetMosGeom(inst w l asv adv psv pdv nrdv)
  s11SetParam(inst "l" l)
  s11SetParam(inst "fw" w)
  s11SetParam(inst "w" w)
  s11SetParam(inst "as" asv)  s11SetParam(inst "ad" adv)
  s11SetParam(inst "ps" psv)  s11SetParam(inst "pd" pdv)
  s11SetParam(inst "nrd" nrdv)  s11SetParam(inst "nrs" nrdv)
  nil)

; refuses to touch an existing cell. Exception: S11_RETRY_OWN=1 lets a re-run rebuild a cell THIS TASK created earlier
; (never one of the pre-existing cells listed here).
procedure(s11Guard(lib cell)
  cond(
    (!ddGetObj(lib cell) t)
    (member(cell list("11t_cell" "11t_cell_tb_wr" "array64x64" "inv" "inv_tb" "row64"))
      printf("RESULT: ABORT %s/%s is a pre-existing cell - nothing written\n" lib cell) nil)
    (getShellEnvVar("S11_RETRY_OWN") == "1" printf("NOTE: rebuilding own new cell %s/%s\n" lib cell) t)
    (t printf("RESULT: ABORT %s/%s already exists - nothing written\n" lib cell) nil)))

procedure(s11Master(lib cell @optional (view "symbol"))
  dbOpenCellViewByType(lib cell view nil "r"))

procedure(s11Pins(cv pinList)
  ; pinList: list of (name dir x y)
  let((ipin opin iopin)
    ipin  = dbOpenCellViewByType("basic" "ipin"  "symbol" nil "r")
    opin  = dbOpenCellViewByType("basic" "opin"  "symbol" nil "r")
    iopin = dbOpenCellViewByType("basic" "iopin" "symbol" nil "r")
    foreach(p pinList
      schCreatePin(cv case(cadr(p) ("input" ipin) ("output" opin) (t iopin)) car(p) cadr(p) nil list(caddr(p) cadddr(p)) "R0"))))

; symbol from the schematic's pin list (schPinListToSymbol; schPinListToView has a different signature in IC23.1)
procedure(s11MakeSymbol(lib cell)
  let((pl)
    pl = schSchemToPinList(lib cell "schematic")
    printf("PINLIST: %L\n" pl)
    errset(schPinListToSymbol(lib cell "symbol" pl) t)
    if(ddGetObj(lib cell "symbol") then "ok" else "FAILED")))

; ---- testbench helpers -------------------------------------------------------------------------------------------
procedure(s11Place(cv lib cell name x y @optional (orient "R0") (view "symbol"))
  dbCreateInst(cv s11Master(lib cell view) name list(x y) orient))

; connect: list of (terminal net) pairs; every terminal gets a labelled stub
procedure(s11Conn(cv inst pairs)
  foreach(p pairs s11Stub(cv inst car(p) cadr(p))) nil)

procedure(s11Eng(x)   ; seconds -> "2.309786n"
  sprintf(nil "%.7gn" x * 1e9))

; analogLib vpwl: pts = list of (t_seconds volts)
procedure(s11SetVpwl(inst pts)
  let((i)
    s11SetParam(inst "tvpairs" length(pts))
    i = 1
    foreach(pt pts
      s11SetParam(inst sprintf(nil "t%d" i) s11Eng(car(pt)))
      s11SetParam(inst sprintf(nil "v%d" i) sprintf(nil "%g" cadr(pt) * 1.0))
      i = i + 1)
    nil))

procedure(s11Report(cv)
  foreach(inst cv~>instances
    when(inst~>purpose != "pin" && !member(inst~>cellName list("ipin" "opin" "iopin"))
      printf("INST: %s %s/%s " inst~>name inst~>libName inst~>cellName)
      foreach(itm inst~>instTerms printf("%s=%s " itm~>name if(itm~>net itm~>net~>name "-")))
      printf("\n"))))
