;; 01_cell_ops_sramsim.il -- simulate the single 11T cell through a sequence of operations,
;; with no testbench schematic and no Maestro.
;;
;;   load(strcat(getShellEnvVar("PROJ_ROOT") "/cadence_skill/01_cell_ops_sramsim.il"))
;;   sramsim()                                         ; default sequence, VDD 1.1 V, tt, 27 C
;;   sramsim(?ops '("w1r" "hold" "rr" "w0c" "rc"))     ; your own sequence
;;   sramsim(?vdd 0.8 ?corner "ss" ?temp 80)
;;
;; ops (one slot of length T each):
;;   w1r / w0r   row-wise write 1 / 0     VBL,VBLB = data ; HWWLL + HWWLR on
;;   w1c / w0c   column-wise write 1 / 0  HBL,HBLB = data ; VWWLL + VWWLR on
;;   rr          row-wise read            HRWL on, VRBL senses (falls if Q = 1)
;;   rc          column-wise read         VRWL on, HRBL senses (falls if Q = 1)
;;   hold        all wordlines off
;;
;; slot timing:  [0, 0.4T) precharge read lines (PRE low)   [0.5T, 0.9T) wordline on   sample at 0.97T
;; idle lines (D15): unused wordlines 0, write bitlines at VDD, read lines precharged to VDD.
;; read lines: one PMOS precharge 480n/45n each + lumped capacitor ?cline.
;; keys: ?lib ?cell ?ops ?T ?tr ?vdd ?corner ?temp ?cline
;; output (into $SRAMSIM_OUT, a new run_<timestamp> dir per run when started by scripts/01_cell_ops.sh): sim/sramsim/stimulus.scs, report.txt

sramsimModel  = strcat(getShellEnvVar("PDK_DIR") "/models/spectre/gpdk045.scs")
sramsimOutDir = or(getShellEnvVar("SRAMSIM_OUT") strcat(getShellEnvVar("PROJ_ROOT") "/sim/sramsim/manual"))   ; scripts/01_cell_ops.sh sets SRAMSIM_OUT = sim/sramsim/run_<timestamp>

sramsimDefaultOps = '("w0r" "hold" "rr" "rc"  "w1r" "hold" "rr" "rc"
                      "w0c" "hold" "rr" "rc"  "w1c" "hold" "rr" "rc"
                      "w0r" "hold" "rr" "rc")
sramsimDriven = '("PRE" "HWWLL" "HWWLR" "VWWLL" "VWWLR" "HRWL" "VRWL" "VBL" "VBLB" "HBL" "HBLB")
sramsimPhases = '(("A" 0.0) ("G" 0.4) ("B" 0.5) ("C" 0.9))

procedure(sramsimLog(port fmt @rest args)
  apply('printf cons(fmt args))
  apply('fprintf cons(port cons(fmt args))))

;; level of a driven signal during one phase of one op
procedure(sramsimLevel(sig op ph vdd)
  let((acc)
    acc = (ph == "B")
    cond(
      ((sig == "PRE") if(ph == "A" 0.0 vdd))
      (member(sig '("HWWLL" "HWWLR")) if(acc && member(op '("w1r" "w0r")) vdd 0.0))
      (member(sig '("VWWLL" "VWWLR")) if(acc && member(op '("w1c" "w0c")) vdd 0.0))
      ((sig == "HRWL") if(acc && op == "rr" vdd 0.0))
      ((sig == "VRWL") if(acc && op == "rc" vdd 0.0))
      ((sig == "VBL")  if(op == "w0r" 0.0 vdd))
      ((sig == "VBLB") if(op == "w1r" 0.0 vdd))
      ((sig == "HBL")  if(op == "w0c" 0.0 vdd))
      ((sig == "HBLB") if(op == "w1c" 0.0 vdd))
      (t 0.0))))

;; PWL waveform text for one signal over the whole op sequence
procedure(sramsimPwl(sig ops T tr vdd)
  let((pts prev cur s tb)
    prev = sramsimLevel(sig car(ops) "A" vdd)
    pts = list(sprintf(nil "0 %g" prev))
    s = 0
    foreach(op ops
      foreach(ph sramsimPhases
        cur = sramsimLevel(sig op car(ph) vdd)
        when(cur != prev
          tb = s*T + cadr(ph)*T
          pts = append1(pts sprintf(nil "%.6e %g %.6e %g" tb prev tb+tr cur))
          prev = cur))
      s++)
    buildString(pts " \\\n    ")))

procedure(sramsimStim(file ops T tr vdd cline)
  let((p)
    p = outfile(file "w")
    unless(p error("sramsim: cannot write %s" file))
    fprintf(p "// sramsim stimulus: %d ops, T=%g, VDD=%g\n" length(ops) T vdd)
    fprintf(p "V_VDD (VDD 0) vsource dc=%g type=dc\n" vdd)
    fprintf(p "V_GND (GND 0) vsource dc=0 type=dc\n")
    foreach(sig sramsimDriven
      fprintf(p "V_%s (%s 0) vsource type=pwl wave=[ %s ]\n" sig sig sramsimPwl(sig ops T tr vdd)))
    fprintf(p "MPV (VRBL PRE VDD VDD) g45p1svt w=480n l=45n nf=1 as=67.2f ad=67.2f ps=1.24u pd=1.24u sa=140n sb=140n sd=160n\n")
    fprintf(p "MPH (HRBL PRE VDD VDD) g45p1svt w=480n l=45n nf=1 as=67.2f ad=67.2f ps=1.24u pd=1.24u sa=140n sb=140n sd=160n\n")
    fprintf(p "C_VRBL (VRBL 0) capacitor c=%g\n" cline)
    fprintf(p "C_HRBL (HRBL 0) capacitor c=%g\n" cline)
    close(p)
    t))

procedure(sramsim(@key (lib "sram11t") (cell "11t_cell") (ops nil) (T 2e-9) (tr 20e-12)
                  (vdd 1.1) (corner "tt") (temp 27) (cline 10e-15))
  let((dir stim stop rep q s tS vQ vQB vV vH bQ bQB expQ rd ok okAll res expTxt sigs png prevB flipTxt nWr nFlip)
    unless(ops ops = sramsimDefaultOps)
    T = float(T)  tr = float(tr)  vdd = float(vdd)  temp = float(temp)  cline = float(cline)
    stop = length(ops) * T
    dir = sramsimOutDir
    system(sprintf(nil "mkdir -p %s" dir))
    stim = strcat(dir "/stimulus.scs")
    sramsimStim(stim ops T tr vdd cline)

    simulator('spectre)
    design(lib cell "schematic")
    resultsDir(strcat(dir "/sim"))
    modelFile(list(sramsimModel corner))
    definitionFile(stim)
    temp(temp)
    analysis('tran ?stop stop ?errpreset "moderate")
    run()
    unless(selectResult('tran) error("sramsim: no tran results -- see %s/sim/psf/spectre.out" dir))

    rep = outfile(strcat(dir "/report.txt") "w")
    sramsimLog(rep "\nsramsim %s/%s   VDD=%g V  %s  %g C  T=%g ns  Cline=%g fF\n"
               lib cell vdd corner temp T*1e9 cline*1e15)
    sramsimLog(rep "%-4s %-5s %7s %7s %7s %7s  %-16s %s\n" "slot" "op" "Q" "QB" "VRBL" "HRBL" "expect" "result")
    q = nil  okAll = t  s = 0  prevB = nil  nWr = 0  nFlip = 0
    foreach(op ops
      tS = (s + 0.97) * T
      vQ  = value(v("/Q") tS)     vQB = value(v("/QB") tS)
      vV  = value(v("/VRBL") tS)  vH  = value(v("/HRBL") tS)
      bQ  = if(vQ > vdd/2 1 0)    bQB = if(vQB > vdd/2 1 0)
      expQ = cond((member(op '("w1r" "w1c")) 1)
                  (member(op '("w0r" "w0c")) 0)
                  (t q))
      ok = t
      when(expQ && bQ != expQ ok = nil)
      when(bQB == bQ ok = nil)
      when(op == "rr" && expQ
        rd = if(vV < vdd/2 1 0)
        when(rd != expQ ok = nil))
      when(op == "rc" && expQ
        rd = if(vH < vdd/2 1 0)
        when(rd != expQ ok = nil))
      expTxt = cond((!expQ "-")
                    ((op == "rr") sprintf(nil "Q=%d VRBL %s" expQ if(expQ == 1 "low" "high")))
                    ((op == "rc") sprintf(nil "Q=%d HRBL %s" expQ if(expQ == 1 "low" "high")))
                    (t sprintf(nil "Q=%d" expQ)))
      flipTxt = ""
      when(member(op '("w1r" "w0r" "w1c" "w0c"))
        nWr++
        flipTxt = cond((prevB == nil " (start state unknown)")
                       ((prevB == expQ) " (no flip)")
                       (t nFlip++ " (flipped)")))
      res = if(expQ sprintf(nil "%s%s" if(ok "OK" "FAIL") flipTxt) "n/a")
      unless(ok okAll = nil)
      sramsimLog(rep "%-4d %-5s %7.3f %7.3f %7.3f %7.3f  %-16s %s\n" s op vQ vQB vV vH expTxt res)
      q = expQ || bQ
      prevB = bQ
      s++)
    sramsimLog(rep "writes: %d, of which Q really flipped: %d\n" nWr nFlip)
    sramsimLog(rep if(okAll "ALL SLOTS PASS\n" "*** SOME SLOTS FAIL ***\n"))
    close(rep)
    printf("report: %s/report.txt\nstimulus: %s\n" dir stim)

    printf("NETLISTDIR: %s\n" asiGetNetlistDir(asiGetCurrentSession()))
    okAll))
