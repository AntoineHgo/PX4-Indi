# Retest plan for INDI as its own flight mode (P5, for the owner to choose)

Basis: `MODE_GATE_AMENDMENTS.md` (accepted Q39, D-OWNER-Q39), `GATES.md` row texts, F-9 (reuse runner, scenarios,
scorers; new tooling only when a row cannot run without it). No threshold is lowered. Nothing below is flown yet;
all costs are estimates from past runs (speed 4, about 45 s wall per 100 s G3 run, `JOURNAL.md` l.1835; G2 cell about
1 min wall, `LESSONS_PROPOSED.md` S165; FREEZE-10 re-fly of G2+G3 pre-test+G4+G5 took S193 to S198, about 5 sessions
of up to $6).

## 1. Pre-test (always)

First SITL run of `mc_indi_control` on `px4_sitl_indi`, airframe quad5in, 1 flight, speed 1, then the same at speed 4.
Stock take-off to 3 m, Position mode hover 20 s, switch to INDI, hold 25 s on a constant `trajectory_setpoint`, switch
back to Position, hover 10 s, land (stock). Check on the log:
- `nav_state` shows the entry and exit edges, and `indi_control_status` exists only between them;
- `actuator_motors` has module samples only between the edges (0 after exit);
- thrust step at both edges <= 20 %, tilt jump <= 5 deg, height dip <= 0.3 m (the N1/N4 limits, read by eye here);
- no allocator refusal event, rpm telemetry present (esc_status rate and frozen-rpm count), no loop-rate holes (`hole_report.py`);
- hold RMS and any oscillation line (`osc_detector.py`) in INDI hover.
A failure here is a code bug and stops the plan before any option is chosen.

## 2. Rows to fly

Code key: AL allocator, RL rate loop, PL position/accel loop, EN mode entry/exit, N3 stale-setpoint hold, ST stock (zero diff).
"Seeds" = flights per row. Scorer names are in `indi_flight/bench/`.

| row | tests | code | scorer | flights x seeds |
|---|---|---|---|---|
| G2 rate roll/pitch/yaw (merged torque-input cell) | GM 6 dB, PM 45 deg, sim torque disturbance | AL, RL | reuse `g2_rate_model_s165.py`, `margins_est.py`; d now from the sim wrench (`disturbance.py torque_steps`), c from `indi_control_status` | 3 axes x 3 = 9 |
| G2 accel-input cells z, xy | same thresholds, sim force disturbance | AL, RL, PL | reuse `g2_key2_outer_s164.py`; NEW scorer needed: c = commanded acceleration from the new status topic (old `pinj_csv.py` read the removed break point) | 3 axes x 6 = 18 |
| G2 KEEP rows (cross-check, plateau GM, 267 Hz, hole reporter) | as written | RL | reuse `g2_plateau_gm_s164.py`, `hole_report.py` | about 6 re-scores, 0-6 flights |
| G2-STEP roll/pitch 15 deg, yaw 45 deg | overshoot <= 5 %, settle 450/1350 ms | AL, RL, PL | reuse `g2_step_metrics.py`; step is now an acceleration setpoint: small adapter, not a new scorer | 3 x 3 = 9 |
| G2-STEP torque peak (reported) | vs S61 | AL | reuse | 3 |
| G3 pre-test 20 runs | each injector at extreme + 5 sampled | all | reuse `g3_sample.py pretest`, `g3_run.py`, `g3_checks.py` + `_key2` (flight timeline changes: entry, event hover) | 20 |
| G3 campaign rows (factor table, corners, items 1-6, PID 60) | LOC, oscillation, steady, tracking, recovery | all, EN | reuse all; item 3 loses attitude part, items 5 reference position only, item 6 dropped | option dependent, section 3 |
| G3 telemetry loss 2 s / frozen 1 s | no LOC through fault, exit, 5 s after under stock | AL, EN | reuse `g3_checks.py`; fault and commander-exit window is NEW logic: small extension | in G3 runs |
| G4 hover 60 s, cruise lemniscate, 3 profiles | R20, R4, C20, C4, clip, chatter, PID guard | AL, RL | reuse `g4_metrics.py`, `g4_chatter_skip_key*.py`, `g4_guard_q20_key*.py` on `actuator_motors`; skip window at the entry edge only | 3x2x3 = 18 (+18 stock refs if scenario changed) |
| G5 stack validity | MC_INDI_EN 1, nav_state = INDI, status exists | EN | NEW check (about 20 lines in `g5_rows_check.py`): old rule tested removed modules | every G5 flight |
| G5.2 velocity steps, G5.3 hold in wind + mission, G5.5 o1-o7 + vel step | settle, RMS, H_lim | PL | reuse `g52_check.py`, `g53_hold_check.py`, `g53_mission_check.py`, `g55_check.py`, `offb_vel_check.py`; player sends `trajectory_setpoint` | 2+1+1+8 rows x 3 = 36 |
| G5.7 mode switches | 10 edges incl. INDI, <= 20 %, <= 5 deg | EN | reuse `g57_check.py`; sequence P-I-P-I-H-I-A-I-S-I-P is new input only | 3 |
| G5.8 rc/link loss (hover, 3 m/s) | exit <= 1 s, excursion <= 1 m | EN, PL | reuse `g58_moving_check.py`; commander-exit timing is a read of nav_state (small) | 3 events x 3 x 2 = 18 |
| G5.9 kill, re-arm | motors 0, states zero | EN | reuse `g5_rows_check.py`; re-arm then entry via N1 | 3 + 3 |
| G5.10 SAT part | scale 0.30, 3 m step, alt <= 2.0 m | AL | reuse `g510_check.py`, `g510_score_motors.py` | 3 |
| G5.11 EKF reset | xy 1 m, yaw 5 deg in hold | PL, N3 | reuse `g511_check.py` | 3 |
| N1 bumpless entry | from hover and from 3 m/s | EN | NEW scorer (small): thrust step, tilt jump, dip around the entry edge; reuses `g57_check.py` windowing | 2 x 3 = 6 |
| N2 entry refused | rpm frozen/lost, on ground | EN | NEW check: nav_state unchanged, 0 module samples, event logged (binary) | 3 cases x 1-3 = 3-9 |
| N3 stale setpoint hold | hover offset and 1 m/s | N3, PL | NEW scorer (small): reference = position and yaw at stale instant (Q39); reuses `g58_moving_check.py` limits | 2 x 3 = 6 |
| N4 exit silence | user switch and failsafe exit | EN | NEW check: 0 module samples after edge, step <= 20 %, tilt <= 5 deg | 2 x 3 = 6 |
| N5 stock regression | take-off, RTL 20 m, land with MC_INDI_EN 1 | ST | reuse `g54_key2.py`, `g54_land_key2.py` | 3 x 3 = 9 |
| G6 (identification 10 starts, item 7 60 corners, G2/G5/G3 from 2 corner starts) | as amended | all | reuse `rate_fit.py`, `ident_*.py`, `g7_defaults_diff.py`; second key per `second_key_*` | about 590 flights, see below |

New scorers or checks: G2 acceleration-input cell, G5 stack validity, N1, N2, N3, N4 (all small, built on existing
windowing code); two small extensions (G2-STEP acceleration step, G3 fault-and-exit window).

## 3. Options

Common block "A-core" (pre-test, G2, G3 pre-test, G4, G5, N1-N5): about 205 flights, about 9 sim hours, about 4 h wall at
speed 4, 5 to 7 sessions (2 to build and two-key the new scorers, 1 to queue and fly, 2 to score both keys and write verdicts).
G6 is not in A-core: G6 passes only if G3 passes (existing reading), so flying it before a G3 pass wastes about 590 flights
(10 starts x ~8 ident flights, 60 item-7 runs, 8 x 20-run pre-test sets, G2 + G5 from 2 corner starts) = about 10 h
wall, 4 sessions. It is added to B or C only if their G3 passes.

| option | content | flights | sim hours | wall h | sessions | $ (about $5/session) |
|---|---|---|---|---|---|---|
| A | A-core; verdicts for G2, G4, G5, N1-N5; G3 and G6 stay NOT PASSED as history | 205 | 9 | 4 | 5-7 | 25-35 |
| B | A + new milder G3: 150 runs (6 mild corners x 5 + 120 LHS), wind steady 0-3 m/s, gust peak <= 6 m/s, no saturation corner, no weak motor together with sag, all else as the table (G1 error Q22, delay, telemetry faults, vibration, GNSS); items 1-6 unchanged; PID on 60 same seeds from stock | 205 + 150 + 60 = 415 | 9 + 5.2 + 2.1 = 16 | 4 + 2.2 + 0.8 = 7 | 9-11 | 45-55 |
| C | A + the full 300-run G3 table (corner-first, Q29 halt rule) + PID 60 + about 20 speed-1 re-flies | 205 + 300 + 60 + 20 = 585 | 9 + 10.4 + 2.1 + 0.7 = 22 | 4 + 4.2 + 0.8 + 0.7 = 10 | 10-14 | 50-70 |
| + G6 (B or C only, if G3 passes) | as above | +590 | +14 | +10 | +4 | +20 |

Owner answer Q40 (2026-12-04, D-OWNER-Q40): option B, with steady wind 0-10 m/s and gust peak <= 15 m/s in place of
0-3 m/s and <= 6 m/s; all else in B unchanged. The PID reference flies the 10 m/s + 15 m/s corner once before the
corner enters the G3 set (O-13): results/g3_wind_corner_pid_s293/. G6 stays out (B row: added only if G3 passes).

Sizing notes. B: 0 failures in 150 draws bounds the failure rate in the normal envelope below 2 % at 95 % (rule of three);
300 draws for the original 1 % claim cost +2 h wall, +1 session. B changes the G3 sampling box, so the owner must accept
that its claim covers the normal envelope only; the old box stays recorded as "not re-flown". C repeats the box that
halted twice (draw 264 saturation + weak motor; draw 3 INDI-only 2 Hz); with the halt rule an early failure is cheap, a
pass is the full cost. Session counts are estimates; none of the per-session costs were measured for the new mode.

Recommendation: B. (1) A alone gives no robustness verdict for a mode never flown, and the owner asked for one.
(2) B answers "is it safe in the normal envelope" with a clear verdict at about 70 % of C's cost and avoids stacked
extremes that failed in two campaigns on the old architecture. (3) C stays open: if B passes, C can be queued later
without redoing A.

## 4. Simulator injectors needed (input to the pr/indi-sim prune)

All options need the same set, because A-core already uses them (G3 pre-test flies each at its extreme, G4 needs the
noise and vibration lines, G5.10 needs thrust scaling). Option choice changes run counts, not injectors.
Needed in A, B and C: `SIM_GZ_DLY_ACT`, `SIM_GZ_DLY_IMU`, `SIM_GZ_GPS_DLY` (pre-test and G3 draws), `SIM_GZ_THR_SC` (G5.10
SAT, sag, weak-motor uniform case), `SIM_GZ_IMU_NSC` and `SIM_GZ_VIB_ACC/_GYR/_RPM/_NB` (G4 profiles, G3 vibration),
`SIM_GZ_SEED` (all), `SIM_GZ_ERPM_DRP/_LAT/_LOSS/_FRZ` and `SIM_GZ_ESC_FB`, `SIM_GZ_ERPM_POL` (rpm telemetry, N2, G3 faults),
per-motor `SIM_GZ_EC_MIN/_MAX` (weak motor, exists on main), the unthrottled `parameter_update` change (multi-motor
faults in one step), SimGroundTruth, `sim_scenario_player` (without `att`), the rpm unit fix (commit fc6d2743862).
Wrench disturbance (gust, force and torque steps for G2, G5.3) needs no PR code: `ApplyLinkWrench` is already in main's
`server.config`; `disturbance.py` is bench side.
Option B alone could drop nothing; if the owner picks A without its G3 pre-test, `SIM_GZ_GPS_DLY`, `SIM_GZ_DLY_*` and
`SIM_GZ_ERPM_DRP/_LAT` become droppable (none of G2, G4, G5, N1-N5 use them; N2 uses LOSS/FRZ).
Not verified: whether the baro fix (45e0215159e) is needed by any row (hover altitude rows read truth, G5 estimate-based
rows may); `SIM_GZ_ERPM_POL` use by the quad5in airframe on this branch; that `SIM_GZ_THR_SC` alone covers G5.10 SAT
(the runner also sets per-motor `SIM_GZ_EC_*`).
