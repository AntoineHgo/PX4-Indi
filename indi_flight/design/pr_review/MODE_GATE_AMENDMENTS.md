# Gate amendments for INDI as its own flight mode (G2-G6)

Basis: owner directive 2026-12-02 (late), items 3-7; `MODE_DESIGN.md` C, D. Source text: `GATES.md` G2 (l.103), G2-STEP,
G3-G8 FINAL sections 3-6, amendments Q13-Q35. No threshold is lowered. Old verdicts stand as history; every KEEP/AMEND
row is re-flown on `pr/indi-control`. "Entry" = switch from a stock mode (hover or moving) to INDI in flight; "stock
take-off" = stock Take-off/Position mode to 3 m, then entry. Not verified by flight or SITL: everything below.

## G2

| row | current test | verdict | amended test / reason |
|---|---|---|---|
| G2 rate roll/pitch/yaw, break M3a | torque-setpoint break via `MC_INDI_INJ_*`, GM 6 dB, PM 45 deg | AMEND | Same multisine and thresholds; d is the sim physical torque disturbance (G1.5 injector, applied within 1 step), c = module torque setpoint from `indi_control_status`, L = -c/(c+d). Injection code is gone. |
| G2 attitude roll/pitch/yaw | break at attitude-loop output via `INJ_PT 1` | AMEND | No break point exists without injection. Measured with the rate-row method at the acceleration input (G2 outer row); the attitude loop is no longer a separate cell. Owner point 1. |
| G2 INDI acceleration z, xy | break at stage output t_c via `PINJ_PT 1` | AMEND | Sim force disturbance d at the plant, c = commanded acceleration; same thresholds. Pass covers the whole outer chain (accel+att+rate). |
| G2 velocity/position z, xy | break at stage input a_ref via `PINJ_PT 0` | AMEND | Same as the row above (one combined outer cell per axis, plus a position-error-input cell only if a trajectory-setpoint-side excitation reproduces it). |
| G2 model-only (no telemetry) path | INDI held without rpm telemetry (O-5, F-1) | DROP | The allocator needs measured rpm; entry is refused without it. Tests removed behaviour. |
| G2 configurations 800/400 Hz | pass 800/400, 267 reported | KEEP | Gyro-driven loop rates unchanged. |
| G2 excitation setup | multisine in hover, 2 amplitudes | AMEND | Flown in INDI after stock take-off (hover reached by entry, then 10 s settle). Excitation as above. |
| G2 validity | `indi_rate_status` fault 0, landed 0, u=c+d | AMEND | `indi_control_status` fault 0, `nav_state` = INDI id for the whole window, u=c+d from the logged torque; landed is moot (entry only airborne). |
| G2 model cross-check, second key, plateau GM (Q13), hole reporter, 267 Hz, PID reference | as written | KEEP | Independent of the injection route; stock PID reference stays deferred (RC103). Linear model gets the static allocator gain only. |
| G2-STEP roll/pitch 15 deg | attitude-setpoint step, overshoot <= 5 %, settle <= 450 ms | AMEND | INDI mode takes only `trajectory_setpoint`: step = acceleration setpoint giving 15 deg tilt (a = g tan 15 deg); metric on truth tilt vs final value, same limits, includes the outer accel loop. Owner point 2. |
| G2-STEP yaw 45 deg | yaw step, overshoot <= 5 %, settle <= 1350 ms | AMEND | Yaw step in `trajectory_setpoint`; limits unchanged. |
| G2-STEP torque-step peak (reported) | torque step vs S61 values | KEEP | Reported only; sim torque injector. |

## G3

| row | current test | verdict | amended test / reason |
|---|---|---|---|
| Pre-test 20 runs | each injector at extreme + 5 sampled | KEEP | Sim-side injectors. |
| Factor table (G1 error, tau + asymmetry, delay, mass, inertia, sag, weak motor, sat corner, tel. latency, vibration, GNSS, EKF delay, wind, ACT_TC box Q27/28, Q22 box) | drawn plant and controller errors | KEEP | Controller errors drawn through `MC_INDI_*` params. |
| Telemetry dropout / loss 2 s / frozen 1 s | rpm faults in hold segments | AMEND | Same draws, applied after entry. Item 1 and 2 as written; what the mode does on stale rpm in flight is not specified in `MODE_DESIGN.md` (owner point 3). |
| Corners C1-C6 | 10 runs each | KEEP | Plant corners; C5 telemetry part as the row above. |
| Flight per run | arm, INDI take-off, hover, step_roll, lemniscate, hold | AMEND | Arm, stock take-off to 3 m, entry, hover 25 s, lemniscate via `trajectory_setpoint` player, event hover, hold >= 20 s (Q30/Q33 timing kept). `step_roll` segment dropped (no attitude input). |
| Mode mix 70/20/10 | position / stabilized / acro | AMEND | 100 % INDI mode; 300 runs unchanged. |
| Item 1 no LOC | tilt, height, contact, NaN, 5 m excursion | KEEP | Ground-contact rule now also catches a failed entry. |
| Item 2 no sustained oscillation | Q15/S225/Q33 skip windows | KEEP | Entry edge is a nav_state change: its 3 s window is skipped like any other. |
| Item 3 steady state | horizontal RMS, altitude mean, roll/pitch mean in attitude mode | AMEND | Horizontal and altitude limits unchanged; the attitude-mode roll/pitch part is DROPPED with the mode (no attitude runs). |
| Item 4 tracking | lemniscate RMS 0.5 / 0.3 m, PID guard Q35 | KEEP | Same player trajectory; PID guard uses stock position mode on the same draw. |
| Item 5 recovery (A and B, Q34) | reference per mode | AMEND | Position reference only; attitude and rate references are not applicable. Thresholds unchanged. |
| Item 6 rate mode RMS <= 5 deg/s | acro, zero sticks | DROP | No rate mode in INDI. |
| Campaign pass, class (a)/(b)/(c), Q27-Q35 rules, route-B excluded corner | as amended | KEEP | Unchanged. Existing G3 NOT PASSED stays history; the new campaign is a new run of the same gate. |
| PID reported on 60 seeds | PID on same seeds | KEEP | Stock position mode, zero diff. |

## G4

| row | current test | verdict | amended test / reason |
|---|---|---|---|
| Profiles quiet/typical/harsh | noise and vibration profiles | KEEP | Sim-side. |
| Hover 60 s, cruise lemniscate | 3 profiles x 3 flights x 3 seeds | KEEP | Flown in INDI after stock take-off and entry; the trajectory comes from the player. |
| Acro stick-free hover 60 s, stick quantisation model | acro with stick model | DROP | No acro in INDI; the stick model is used only there (G5.1/G5.2 gone too). 27 runs become 18. |
| Metrics R20, R4, C20, C4, clip | ripple and command effort | KEEP | Computed on `actuator_motors` (module only publisher). |
| Pass limits table, harsh G3 1-3 | per profile limits | KEEP | Unchanged. |
| Command chatter detector (Q14/Q15/Q18/Q19) | 20-100 Hz, skip windows at nav_state change and land | AMEND | Skip window around the entry edge (3 s, Q15). The land-entry/touchdown skip (Q18) is DROPPED: landing is stock. |
| PID guard (Q20) | INDI-only line at transitions fails | AMEND | Transition = entry edge; PID reference = stock position mode, same scenario and seed; rule unchanged. |
| Harsh-cruise rate flags | informational | KEEP | |

## G5

| row | current test | verdict | amended test / reason |
|---|---|---|---|
| Stack and validity | `MC_RATE_CTL_TYPE 1`, `MC_INDI_POS_EN 1`, no `mc_pos_control` | AMEND | Valid only if `MC_INDI_EN 1`, `nav_state` = INDI id over the metric window and `indi_control_status` exists; stock modules run beside. |
| G5.1 stabilized/acro stick steps | rate error 10 deg/s, tilt 3 deg | DROP | No stick modes in INDI. |
| G5.2 altctl/posctl stick steps | z 0.3 m, xy 0.5 m, settle 4 s | AMEND | Same steps as velocity setpoints (vz 1 m/s 2 s; vx 3 m/s to 3 m) in `trajectory_setpoint`; limits, Q10 band unchanged. |
| G5.3 hold in wind | RMS <= 0.3 m, 5 m/s + gust | AMEND | Enter INDI at hover, constant setpoint, same wind and limits. |
| G5.3 4-waypoint mission | 1.0 m acceptance, speed <= 1.1 x cruise | AMEND | Waypoints flown as a `trajectory_setpoint` sequence by the player (AUTO is stock); acceptance and speed limit unchanged, cruise = player speed. |
| G5.4 take-off (F-7 ramp, 10 %, 0.3 m dip), land, RTL | INDI from arming; touchdown 0.8 m/s | DROP | Take-off, landing, RTL are stock (zero diff). Stock regression row N5 replaces them. |
| G5.5 offboard o1-o7, offb_vel_step | RMS 0.5/0.3 m, Q25 H_lim, vx 2 m/s | AMEND | Same trajectories sent as `trajectory_setpoint` in INDI mode (not Offboard); all limits incl. Q25 unchanged. |
| G5.6 false maybe_landed | not tested since Q8 b | DROP | Already not tested; landed handling removed with the old modules. |
| G5.7 mode switches | 10 switches P/A/S/H, thrust <= 20 %, attitude <= 5 deg | AMEND | Sequence of 10 edges with INDI: P->I, I->P, P->I, I->H, H->I, I->A, A->I, I->S, S->I, I->P; entry edges at >= 1.5 m/s (Q7 rule applies to entry edges), both limits on every edge, entry and exit. |
| G5.8 rc_loss, link_loss | failsafe entered <= 1 s, excursion <= 1 m | AMEND | Fault injected while in INDI; commander failsafe must leave INDI <= 1 s after its timeout; excursion <= 1 m until exit + 3 s. Owner point 3. |
| G5.8 offboard loss | offboard heartbeat loss | DROP | No offboard; replaced by stale-setpoint row N3. |
| G5.9 kill in flight | motors 0 within one command period | KEEP | Kill from INDI; module must stop publishing. |
| G5.9 re-arm, take-off | INDI states zero, 5 % first second, take-off passes G5.4 | AMEND | States zeroed at exit/disarm (log); re-arm, stock take-off, entry then passes N1. 5 % first-second limit applies to stock (reported). |
| G5.10 SAT part (Q21) | scale 0.30, 3 m climb + 3 m step, no LOC, alt <= 2.0 m | AMEND | Entry at hover first, then the same step under INDI (tests the new allocator priority); validity and limits unchanged. If invalid, covered by G3 C3. |
| G5.10 stabilized full-scale (Q17) | full throttle + roll stick | DROP | No stabilized in INDI. |
| G5.11 EKF reset | xy 1 m, yaw 5 deg in hold | KEEP | In INDI hold (reference captured when the setpoint went stale, Q39); limits unchanged. |

## G6

| row | current test | verdict | amended test / reason |
|---|---|---|---|
| Procedure: wrong x2/x0.5 starts, shipped identification chain | 10 starts, `rate_fit.py` etc. | AMEND | Chain excitation by hover steps flown in INDI via the player and the sim torque injector (INJ removed; UNVERIFIED that `rate_fit.py` needs nothing else). Identified values go to `MC_INDI_*` and `CA_ROTOR*`. |
| "No manual tuning" parameter diff | only physical names changed | AMEND | Allowed names = the new identified list in the docs page; `MC_INDI_ID_OK` is gone. |
| Pass: G2 all loops | from each start | AMEND | Inherits the G2 table. |
| Pass: G3 >= 100 per corner start, 20-run pre-tests | campaign per corner | AMEND | Inherits the G3 table. G3 final verdict NOT PASSED means G6 cannot pass in full (existing orchestrator reading). |
| Pass: G5 all rows | from each start | AMEND | Inherits the G5 table. |
| Item 7 un-identified, 60 corners (Q29) | `MC_INDI_ID_OK 0` (K x0.5, ACT_TC 0.05) | AMEND | Shipped defaults (K 10, ACT_TC 0.05) without any flag; same corners, same item 1/2 pass. |
| Reported only: x500, > 5 kg | hover, steps, margins | KEEP | Quad X only. |
| Failure rule, fixed time budget | non-convergence fails | KEEP | |

## New rows (all G5)

| id | test | threshold reused from |
|---|---|---|
| N1 bumpless entry | 3 seeds, entry from posctl hover and from 3 m/s; collective-thrust step 0.1 s around the edge | <= 10 % of hover and dip <= 0.3 m in 1 s (S131/F-7, G5.4); tilt jump <= 5 deg (G5.7); no LOC |
| N2 entry refused | rpm frozen or lost on one motor, or landed/ground contact, at the switch request | binary: `nav_state` unchanged, 0 module `actuator_motors` samples, event logged; prior mode keeps G5.7 limits |
| N3 stale setpoint hold | stop `trajectory_setpoint` at hover with offset and at 1 m/s; hold reference = position and yaw at the moment the setpoint went stale (Q39) | engaged <= 200 ms + 1 s (G5.8); hold RMS <= 0.3 m (G5.3); tilt <= `MPC_TILTMAX_AIR` + 5 deg (G5.10) |
| N4 exit silence | user switch and failsafe exit from INDI | module publishes 0 samples after the edge; thrust step <= 20 %, tilt <= 5 deg (G5.7) |
| N5 stock regression | `MC_INDI_EN 1`, INDI never entered: take-off to 3 m, RTL from 20 m, land | G5.4 limits: overshoot <= 0.5 m, touchdown <= 0.8 m/s, tilt <= 10 deg, RTL height error <= 1 m |

## Points for the owner

1. G2: without injection the attitude, velocity and position cells cannot be separated; they merge into torque-input and acceleration-input cells. A pass no longer proves each loop alone. The alternative is a test-only injection build outside the PR.
2. G2-STEP roll/pitch now includes the outer acceleration loop; the 450 ms settle may not hold. Not checked.
3. Stale or frozen rpm in flight (orchestrator, from `MODE_DESIGN.md` B after the S277 fix pass): the loops switch at once to
   the actuator-model fallback, and the next arming-check reply (300 ms period on `main`) makes commander leave INDI by its
   failsafe. So the G3 telemetry loss (2 s) and frozen (1 s) draws now end with an exit to the stock stack; proposed pass:
   item 1 (no LOC) through the fault, the exit and 5 s after, under the stock stack. The G2 "model-only" DROP above is
   therefore right for a sustained flight but the fallback still flies 0.3-0.6 s. Whether commander leaves INDI on RC or
   data-link loss (the mode does not require manual control) is stock failsafe behaviour, not checked; G5.8 may fail by
   design: if so, the row records the stock behaviour, not an INDI defect.
4. N3: "hold the position captured at entry" returns to the entry point, possibly far from a moving setpoint; the 1 m excursion limit may not suit this.
5. Dropped take-off, landing, RTL and acro rows now prove "stock unchanged" (N5), not INDI performance. Counts (AMEND/KEEP/DROP, table rows, grouped rows count once): G2 8/3/1; G3 5/8/1; G4 2/5/1; G5 9/2/5 + 5 new; G6 6/2/0.
