# G2.STEP_RP pre-test (S336), INDI mode roll step at rate gain K 7, 8.5, 10

**Status: PRE-TEST. The scorer (`step_score.py`) is not yet second-keyed; one roll step, one seed (1), per K.**

Gate row (MODE_GATE_AMENDMENTS.md l.21): G2-STEP roll/pitch 15 deg, overshoot <= 5 %, 2 % settle <= 450 ms, metric on simulator
ground-truth tilt vs its final value, includes the outer acceleration loop.

## What the driver does (`step_drive.py`, run by `step_fly.sh K AXIS SEED`)
- Copy of `drive_shaped.py`: stock take-off to 10 m (MIS_TAKEOFF_ALT 10), POSCTL hover 20 s, DO_SET_MODE into the INDI mode (nav_state 23),
  parameter overrides from env `TUNE` (here `MC_INDI_K_R=K,MC_INDI_K_P=K`; MC_INDI_W_MAX 2700 and the other fixed params as in drive_shaped).
- Schedule (player `pva` rows, times from the nav_state-23 anchor): 0.5 s sp_hold; 1.0 s hover (position 0, velocity 0, acceleration 0);
  **10.0 s step**: x/y position and velocity NaN, x/y acceleration = g tan 15 deg = 2.6277 m/s2 along body y (roll), z held by position;
  11.5 s release: x/y velocity 0, acceleration 0 (brake); schedule ends 18.5 s, then POSCTL, land.
- Heading: the sim vehicle flies at heading 90 deg (found on the first flight, which stepped the wrong axis and was discarded), so the NED
  acceleration is (-a, 0); the scorer prints the measured heading at t_on (89.95-90.16 deg in the three flights).
- Firmware handling (`/tmp/indi_pr_control/src/modules/mc_indi_control/SetpointHold.cpp isUsable`, `IndiPositionLoop.cpp`): a trajectory_setpoint is
  usable when each axis has any of position/velocity/acceleration finite (x and y alike). With NaN position and velocity the stock PositionControl
  adds no feedback, so the acceleration is the FULL acceleration command (no outer position/velocity loop in x/y), then the INDI acceleration loop.
  Verified in the logs: `indi_control_status.acceleration_setpoint` = (-2.6277, 0), setpoint_hold 0, mode_active 1, nav_state 23, trajectory_setpoint
  position/velocity x,y NaN, acceleration as scheduled, params in the log as intended.

## Commands
```
indi_flight/results/p6_k_resp_s336/step_fly.sh 8.5 roll 1   # also 10 and 7; wraps run_wt_control.sh, TUNE exported, ~40 s wall each
python3 indi_flight/results/p6_k_resp_s336/step_score.py build/p6_k_resp_s336/work/step_roll_K8.5_s1   # also K10, K7 (writes step_score.json there)
python3 indi_flight/results/p6_k_resp_s336/step_score.py --selftest                                   # synthetic 2nd-order check, PASS
```
Binary `/tmp/indi_pr_control/build/px4_sitl_indi/bin/px4` sha256 `be8d4a6bf287190c811efdbcb497dfcec3ee2083020f0376d09fae9ec06d9c04` (checked before the
flights and by step_fly.sh per flight, prefix be8d4a6bf287190c). Flights: `build/p6_k_resp_s336/work/step_roll_K{8.5,10,7}_s1/` (flight.ulg, steps.json,
step_score.json). The first K 8.5 flight (wrong axis) is in `build/p6_k_resp_s336/stale/`.

## Scorer (`step_score.py`)
Imports `bench/g2_step_metrics.py` unchanged for the crossing finder, 2 % settle, overshoot and rise. t_on = first logged trajectory_setpoint sample
whose command angle atan(a/g) moved >= 50 % of 15 deg from its 1 s median (equals the scheduled row time to the sample, t_on - sched = 0.0 ms);
t_next found the same way from t_on + 1 s; window [t_on, t_next - 50 ms) = 1450 ms. Signal = truth Euler roll relative to its median over the
1 s before t_on. Final value = mean over the last 0.4 s of the window. Overshoot = (max - final)/final, settle = time after which |e - final| <= 2 % final
until the window end. Synthetic self-test (4 known 2nd-order responses, zeta 0.5-1.0): overshoot within 0.01 % of the analytic value, settle within the
20 ms setpoint-sample convention of an independent brute-force value.

## Results (roll 15 deg command, truth tilt, hold 1.5 s)
| K | peak tilt deg | final tilt deg (last 0.4 s) | overshoot % | 2 % settle ms | rise 10-90 ms | verdict (<= 5 %, <= 450 ms) |
|---|---|---|---|---|---|---|
| 7   | 21.80 | 20.25 | 7.65 | never in window (NaN) | 473 | FAIL |
| 8.5 | 21.43 | 19.93 | 7.52 | never in window (NaN) | 818 | FAIL |
| 10  | 21.74 | 20.58 | 5.68 | never in window (NaN) | 840 | FAIL |

Rise 10-90 % is measured against the creeping final value, so it is not comparable to the first-crossing times below.

Reported only (not the gate): early-plateau variant, final = mean over [t_on + 0.6, +0.8) s, window [t_on, t_on + 0.8 s).
| K | early final deg | early peak deg | early overshoot % | early settle ms |
|---|---|---|---|---|
| 7   | 18.27 | 18.31 | 0.22 | 547 |
| 8.5 | 17.45 | 17.54 | 0.50 | 526 |
| 10  | 17.48 | 17.71 | 1.34 | 520 |

Truth tilt (deg) at t_on + 100/200/300/400/500/600/800/1000/1200/1400 ms:
K 7: 0.6 5.5 11.0 15.0 17.2 18.1 18.1 18.5 19.7 21.3; K 8.5: 1.2 6.8 12.2 15.6 17.3 17.8 17.9 18.6 19.9 21.5; K 10: 1.4 7.2 12.4 15.5 16.8 17.1 17.5 18.7 20.1 21.3.

## Doubts about the scenario (read before using the numbers)
1. The tilt for a 2.63 m/s2 acceleration is not 15 deg: it plateaus near 17-18 deg by ~0.6 s and then keeps creeping to ~21.5 deg by 1.4 s while the
   measured speed gain is ~2.4 m/s2 (vx 0.74 to 2.93 m/s over 0.5-1.4 s). Likely the plant has speed-dependent drag and the outer acceleration loop
   integrates the shortfall (not confirmed; the loop internals were not inspected). The tilt is therefore not settled in a 1.5 s hold and the gate's
   "final value" is ambiguous: the last-0.4 s definition scores the creep as overshoot and makes the 2 % settle undefined (NaN).
2. Under the early-plateau variant overshoot is <= 1.3 % but the 2 % settle is 520-547 ms, i.e. the 450 ms limit is missed at all three K, with little
   dependence on K (tilt at 400 ms 15.0-15.6 deg for all K, set mostly by the acceleration loop and the 15 deg command-to-tilt slope, not by the rate gain K).
3. No acceleration shaping or drag compensation was added; heading 90 deg was hard-wired through HEADING_DEG (default 90) and only checked afterwards.
4. One seed per K, roll only, pitch not flown, scorer not second-keyed, no PID reference. Ground-truth tilt is the Euler roll (pitch stayed within 0.6 deg).
