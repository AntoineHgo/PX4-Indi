# P6 G3 pre-test: stock PID reference on the 4 INDI-failed draws (007, 016, 017, 018)

Stack flown: stock controllers in OFFBOARD (nav_state 14, DO_SET_MODE main 6) with `MC_INDI_EN=0`, the same SET_POSITION_TARGET_LOCAL_NED
stream, draw, seed, injectors, plant and segments as the INDI runs; same SITL binary (sha 356c9d3a, worktree /tmp/indi_pr_control).
This is the v1 convention (g3_run.py had no separate PID path; run_scenario flew stock in OFFBOARD). Driver: `g3p6_run.py --stack pid`.
Smoke (007): nav_state 14 from 55.80 s to 136.65 s (ulog), weak motor 0 (thrust 0.7) applied at event start 58.81 s. All 4 runs rc 0, exit ok.
Only runs with the draw's own wind/sag flags; 007 has neither, 016 wind+sag, 017/018 wind, as in the INDI README.

| idx | INDI result (README) | PID items 1-5 | same failure in both? |
|---|---|---|---|
| 007 x_weak | LOC: item 1 (tilt 171 deg, 92 m), 3, 4, 5 FAIL; item 2 PASS | 1 PASS (35.8 deg, 1.79 m); 2 PASS; 3 PASS (0.057 m); 4 FAIL (h 1.055 m); 5 PASS | NO for LOC (PID flies it); item 4 fails in both (INDI by LOC) |
| 016 sampled | 2 FAIL (q sustained); 4 FAIL (0.804 m) | 1 PASS (40.7 deg); 2 PASS; 3 PASS; 4 FAIL (h 0.799 m); 5 PASS | item 4 both (0.80 vs 0.80); item 2 INDI only |
| 017 sampled | 2 FAIL (p and q sustained) | 1 PASS (38.5 deg); 2 PASS; 3 PASS; 4 FAIL (h 0.741 m); 5 PASS | item 2 INDI only (PID item 4 fails, INDI 0.336 passes) |
| 018 sampled | 2 FAIL (p); 3 FAIL (0.456); 4 FAIL (0.586); 5 FAIL | 1 PASS (37.8 deg); 2 FAIL (p and q sustained); 3 PASS (0.054); 4 FAIL (h 0.810 m); 5 PASS | items 2 and 4 both; items 3, 5 INDI only |

Item 4 (horizontal RMS vs 0.5 m) fails on all 4 PID runs (0.74-1.06 m), so that limit is not met by the stock stack either on this stream.
Checker: accepted the OFFBOARD runs with the same flags, not modified. Its thresholds for 007 come from the run JSON (item 3 limit printed 0.15, gated),
INDI README quotes 0.30; both pass for PID.

## Commands
Fly (per idx I in 7 16 17 18, wall timeout 900, containers stopped between runs):
`timeout 900 indi_flight/bench/run_wt_control.sh -n g3p6pid_I -t 600 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 indi_flight/bench/g3p6_run.py --samples build/g3p6/pre_samples --index I --out-dir build/g3p6/pid_ref --speed 1 --stack pid`
Score (one docker call): `python3 indi_flight/bench/g3_checks.py run_III_TAG.ulg --run-json run_III_TAG.json [--wind on 16,17,18] [--sag on 16] --json checks_III.json > checks_III.txt`
Outputs: build/g3p6/pid_ref/ (run_III_TAG.{ulg,json}, checks_III.{json,txt}, loop_III.log; `_work_*` dirs are the runner's scratch).
Runner diff (uncommitted): indi_flight/bench/g3p6_run.py (+`--stack`, `STACK_MODE`, mode generalised; default path unchanged).
