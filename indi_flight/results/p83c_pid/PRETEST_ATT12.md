# P8.3.c PID att-12 pre-test (2026-12-10, 4 flights, seed 1, logs under build/, untracked)

Binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4, sha256 c7a23bd98cd7c4eeab770a8a2913fe698ff3011af6f28eae1ec802829f374548 (built 2026-12-09 19:31).
Params P=indi_flight/bench/params/quad5in_pid_tuned.params. Readback in all logs (lem driver.log: results/p83c_pid/att12/lem_s1_driver.log; rate/xy ulg initial params):
MC_ROLL_P = MC_PITCH_P 12, MPC_XY_P 0.8, MPC_XY_VEL_P_ACC 3.0, MPC_Z_P 1.2, MPC_Z_VEL_P_ACC 5.0, rate K 1 / P 0.025 / I 0.06 / D 0.0009, XY_VEL_I/D_ACC 0.4/0.2, MC_INDI_EN 0, matched limits as PID_HARNESS.md.
No docker strays at start; rate cells ran in parallel (distinct -n).

## 1. Rate break point, s1 (scorer g2_rate_cell.py, as key1_tuned; JSON results/p83c_pid/att12_rate_*.json)
Commands (R0 = repo root, B=/tmp/indi_pr_control/build/px4_sitl_indi):
    run_wt_control.sh -n p83t12_roll_800_s1 -t 300 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -- python3 $R0/indi_flight/results/p83a_pid_rate/drive_pid.py 4 $R0/build/p83_pid_att12/roll_800_s1 1 roll 10 0.003 800   (pitch: same with pitch)
    run_wt_control.sh -n p83t12score_roll_800_s1 -t 600 -- python3 $R0/indi_flight/bench/g2_rate_cell.py $R0/build/p83_pid_att12/roll_800_s1 --axis roll --rate-hz 800 --out-json ...
| cell | PM deg | GM dB | DM ms | crossover Hz | coh min | P8.3.a att 8 (PM / GM / fc) |
|---|---|---|---|---|---|---|
| roll s1 | 50.5 | 7.30 | 19.9 | 7.05 | 1.000 | 51.7 / 7.28 / 7.23 |
| pitch s1 | 52.7 | 7.90 | 22.4 | 6.52 | 0.998 | 53.9 / 7.85 / 6.71 |
18/18 bins kept, holes pass. valid=false only from the three INDI-mode checks (same as P8.3.a, expected). Targets PM >= 45, GM >= 6: met. PM -1.2 deg, GM unchanged, fc -0.2 Hz vs att 8.

## 2. Lemniscate s1 (PID_HARNESS p83c_lem_s1 command, output build/p82e4_heldout/pid_lem_s1, overwriting the att-8 flight dir; track_metrics.py; JSON att12/lem_s1_metrics.json)
    run_wt_control.sh -n p83c12_lem_s1 -t 420 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -- python3 indi_flight/results/p82e4_heldout/drive.py o1_lemniscate pid_lem_s1 1 pid
OFFBOARD entered (main 6) and held through the trajectory, disarmed OK, rc 0.
| | h_rms | h_max | z_rms | z_max | tilt max deg |
|---|---|---|---|---|---|
| PID att 12 | 0.513 | 0.839 | 0.042 | 0.092 | 38.9 |
| PID att 8 | 0.644 | 1.068 | 0.045 | 0.085 | 38.7 |
| INDI set B | 0.213 | 0.385 | 0.035 | 0.072 | 43.1 |
h_rms -20 %, h_max -21 % vs att 8; still 2.4x / 2.2x INDI B. z unchanged.

## 3. xy break point x, s1, Tp 20 (drive_accel_pid.py), scored --c-source pid (JSON/MD att12/bp_x_s1.*)
    run_wt_control.sh -n p83c12_bp_x1 -t 1000 -e PX4_INDI_BUILD=$B -e PID_PARAMS=$P -- python3 indi_flight/results/p83c_pid/drive_accel_pid.py 4 bp_x_s1_att12 1 x 20 1.0
    run_wt_control.sh -t 600 -- python3 indi_flight/bench/g2_accel_cell.py build/p83c_pid/bp_x_s1_att12/z.ulg --axis x --Tp 20 --dist-csv build/p83c_pid/bp_x_s1_att12/disturbance.csv --mass 0.61 --c-source pid --out-json ... --out-md ...
Flown OFFBOARD (rc 0, disarmed OK).
| | PM deg | GM dB (plateau) | DM ms | crossover Hz | valid | flags | saturation share | xcheck |
|---|---|---|---|---|---|---|---|---|
| att 12 | 49.8 | 16.57 (16.12) | 464.6 | 0.298 | True, PASS | none | 0.000 | 0.29 dB / 4.1 deg |
| att 8 (re-score, PRETEST.md) | 44.1 | 19.13 (18.92) | 499 | 0.25 | False | <2 lines below crossover | n/a | 0.21 / 3.8 |
Coherence min kept 0.994, 29/29 bins kept. Saturation share computed with g2_accel_cell.pid_saturation_share over the window 78.4-178.4 s (build/sat_share.py, not committed).
Band: the injector (disturbance.py force_multisine) uses fixed MS_FMIN 0.2 Hz, 30 geomspace bins m/Tp (Tp 20: lines 0.20, 0.25, 0.30, ...); --fmin/--fmax exist only for torque_multisine. Crossover 0.298 Hz is again near the lower edge, but this time lines at 0.20 and 0.25 lie below it, so the scorer's >= 2 lines per side check passed (no flag). Margin is thin (exactly 2 lines). The existing option that adds lines below crossover is a longer Tp (--Tp in drive_accel_pid.py arg 5, e.g. 40: lines every 0.025 Hz from 0.20, about 4 below 0.30); there is no existing option for a lower start frequency in force_multisine. Not tried.

## Verdict
1. Rate loop at att 12: PM 50.5/52.7, GM 7.3/7.9 dB, passes PM >= 45 and GM >= 6; the set is acceptable.
2. xy cell is now valid and passes (PM 49.8, GM 16.1, DM 465 ms); lemniscate improves 20 % vs att 8 and is still 2.4x INDI B (a result, not a fault).
3. Fly the campaign as is; optionally Tp 40 on xy cells if more than 2 lines below crossover are wanted (one seed here, seed spread unmeasured).
