# S333 P6.G2.RATE PID reference: roll_800_s1, pitch_800_s1 (key-1 scorer)

PID (stock rate controller) reference for two INDI rate-margin cells. Same scenario, seed, injector and rate as `p6_g2_rate_s330` (roll_800_s1, pitch_800_s1); only the stack differs. Not committed.

## Stack and driver
- No PID option exists in `batch.sh` or the S329 driver (it always sends the INDI DO_SET_MODE 23). Driver: `drive_pid.py` in this folder, a copy of `p6_g2_rate_s329/drive.py` with the INDI DO_SET_MODE removed. The vehicle stays in POSCTL (main 3, stock PID rate control) for the injection and the rest of the flight. The S329 driver is not edited. Also removes any `sim_schedule.txt` in the PX4 rootfs (no scenario player). Note: the `sim_schedule.txt` copy in the cell folders is written by the copied S296 block before this removal; the rootfs copy is removed.
- Same binary as the INDI batch: px4 sha256 starts `57625a30ac` (`/tmp/indi_pr_control/build/px4_sitl_indi`). The INDI mode is not engaged (`MC_INDI_EN=1` is still set by the driver, as in the INDI runs).
- Injector: torque_multisine, amp 0.003, Tp 10, nominal plant, seed 1, rate 800 Hz.

## Commands (from the repo root, in Docker via the existing runner)
    R=/home/ahugo/Documents/Drotek/Codes/PX4-Indi
    $R/indi_flight/bench/run_wt_control.sh -n s333_<cell> -t 300 -e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi -- python3 $R/indi_flight/results/p6_g2_rate_pid_s333/drive_pid.py 4 $R/build/g2_rate_pid_s333/<cell> 1 <axis> 10 0.003 800
    $R/indi_flight/bench/run_wt_control.sh -n s333score_<cell> -t 600 -- python3 $R/indi_flight/bench/g2_rate_cell.py $R/build/g2_rate_pid_s333/<cell> --axis <axis> --rate-hz 800 --out-json $R/indi_flight/results/p6_g2_rate_pid_s333/key1/<cell>.json

Output dirs use absolute paths. A first attempt with relative paths wrote the injector output into a nested folder inside the cell folder; that run was deleted and redone. Timeout 300 s per flight (batch used 132 s). Both flights ran to `OK` and `disarmed` (`driver.log`); `disturbance.csv` has 24002 lines, `disturbance_summary.json` reports `updates` 24001, so the injector was active. Scorer exit code 2 for both (run flagged invalid, see below). Stray containers were stopped before each run.

## Results (key 1, `g2_rate_cell.py`, PID reference)

| cell | valid | GM dB | PM deg | DM ms | crossover Hz | pass (scorer) | INDI key 1 GM / PM / DM / xover |
|---|---|---|---|---|---|---|---|
| roll_800_s1 | no (flags) | 8.87 | 40.86 | 17.55 | 6.47 | False | 9.52 / 43.44 / 19.53 / 6.18 (valid) |
| pitch_800_s1 | no (flags) | 9.45 | 42.06 | 19.21 | 6.08 | False | 9.49 / 43.40 / 19.55 / 6.17 (valid) |

Gate for reference: GM >= 6 dB, PM >= 45 deg, DM >= 2.50 ms.

## Validity
- The scorer marks both PID runs invalid for INDI-only reasons: `indi_control_status` missing (mode_active, setpoint_hold, allocator state not checkable), and nav_state 2 (POSCTL) instead of 23 (INDI) in the window. These flags are expected for a PID run; the margins are computed, not gated by INDI state.
- Hole report: `pass None`, error `OverflowError: Python integer -1 out of bounds for uint8`. Not checked; the hole check of these two PID runs is unverified.
- The cross-check on the command signal (`c = command`) also reports valid False; its numbers are PM 24.91 / 27.35 deg, not used.
- Not verified: whether the PID margins are comparable to the INDI ones (different loop structure, the PID reference uses the same injector and d estimate path as the INDI runs, not separately checked).

## Interpretation (not a verdict)
Both PID references show PM about 41 to 42 deg, below the 43.3 to 43.4 deg INDI value at the same cells, with GM and DM of the same order. No PASS/FAIL is claimed for the PID stack because the run validity flags are set.
