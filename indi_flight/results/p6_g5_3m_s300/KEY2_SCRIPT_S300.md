# G5.3 waypoint mission, second key (S300)

Script: `indi_flight/bench/g53_mission_key2.py [--nav-state N] RUN_DIR...` (default N = 23, exit 0).
Self-test: `python3 indi_flight/bench/tests/test_g53_mission_key2.py` (plain asserts, also pytest-compatible).
Written from the test text (GATES.md 459-461, MODE_GATE_AMENDMENTS.md line 65) only; key 1
(`g53_mission_check.py`) and the S300 run results were not opened. `g53_hold_key2.py` was read for log access only.

## What it computes
Inputs per run dir: `flight.ulg`, `waypoints.json` ({"waypoints": [[x,y,z],...] NED m, "legs": [{t_start_us, t_end_us}],
"cruise_m_s"}; the assumed layout, no real file seen yet, so unverified against the driver).
Truth = `vehicle_local_position_groundtruth` (multi_id 0), time = `timestamp_sample` if > 0 else `timestamp`
(as in g53_hold_key2.py), x/y for position, vx/vy for velocity. nav_state = `vehicle_status`.
- Waypoint reached: min over truth samples of the horizontal distance sqrt(dx^2+dy^2) to that waypoint; worst = max over waypoints; need <= 1.0 m.
- Speed: max of sqrt(vx^2+vy^2) (truth velocity fields) over truth samples inside any leg; need <= 1.1 x cruise_m_s.
- Validity (else INVALID with reason): nav_state == N at every instant of every leg; truth rate >= 50 Hz; at least one truth sample in the legs.
- PASS iff valid and both limits hold (both inclusive, <=); FAIL if valid and either fails.

## Choices where the text is open
- "Over the legs" for speed: samples with t_start <= t <= t_end of any leg, inclusive; samples between legs or outside the mission are ignored.
- Waypoint distance window: the whole mission span, first leg t_start to last leg t_end (not only the leg that targets the waypoint, because the text says "min truth horizontal distance to it" without a leg binding; this is the more permissive reading, it lets a pass-through on another leg count). Samples before the first leg or after the last leg are not used.
- nav_state over a leg: the last vehicle_status value at or before t_start, plus every value published in (t_start, t_end], must all equal N. Gaps between legs are not checked.
- Speed from the truth velocity fields, not differentiated positions.
- Truth rate = 1 / mean sample interval between consecutive samples inside the same leg (so a dropout lowers it; exactly 50.0 Hz, as in the 20 ms logs seen in results/, is valid; a 1e-6 Hz tolerance for float). Sample count / duration was rejected: it gave about 49.9 Hz on exact 50 Hz data depending on endpoints.
- A run dir that cannot be read (missing file or topic) prints INVALID with the exception; it does not abort the other runs.

## Self-test (11 cases, all pass)
Synthetic path through 4 waypoints, 4 legs, 5 m/s cruise, 100 Hz truth:
pass (worst wp < 0.05 m, vmax 5.000); last waypoint missed at 1.19 m -> FAIL; missed at 0.9 m -> PASS; speed 1.15 x -> FAIL;
speed 1.05 x -> PASS; speed spike outside the legs ignored -> PASS; nav_state change to 4 inside leg 3 -> INVALID;
nav_state 23 only after leg 0 starts -> INVALID; 40 Hz truth -> INVALID; exactly 50 Hz -> PASS; 60 Hz -> PASS.
The ulg reader path was exercised only on an unrelated old log (`results/pretest_runner_s9/flight.ulg`, fake leg window): it
read both topics and reported INVALID (nav_state != 23, and != 4) with truth rate 50.0 Hz, as it should.

## Break-check (each mutation applied alone, then the script restored byte-identical)
- ACCEPT_M 1.0 -> 1.3: `test_waypoint_missed_1p2` fails.
- SPEED_FACTOR 1.1 -> 1.2: `test_speed_1p15` fails.
- MIN_RATE_HZ 50 -> 30: `test_low_truth_rate_invalid` fails.
Restored; 11/11 pass again. (A stale .pyc hid the mutation on a first attempt, rerun with PYTHONDONTWRITEBYTECODE=1.)

## Run results
`indi_flight/results/p6_g5_3m_s300/s1/flight.ulg` does not exist yet (the directory held no run dirs when this was written), so no run was scored.

## S301 input layout fix
Only the input parsing of `g53_mission_key2.py` changed (new `parse_waypoints`); metric logic untouched. It now reads the
driver's `waypoints.json`: `waypoints_ne_m` ([n,e] m), `legs[{wp,start_s,end_s}]`, `cruise_mps`. Leg times are seconds in the
ULog timestamp base (checked: s1 `anchor_s` 63.11125 equals the ULog time at which vehicle_status.nav_state became 23), converted
to us by `round(s*1e6)`. Self-test gained `test_parse_real_layout` (12 cases, all pass). Waypoints are 2-D, so the z part is gone.
