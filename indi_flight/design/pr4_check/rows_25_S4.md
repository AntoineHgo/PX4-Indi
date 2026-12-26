# PR4 review check, rows 25-32 and S1-S4 (tree 20ef24f7a2 at /tmp/pr4_2ef)

| Item | Verdict | Decision |
|---|---|---|
| 25 uORB doc standard | CONFIRMED | description block + [@range]/[@frame]/[@invalid] tags |
| 26 allocator_valid | CONFIRMED | change the msg comment only |
| 27 simulation example | CONFIRMED | delete sentence l.112, "restart the simulation" l.91, add take-off and mode switch |
| 28 failsafe developer note | CONFIRMED | test once in SITL, then describe, else delete note |
| 29 refused gains rule | CONFIRMED | reword l.163, add MPC_THR_HOVER to reason 1 |
| 30 touchdown limitation | CONFIRMED | rewrite l.257 once finding 2 is settled |
| 31 board file | PARTLY | reduce to the single CONFIG line (raptor/neural are full copies too) |
| 32 msg tab alignment | CONFIRMED | one space before every comment |
| S1 K = 20 echo | CONFIRMED | highest K shown to work is 16; fix indi.md advice; Gazebo pending |
| S2 PR text | CONFIRMED | one sentence overstated |
| S3 notch delay | CONFIRMED | one sentence in MC_INDI_ERPM_DLY |
| S4 release notes | CONFIRMED | one bullet in releases/main.md |

## Evidence notes
- 25/32: msg lines 2-27 all use tabs (cat -A); line 1 is only a title. uorb_documentation.md:45 one space.
- 26: McIndiControl.cpp:579, IndiAllocator.cpp:424 (finite && u_meas_valid), IndiControlCycle.cpp:398.
- 27: indi.md:91, :112; raptor.md (docs/en/neural_networks) :92, :122 `commander takeoff`.
- 29: IndiControlCycle.cpp:59-62, :81-86 accept 0 for position/velocity/attitude P; :64-65 hover between min and max.
  The rate-gain rule (positive) was not re-checked; verify when editing.
- 30: MulticopterLandDetector.cpp:229 and the "actively published" test; McIndiControl.cpp:540-544 publishes it.
- 31: diff indi vs default = line 44 only. zenoh.px4board = 1 line. raptor differs from default in 5 lines
  (PLATFORM_POSIX, BOARD_TESTING order), neural 74 lines; full copies are common, but the one-line form works.

## S1 result (bench/pr4_review/law/echo_k20.cpp, run once, plus a K sweep with the same Sim)
- Original run: `tau_real 0.025 ACT_TC 0.050 K 20 echo 1: max tilt 31.9, final p 3.00 0.00 149.77 yaw 1.00, |w| after 12 s 0.841 rad/s`
  (z = 149.77 in NED: a descent, rotors saturated). K 10 cases end at z -1.00, |w| 0.000.
- Sweep (tau_real 0.025, ACT_TC 0.05, echo 1): K 10, 12, 14, 16 pass (z -1.00, |w| 0); K 18 fails (z 119.3); K 20 fails.
  With the true rpm (echo 0) all K up to 20 pass. So the failure is tied to echoed rpm (no motor lag in the measurement).
- Decision: no structural fix known. indi.md:212 should say: defaults 10 rad/s; with the stock gz_x500 (echoed rpm)
  16 is the highest value shown to work in simulation, 18 and above ended in a saturated descent; do not advise 20.
  Gazebo pending.

## S2 sentences (PR #4 body vs STATE.md:3-12)
1. "INDI cells: arm, take off, hover, one position step, land." Take-off and landing were stock modes, INDI flew hold and step.
Not overstated but worth a note: STATE lists G2 roll/pitch step 0/6, G3 not passed, no hardware flight; the body mentions only
"experimental". The comparison numbers (overshoot 8.5 % vs 9.4 %) were not re-derived here.

## S3
mc_indi_control_params.yaml:179-185 long text names no notch filter; add: "Enabled gyro notch filters add about 1 to 2 ms; add it here."

## S4
`grep -i indi docs/en/releases/main.md` finds nothing; add one bullet next to the other new-mode entries.
