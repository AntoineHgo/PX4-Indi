# Rows PASSED on freeze 8bd32ce9 vs new freeze ba446c3a (re-fly rule, directive 2026-12-12 item 3)

Diff 8bd32ce9b5..ba446c3aa1: 19 files, +1250 -34 (src/modules/mc_indi_control, src/lib/indi_rate_control). Fixes and trigger conditions (from hunks):
- F5/F5b: xy velocity error integral added to the acceleration demand in IndiPositionLoop; held when tilt/thrust limited, allocator saturated, landed. Active in every flight where the position loop runs with nonzero xy velocity error. Clamp 2 m/s^2.
- F2: entry refused when tilt > 20 deg or rate > 1 rad/s while mode inactive, estimates unusable, or mode selected but not running 100 ms. Triggers only at entry. Applies to every flight at mode entry.
- F1/M1: rpm-lost motor modelled; gain/offset (resetGain, retainLearned) kept over a short stock exit; setActuatorBlend. Triggers only on stale/frozen/implausible rpm or a mode exit/re-entry. Allocator default reset equals old (gain 1).
- Unverified: which control path (position loop active or not) each G2/G4 cell flies. Not confirmed from the G2/G4 drivers. Conservatively assumed position loop active unless stated.

| row | mode / path | fixes on path | (1) argument | (2) logs | verdict |
|---|---|---|---|---|---|
| G5.2 | position/offboard hold step, position mode | F5 (xy vel integral), F2 entry | no: F5 on path | n/a | RE-FLY (3) |
| G5.3M | position mode | F5, F2 | no | n/a | RE-FLY (3) |
| G5.3H | position mode | F5, F2 | no | n/a | RE-FLY (3) |
| G5.5 o1-o7 | m_offboard, position loop | F5, F2 | no | n/a | RE-FLY (24) |
| G2.ATT / G2.ACCEL xy | accel-input injection, hover hold (position loop presumed active, UNVERIFIED) | F5 if hold active | no | n/a | RE-FLY (7: x s1-3, x amp2, y s1-3) |
| G2.ACCEL z (P9.4 PASSED) | accel injection z, hover hold (presumed) | F5 xy integral if hold active | weak (z path unchanged, but xy loop coupled via tilt) | z logs: integral state | RE-FLY (4), skip only if driver shown to bypass position loop |
| G4.PROFILES / G4.CHATTER | hover + cruise, noise profiles; cruise is position/velocity tracking | F5 (changes command, chatter) | no | n/a | RE-FLY (18) |
| G2.RATE | torque injection into rate loop; xy hold presumed absent (UNVERIFIED) | F2 entry only; F1/M1 only on rpm loss/re-entry; F5 only if position loop active | possible: rate-loop cells, F1/M1 guarded, F5 off if mode is not position | all 15 logs: no exit/re-entry, no stale rpm, entry tilt<20 deg rate<1 rad/s; confirm mode in driver | CANDIDATE-SKIP (needs 2+3; one spot cell) |
| G2.STEP_YAW | yaw step, attitude-level; same caveat | F2 entry, F5 if position hold | possible only if position loop shown inactive | 3 logs as above | CANDIDATE-SKIP (needs 2+3) |
| G2.STEP_RP | already NOT PASSED (shaped, A-75) | n/a | n/a | n/a | not a skip question, re-fly with the rest if wanted |

## Flight estimate (seeds/cells from VERDICTS.md, p85_g2/g4/g5 file counts)
RE-FLY set: G5.2 3 + G5.3M 3 + G5.3H 3 + G5.5 24 + G2.ACCEL xy 7 + z 4 + G4 18 = 62 flights; about 62-186 min (1-3 min each), 1-3 h.
CANDIDATE-SKIP: G2.RATE 15 + STEP_YAW 3 = 18 flights if re-flown; spot cells 1-2 instead. Worst case all re-flown: 80 flights, 80-240 min.
Not counted: G2.STEP_RP (6 + 6 shaped).
Assumption to verify: flights per row = scored cells (one ulg per cell; G2.RATE 267 Hz is a re-score of 400/800 cells, 15 flights).

## Driver check (S444)
Module branch (worktree /tmp/indi_pr_control_f5): every setpoint reaching mc_indi_control in nav_state 23 goes through IndiPositionLoop (IndiPositionLoop.cpp:185-203 position_control.update, demand += xy velocity integral); integral accumulates unless tilt/thrust/allocator limited or landed (IndiPositionLoop.cpp:236-247). A held position setpoint still gives a nonzero xy velocity error (noise, wind, disturbance), so F5 is active in any hold.

| row | setpoint type in scored window | F5 integral active? | evidence | consequence |
|---|---|---|---|---|
| G2.RATE | trajectory_setpoint held at entry position (`sp_hold` after anchor nav_state=23), torque multisine injected at the plant; position loop runs | yes (small xy velocity error in hold) | indi_flight/results/p6_g2_rate_s329/drive.py:31-33; run.json "mode": "INDI nav_state 23" | RE-FLY (skip only via arguments (1)/(2), not by path) |
| G2.STEP_YAW | trajectory_setpoint `sp 0 0 -9.9 yaw`, vel/acc NaN, position held 0.03 m xy, yaw step 91->136 deg | yes (position hold; velocity setpoint from position P) | indi_flight/results/p6_g2_step_yaw_s343/README.md:15,18,22 | RE-FLY |
| G2.ATT / G2.ACCEL xy | constant trajectory_setpoint (position/vel/acc median), acceleration injected on indi_control_status.acceleration_setpoint, position loop is the measured loop | yes (the position/velocity loop IS the loop under test; integral changes F) | indi_flight/bench/g2_accel_cell.py:6,49,155-175 | RE-FLY |
| G2.ACCEL z | same driver/hold as xy, z axis scored; xy integral coupled via tilt | yes (active, z path itself unchanged) | indi_flight/bench/g2_accel_cell.py:155-175 | RE-FLY (4), as listed |
| G4.PROFILES / CHATTER | scenarios hover_long (position hold) and traj_lemniscate (position/velocity track) via run_scenario.py in INDI mode | yes (cruise tracking has large xy velocity error) | indi_flight/bench/gate_g4.sh:18,22-24 | RE-FLY (18) |

Result: the position loop runs in all rows; no G2/G4 row bypasses it. G2.RATE and G2.STEP_YAW are not skippable on path grounds; they stay candidate skips only through the (1) argument/(2) logs rule (integral near 0 in a quiet hover, check logged velocity error and clamp state).
Not verified: G2.ACCEL/G4 `nav_state` was not read from a log here (driver text and scorer only); the G2.RATE/G2.ATT flights were not opened.
