# P6 G5.2 and G5.3M re-flown with stock-limited shaped setpoints (S302, D-OWNER-Q43/Q44)

Spec fixed before any flight (DECISIONS.md D-OWNER-Q43): each step/leg is a jerk- and acceleration-limited velocity profile
0 -> V -> 0 (S-curve, constant-jerk segments), same displacement, position = exact integral of the shaped velocity, then hold at the end
point. Horizontal a_max 3.0 m/s^2, jerk 4.0 m/s^3; vertical a_max 4.0 up / 3.0 down, jerk 4.0. Limits unchanged (z os <= 0.3 m, xy os <= 0.5 m,
settle <= 4 s; G5.3M: waypoint <= 1.0 m, vmax <= 5.5 m/s). Flight and scoring as in p6_g5_2_s299 and p6_g5_3m_s300 (nominal plant, GPS delay 110,
speed 4, quad5in, binary /tmp/indi_pr_control/build/px4_sitl_indi 9d52af48d5, not rebuilt, no firmware change). INDI nav_state 23, PID reference = stock OFFBOARD
nav_state 14 with MC_INDI_EN 0. Both modes read the same setpoint file.

## Code and setpoints
- `bench/setpoint_shaping.py` (new, not pinned: no chain_freeze.sha256 exists in the tree) and self-test `bench/tests/test_setpoint_shaping.py`
  (peak |a| <= a_max, |jerk| <= limit, displacement = d within 1 mm, end velocity 0, position = Simpson integral of velocity within 1 mm; passes).
- Setpoints written once (`python3 indi_flight/bench/setpoint_shaping.py indi_flight/results/p6_g5_shaped_s302`), rows every 0.1 s, same fields as before (position offset + velocity):
  - setpoints_g52_shaped.txt  sha256 1e031a40baec0998d2867e5aa47a25875c15f7fb57db11ab433ec08f08dc9d84
  - setpoints_g53m_shaped.txt sha256 c5e8f467ac73cd61f0db2bb50a76651d9babe3bddc3a7f04e4dc740c133887df
- Consequence of "same displacement" (not a value change): the x step of 3 m cannot reach 3 m/s with a 3 m/s^2 / 4 m/s^3 limit (needs 5.25 m), so the shaped peak is 2.08 m/s,
  duration 2.88 s, no cruise (the bisection keeps d = 3 m). z: peak 1.0 m/s, 3.0 s (t 6 to 9 s). G5.3M legs: peak 5.0 m/s, 6.42 s per leg, hold 3 s, window 37.7 s.
  G5.2 step edges t_release = end of the shaped profile (z 9.00 s, x 18.88 s), window 25 s as before.
- `drive_shaped.py`: one driver (flight sequence copied from the two old drivers; only rows from the file); `score_all.sh` -> `scores.txt` (both keys, all 12 runs).
- Raw runs (flight.ulg, logs) are in build/p6_g5_shaped_s302/work_<task>_<mode>_s<seed>/ (untracked), first parallel attempt in build/p6_g5_shaped_s302/attempt1_parallel/.

## Pre-test
INDI g52 and g53m seed 1 flown first. Logged trajectory_setpoint checked against the profile: velocity identical to the function at the same times (e.g. vx 0.296 at 18.5 s,
2.073 at 17.5 s; z peak 1.000; G5.3M peak 5.000, final position 19.98 m), player edge log `edges_logged_as_applied` true on all runs, both scorers run. Set-up valid.

## Commands
    indi_flight/bench/run_wt_control.sh -n s302_<task>_<mode>_s<seed> -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_shaped_s302/drive_shaped.py 4 <task>_<mode>_s<seed> <seed> <g52|g53m> <indi|pid>
    indi_flight/results/p6_g5_shaped_s302/score_all.sh > scores.txt
(g52_check.py / g51_g52_key2.py g52 with --steps steps.json; g53_mission_check.py --waypoints waypoints.json --nav-state N / g53_mission_key2.py --nav-state N.)
12 flights run one at a time, 700 s wall timeouts. Another job's container (px4-indi-kill_*) was running alongside on the host and was not touched.

## G5.2 (key 1 = g52_check.py; key 2 values in scores.txt)
| run | z os [m] | xy os [m] | z settle [s] | xy settle [s] | key 2 z os / xy os | verdict vs limits |
|---|---|---|---|---|---|---|
| INDI s1 | 0.227 | 0.523 | 1.03 | 1.47 | 0.227 / 0.523 | FAIL (xy os) |
| INDI s2 | 0.278 | 0.538 | 1.41 | 1.62 | 0.278 / 0.538 | FAIL (xy os) |
| INDI s3 | 0.262 | 0.618 | 1.20 | 1.78 | 0.262 / 0.618 | FAIL (xy os) |
| PID s1 | 0.255 | 0.630 | 0.84 | 6.00 | 0.255 / 0.630 | FAIL (xy os, xy settle) |
| PID s2 | 0.252 | 0.647 | 0.74 | 3.02 | 0.252 / 0.647 | FAIL (xy os) |
| PID s3 | 0.239 | 0.651 | 0.69 | 2.82 | 0.239 / 0.651 | FAIL (xy os) |
z overshoot passes on all six (INDI 0.227-0.278, PID 0.239-0.255). Compare S299 (step setpoint): INDI z os 0.42-0.50, xy 0.72-0.76; PID z 0.20-0.23, xy 0.58-0.68.
Keys agree: overshoot to 3 digits and all verdicts on 6/6. Settle: key 1 (band max(2 % d, 0.10 m)) and key 2 (plain 2 % band) differ on z: key 2 z settle is INDI 1.43 / 6.00 / 6.00, PID 6.00 / 1.08 / 1.04
(the 6.00 = window cap, i.e. the plain 2 % = 4 cm band is not held for the last 1 s); under key 2 INDI s2, s3 and PID s1 would also fail z settle <= 4 s. xy settle agrees. Row verdict is FAIL under both keys either way.
INDI/PID ratio z overshoot (mean): 0.256 / 0.249 = 1.03 (S299: about 2x).

## G5.3M (key 1 g53_mission_check.py, key 2 g53_mission_key2.py)
| run | worst waypoint [m] key 1 / key 2 | vmax [m/s] (both keys) | verdict |
|---|---|---|---|
| INDI s1 | 0.056 / 0.030 | 5.928 | FAIL (vmax > 5.5) |
| INDI s2 | 0.069 / 0.023 | 5.927 | FAIL |
| INDI s3 | 0.084 / 0.014 | 5.935 | FAIL |
| PID s1 | 0.084 / 0.067 | 6.014 | FAIL |
| PID s2 | 0.069 / 0.040 | 6.031 | FAIL |
| PID s3 | 0.075 / 0.061 | 6.013 | FAIL |
All waypoints reached (<= 0.09 m). Keys agree on verdict and vmax on 6/6 (waypoint numbers differ by definition: key 1 per-leg window, key 2 whole window, as in S301). nav_state 23 / 14 throughout.
vmax over the 5.0 m/s setpoint peak: INDI +0.93 (mean 5.930), PID +1.02 (mean 6.019); INDI/PID overshoot ratio 0.91 (speed ratio 0.985). Limit 5.5 m/s exceeded by 0.4-0.5 m/s on all six
with a setpoint that itself peaks at 5.0 m/s: INDI is not worse than PID here.

## Validity note: first attempt (4 containers in parallel) discarded
The first campaign was flown 4 flights at a time (plus another job on the host). INDI g52 seed 2 (LOC, truth rate 556 Hz in g53m) and seed 3 (nav_state 5 appeared, INVALID; g53m s3 vmax 14.9 m/s, INVALID)
were invalid; the PID runs and INDI seed 1 were valid there. Not investigated (instruction: no cause search). Because those truth rates (540-690 Hz) were below the 800 Hz of S299, the harness was changed to
one flight at a time and all 12 flights were re-flown; the reported tables are only the sequential re-flight (scores of attempt 1 are in build/p6_g5_shaped_s302/scores_attempt1_parallel.txt). Truth rate in the sequential runs is
684-693 Hz in g53m (scorer-reported), still below 800 Hz: not resolved, flagged as unverified; the G5.3M key does not gate on it. The INDI instability under parallel load is an open observation, whether
it is load or timing dependent is unverified.

## Unverified
- Wind in these runs not checked. G5.2 truth rate not checked against 800 Hz (the scorers' validity check passed). The x step peaks at 2.08 m/s, not 3 m/s (displacement preserved as specified).
