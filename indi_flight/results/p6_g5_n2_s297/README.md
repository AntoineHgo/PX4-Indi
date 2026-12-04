# P6.G5 N2 entry refused, 3 cases x 3 seeds (S297)
Row N2 (MODE_GATE_AMENDMENTS.md line 96): INDI mode requested with (F) rpm frozen on motor 0, (L) rpm lost on motor 0, (G) landed (armed, on the ground). Pass is binary: nav_state never INDI, 0 module actuator_motors samples, refusal event logged; prior mode keeps G5.7 limits (thrust step <= 20 %, tilt change <= 5 deg). 9 flights, all PASS. Binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt, worktree untouched), airframe quad5in, speed 4, nominal plant (GPS delay 110), seed = Gazebo seed. No other container at any start (docker ps = 0).

## Setup
`drive.py` (from p6_g5_n3_s297/drive.py): arm, then
- F / L: take-off 3 m, POSCTL 10 s, `px4-param set SIM_GZ_ERPM_FRZ 1` (F, held value, fresh timestamp, no error count) or `SIM_GZ_ERPM_LOSS 1` (L, every frame of motor 0 fails) at runtime (the G3 injectors, SIM_GZ_ESC_FB 2), 2.4 s of square-wave pitch and climb-rate sticks (0.6 s half period, so the motor commands vary), 4.0 s centred, then the request while the fault is still on. The fault is cleared and the vehicle returns to POSCTL and lands.
- G: armed on the ground for 8 s (prior mode Hold, nav 4), request, disarm. Land detector landed = ground_contact = 1 at the request. Disarmed-on-ground was not flown (armed was taken as the module requirement: the readiness check says Landed whenever landed or ground_contact).
- Request: MAVLink DO_SET_MODE (base 1, main 4, sub 11 = External 1, nav 23), sent with MAVLink source component 190 (driver sets `mav.srcComponent = 190` for that one message). Without it commander logs no refusal (Commander.cpp: printRejectMode only for from_external && source_component 190), see the INVALID rows. vehicle_command in every log: from_external 1, component 190, ack TEMPORARILY_REJECTED. `t_req` = sim.t at the send, written to `<case>_s<n>/t_req.txt`, passed as --t-req (the log clock matched: refusal event 8-15 ms after t_req).
- Fault active at the request: the module's own arming-check event mc_indi_control_not_ready, reason 3 (rotor speed missing) appears 0.5-0.9 s after the fault is on (so it detected the fault, frozen or lost), before the request; G: reason 4 (landed) from 34 s.

## Results
| run | nav_state unchanged | module motors samples | refusal event (ms after t_req) | not_ready reason (log s) | thrust step % hover / tilt change deg | verdict |
|---|---|---|---|---|---|---|
| F seed 1 | yes (posctl 2) | 0 | yes (8) | 3 (52.12) | 0.002 / 0.43 | PASS |
| F seed 2 | yes | 0 | yes (8) | 3 (52.56) | 0.008 / 0.24 | PASS |
| F seed 3 | yes | 0 | yes (3) | 3 (52.70) | 0.012 / 0.58 | PASS |
| L seed 1 | yes | 0 | yes (8) | 3 (52.10) | 0.048 / 0.07 | PASS |
| L seed 2 | yes | 0 | yes (8) | 3 (52.50) | 0.035 / 0.27 | PASS |
| L seed 3 | yes | 0 | yes (6) | 3 (51.75) | 0.007 / 0.28 | PASS |
| G seed 1 | yes (hold 4) | 0 | yes (11) | 4 (34.45) | 0.0 / 0.03 | PASS |
| G seed 2 | yes | 0 | yes (10) | 4 (34.21) | 0.0 / 0.03 | PASS |
| G seed 3 | yes | 0 | yes (4) | 4 (34.50) | 0.0 / 0.03 | PASS |
Score files: score_<F|L|G>_seed<n>.txt (n2_refused_check.py has no json/md output, this is its stdout). Checks a-e all True in each. G: the hover for the thrust step is not measurable on the ground, so the scorer compares against MPC_THR_HOVER (step 0.0). n_status_after is None (no indi_control_status sample after the request: the module never became active).

## INVALID attempts (kept, F seed 1 harness iterations, scores score_F_s1_<tag>.txt, raw dirs F_s1_<tag>)
| tag | what | result | cause |
|---|---|---|---|
| calm | fault on in calm POSCTL hover, no stick motion | FAIL a,b,c | The frozen detector (MeasuredRotor kFrozenCommandVariation 0.02 command range within MC_INDI_FRZ_T 0.5 s) never saw a command range in a quiet hover (range 0.003-0.009), so the module reported ready, the mode was entered (nav 23), then 1.4 s later the fault was detected and failsafe RTL fired. Harness: the fault must be injected with motor commands varying. See findings. |
| wig500 | pitch stick +-500, 4 s, 0.3 s centre, no component 190 | FAIL a,b,c,e | Command range still below 0.02 (0.003-0.009), frozen not detected, INDI entered (nav 23), left 1.4 s later by failsafe RTL (tilt change 7 deg from the entry). Same cause as calm. |
| c1 | pitch +-900 plus climb-rate +-300, 4 s, 0.3 s centre, no component 190 | FAIL c,e | Frozen detected 0.5 s into the wiggle, request refused (ack TEMPORARILY_REJECTED, nav unchanged, 0 module output) but no refusal event (component 190 missing) and tilt change 20 deg from my own sticks (vehicle still moving). Fixed by component 190, 2.4 s wiggle and 4 s centre. |
INVALID for N2 scoring (harness iterations, not counted); F seed 1 final is the 4th flight of that seed.

## Findings
- N2 passes in all three cases, 3 seeds each, once the fault is injected under varying commands and the request carries component 190.
- Frozen-rpm entry refusal depends on motor command variation: in a perfectly calm hover (command range < 0.02) a frozen motor is not detected, and entry is accepted until the command varies. In the calm run INDI was entered with one motor's rpm frozen and the module left it 1.4 s later via not-ready (failsafe RTL, no crash, vehicle landed). This is the documented detector design (kFrozenCommandVariation), but it is a gap against "refuse entry while rpm frozen": N2 as written passes only with a moving vehicle. Owner decision if a calm-hover refusal is required.
- The refusal path is the real one: the module arming check reports not ready, commander denies the DO_SET_MODE (TEMPORARILY_REJECTED), logs commander_modeswitch_not_avail and the mavlink message, with component 190 only.
- Not verified: indi_control_status is only logged while the mode is active, so the frozen/stale masks at the request are not in the logs (the reason-3 event does not distinguish frozen from lost, nor motor index). Frozen vs lost telemetry was verified in the esc_status instance 0 rpm (motor 0: one unique value in the frozen window) only for F seed 1 of the final driver, not for every run. Disarmed-on-ground not flown. The run with sticks (wiggle) is not hover: prior-mode thrust/tilt limits were met after the 4 s centre.

## Reproduce
    indi_flight/bench/run_wt_control.sh -n s297_n2<C><N> -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_n2_s297/drive.py 4 <C>_s<N> <N> <C>      # C in F,L,G; N in 1,2,3
    python3 indi_flight/bench/n2_refused_check.py $(ls -S <C>_s<N>/rootfs/fs/log/*/*.ulg | head -1) --t-req $(cat <C>_s<N>/t_req.txt) > score_<C>_seed<N>.txt
