# P8.5.e tuned-PID reference scores, G5.2 / G5.3M / G5.3H / G5.5, freeze 8bd32ce9 (binary sha256 7dd93a74...)

PID is a reference only (never a pass condition). Same limits and both keys as indi_flight/results/p85_g5_indi/SCORES.md.

## Sha check
All 27 flown PID run dirs (g52, g53m, g53h x3 seeds; g55 o2-o7 x3 seeds) carry run.json p85: binary_sha256 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06 (starts 7dd93a74), stack pid,
pid_params_file quad5in_pid_tuned.params (sha256 977e8fea...), runner_rc 0. No mismatch. MC_INDI_EN 0 confirmed for g53h (validity). The PID params file path itself was not re-diffed against indi_flight/bench/params/ (only name and sha recorded in run.json).
o1 and offb_vel_step PID are rescored from build/p84b/{lem6,vstep}_pid_s1-3 (no p85 stamp, sha not checked).

## Verdicts (PID, nav_state 14, same limits)
| row | cells | key 1 | key 2 | note |
|---|---|---|---|---|
| G5.2 (amended band max(2 % d, 0.10 m)) | 3 | 3/3 | 3/3 | original 2 % band: x settle 5.999 / 0.413 / 4.371 s, so 1/3 within 4 s |
| G5.3M | 3 | 3/3 | 3/3 | |
| G5.3H | 3 | 3/3 | 3/3 | |
| G5.5 (o1-o7 + vel step) | 24 | 10/24 | 10/24 | 14 FAIL on horizontal limit (o1 3, o2 3, o3 3, o4 2, o7 3); o5, o6, vel step, o4 s2 pass |

Invalid / not-computed cells: none (every `invalid` list empty; nav_state 14 at every status sample; no LOC). Key disagreements: none.
nav option: g52_check / g51_g52_key2 read nav_state from steps.json (14); g53_mission_check/key2 and g53_hold_check/key2 have --nav-state (14 used); score_g55 has --nav (14 used). No scorer modified.

## G5.2 (3 PID) - INDI value in brackets
Commands (s=1..3, python=/usr/bin/python3, W=build/p85, B=indi_flight/bench):
- key 1: `$B/g52_check.py $W/pid_g52_s$s --steps $W/pid_g52_s$s/steps.json` (g52_s$s.k1.txt)
- key 2: `$B/g51_g52_key2.py g52 $W/pid_g52_s$s --steps $W/pid_g52_s$s/steps.json` (g52_s$s.k2.txt)
| seed | z os m | x os m | x settle s new band 0.10 m | x settle s original 2 % band (0.06 m) | z settle | key 1 | key 2 |
|---|---|---|---|---|---|---|---|
| 1 | 0.000 | 0.077 | 0.00 | 5.999 | 0.00 | PASS | PASS |
| 2 | 0.057 | 0.040 | 0.00 | 0.413 | 0.00 | PASS | PASS |
| 3 | 0.006 | 0.069 | 0.00 | 4.371 | 0.00 | PASS | PASS |
Worst: x os 0.077 m (limit 0.5), INDI worst 0.101 m. Original-band x settle worst 5.999 s (limit 4), INDI worst 0.63 s.
Step sizes valid (z d 1.97-2.05, x d 3.04-3.07).

## G5.3M (3 PID, nav 14)
Commands: key 1 `$B/g53_mission_check.py --waypoints waypoints.json --nav-state 14 --json g53m_s$s.k1.json $W/pid_g53m_s$s`; key 2 `$B/g53_mission_key2.py --nav-state 14 $W/pid_g53m_s$s`.
| seed | worst wp m k1 / k2 | vmax m/s | key 1 | key 2 |
|---|---|---|---|---|
| 1 | 0.162 / 0.162 | 5.045 | PASS | PASS |
| 2 | 0.193 / 0.169 | 5.057 | PASS | PASS |
| 3 | 0.173 / 0.173 | 5.061 | PASS | PASS |
Worst: wp 0.193 m (limit 1.0), INDI worst 0.127 m (k1); vmax 5.061 vs 5.5, INDI 5.222.

## G5.3H (3 PID, nav 14)
Commands (cwd $W): `$B/g53_hold_check.py --nav-state 14 pid_g53h_s1 pid_g53h_s2 pid_g53h_s3`, `$B/g53_hold_key2.py --nav-state 14 ...`, `indi_flight/results/p85_plan/validity_g53h.py ...` (g53h.k1/k2/validity.txt, g53h.key2_file.txt).
| seed | RMS m k1 / k2 | max m | valid | key 1 | key 2 |
|---|---|---|---|---|---|
| 1 | 0.0546 / 0.0546 | 0.102 | yes (nav [14], MC_INDI_EN 0, GPS_DLY 110, wind fx mean 0.184 N) | PASS | PASS |
| 2 | 0.0648 / 0.0648 | 0.112 | yes | PASS | PASS |
| 3 | 0.0405 / 0.0405 | 0.077 | yes | PASS | PASS |
Worst RMS 0.065 m (limit 0.3), INDI worst 0.053 m.

## G5.5 (24 PID cells, nav 14)
Command: `/usr/bin/python3 indi_flight/results/p6_g5_5_s311/score_g55.py <run> --nav 14` (g55_<scenario>_s$s.txt). o2-o7 from build/p85/pid_g55_<sc>_s$s; o1 build/p84b/lem6_pid_s$s; vel step build/p84b/vstep_pid_s$s.
| scenario | s1 H/V | s2 H/V | s3 H/V | H limit | k1 | k2 |
|---|---|---|---|---|---|---|
| o1_lemniscate | 0.5023/0.0389 | 0.5145/0.0330 | 0.5025/0.0472 | 0.5 | 0/3 | 0/3 |
| o2_circle_z | 0.7050/0.0612 | 0.6976/0.0761 | 0.7104/0.0461 | 0.5685 | 0/3 | 0/3 |
| o3_lemniscate_gust | 0.5023/0.0272 | 0.5101/0.0349 | 0.5187/0.0619 | 0.5 | 0/3 | 0/3 |
| o4_lemniscate_payload | 0.5128/0.0288 | 0.4985/0.0646 | 0.5069/0.0611 | 0.5 | 1/3 | 1/3 |
| o5_zsine_com_shift | 0.0459/0.0268 | 0.0440/0.0267 | 0.0455/0.0463 | 0.5 | 3/3 | 3/3 |
| o6_zsine_mass | 0.0509/0.0376 | 0.0320/0.0842 | 0.0460/0.0242 | 0.5 | 3/3 | 3/3 |
| o7_lemniscate_tau2 | 0.5078/0.0500 | 0.5044/0.0842 | 0.5059/0.0419 | 0.5 | 0/3 | 0/3 |
| offb_vel_step rms3/end/dz | 0.143/0.063/0.035 | 0.139/0.073/0.046 | 0.154/0.057/0.053 | 0.2/0.1/0.3 | 3/3 | 3/3 |
Worst H 0.7104 m (o2 s3, limit 0.5685); INDI worst 0.2467 m. Worst V 0.0842 m (o6 s2, o7 s2), INDI worst 0.0773 m. Vel step worst rms3 0.154 (INDI 0.014). Key 2 H agrees with key 1 within 0.002 m, no verdict disagreement. The FAILs are small exceedances of the 0.5 m limit (0.4985-0.5187 m) except o2 (+0.14 m).

## Unverified
- PID_PARAMS file contents not re-diffed against indi_flight/bench/params/quad5in_pid_tuned.params (name and sha256 977e8fea from run.json only).
- p84b PID runs (o1, vel step) have no p85 stamp; binary sha not checked.
- The PID wind/disturbance profile of G5.5 o3-o7 equals the INDI one only by driver reuse, not re-compared.
- Host /usr/bin/python3 used (no scipy needed).
