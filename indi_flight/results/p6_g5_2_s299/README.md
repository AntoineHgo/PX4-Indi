# P6 G5.2 velocity steps in INDI mode (S299): pre-test flown, gate scoring NOT done (scorers cannot score this input)

Row G5.2 + "Stack and validity" in design/pr_review/MODE_GATE_AMENDMENTS.md (lines 61, 63). Limits from GATES.md unchanged.

# P6 G5.2 steps in INDI mode (S299): flown and scored, 3 seeds, FAIL on z overshoot and x overshoot

Row G5.2 + "Stack and validity" in design/pr_review/MODE_GATE_AMENDMENTS.md. Limits from GATES.md unchanged (z overshoot <= 0.3 m, xy <= 0.5 m, 2 % settle <= 4 s, z band max(2 % d, 0.10 m) in key 1), against sim ground truth. Test as in D-G52-SP (DECISIONS.md): velocity plus matching position ramp during each step, hold at the ramp end; d = 2 m z (1 m/s, 2 s), 3 m x (3 m/s, 1 s).

## Result (key 1 = bench/g52_check.py, key 2 = bench/g51_g52_key2.py, both with --steps; both runs validity-checked: nav_state 23 only, truth 800 Hz, d_measured >= 1 m z / 2 m x, no LOC)
| run | valid | z os [m] | xy os [m] | z settle [s] | xy settle [s] | key 1 vs key 2 | verdict |
|---|---|---|---|---|---|---|---|
| INDI seed 1 | yes | 0.436 | 0.717 | 2.30 | 5.81 | agree (os, x settle identical; z settle k2 3.02, plain 2 % band) | FAIL (z os, xy os, xy settle) |
| INDI seed 2 | yes | 0.503 | 0.725 | 2.41 | 2.45 | agree (z settle k2 2.95) | FAIL (z os, xy os) |
| INDI seed 3 | yes | 0.415 | 0.755 | 2.05 | 2.53 | agree (z settle k2 2.39) | FAIL (z os, xy os) |
| PID ref seed 1 | yes | 0.227 | 0.580 | 0.98 | 6.00 | agree | FAIL (xy os, xy settle) |
| PID ref seed 2 | yes | 0.200 | 0.683 | 0.97 | 3.79 | agree | FAIL (xy os) |
| PID ref seed 3 | yes | 0.233 | 0.593 | 1.08 | 3.70 | agree | FAIL (xy os) |

G5.2 as written: FAIL on all three INDI seeds. Limits not weakened. The PID reference (stock position/velocity controller, flown through the same setpoints) passes z (os 0.20-0.23 m) but also exceeds the xy overshoot limit (0.58-0.68 m) on all three seeds, so the xy overshoot is not INDI-specific under this test; the INDI z overshoot (0.42-0.50 m) is roughly twice the PID one. Note the PID reference is stock OFFBOARD with MC_INDI_EN 0 (nav_state 14), not stock Position mode: Position mode has no setpoint input (see drive_pid.py). Travel at the ramp end: INDI x 1.9 m of 3 m (PID 1.46 m), so overshoot is reached after the setpoint ramp has ended.
Key 2 z settle uses the plain 2 % band (no 0.10 m floor); key 1 uses the Q10 B band. The difference does not change a verdict (both <= 4 s).

## Scorer change (bench/, no firmware change)
Both scorers take an optional step-edge file `--steps steps.json` ({mode, nav_state, window, z/x: t_on, t_release, d_cmd, dir} in ULog sim time). It replaces sticks.csv / run.json; d and direction are the commanded ones (final = start + d_cmd * dir), measured d only feeds validity; nav_state must be only the file's value (key 2 gains this check only in steps mode). Without it both are unchanged (self-tests unchanged and passing). New synthetic self-test per script (test_steps_json_indi in tests/test_g52_check.py, test_steps_json_row_g52 in tests/test_g51_g52_key2.py). Independent implementations, no import between them. Not pinned by any freeze file. Second key for the change: key 2 agrees with key 1 on overshoot and xy settle to 3 digits on all 6 runs.

## Pre-test history (S299, velocity-only, superseded)
The first flight (s1_pre_velonly, position NaN) gave no position hold (z drifted 0.03 m/s) and the scorers could not read it; that led to D-G52-SP. Not scored.

## Setup (first flight, velocity-only; the current driver differs in the pva rows: position ramp offsets from sp_hold, step 2 s z / 1 s x, steps.json + flight.ulg written at the end)
`drive.py` (from p6_g5_n3_s297/drive.py): take-off 3 m, POSCTL 20 s, DO_SET_MODE INDI (nav_state 23), `sim_schedule.txt` with `0 anchor nav_state=23`, `500000 sp_hold`, then `pva nan nan nan vx 0 vz 0 0 0` rows every 0.1 s from entry + 1.0 s (position NaN, velocity only; propagation in the player keeps NaN position): vz = -1 (up) for entry+6..8 s; vx = 3 m/s for entry+16..17.2 s (1.2 s, the 3 m at 3 m/s is 1.0 s, 0.2 s added for lag so the travel is >= 2 m); zeros otherwise; run to entry + 25 s, then POSCTL, land. Seed = Gazebo seed (as S295/S297), speed 4, quad5in, nominal plant (GPS_DLY 110, GNSS0_DELAY 110), binary /tmp/indi_pr_control/build/px4_sitl_indi (not rebuilt). A container of another job (s299_a0p25) was running at start; I waited for it to finish rather than kill it.

## Reproduce
    indi_flight/bench/run_wt_control.sh -n s299_g52_1 -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_2_s299/drive.py 4 s1 1       # seeds 1-3, out dirs s1..s3
    indi_flight/bench/run_wt_control.sh -n s299_g52_pid1 -t 700 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/results/p6_g5_2_s299/drive_pid.py 4 pid_s1 1   # PID reference
    python3 indi_flight/bench/g52_check.py RUN_DIR --steps RUN_DIR/steps.json
    python3 indi_flight/bench/g51_g52_key2.py g52 RUN_DIR --steps RUN_DIR/steps.json
Scores: scores.txt (both keys, all six runs), g52_check_<run>.json, steps_<run>.json. Raw run dirs (s1..s3, pid_s1..3, s1_pre_velonly with rootfs and flight.ulg) are untracked.
