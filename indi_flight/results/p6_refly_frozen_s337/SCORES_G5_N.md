# G5 and N rows on the frozen re-fly (S341 scoring)

Logs `build/p6_refly_frozen_s337/work/<run>/` (untracked). Scorers exactly as the README "Scoring" section, none edited. Outputs in this folder: `score_g5_n_s340.sh` run (S340: g52, g53m, g53h, g55, g58, g59k, g511, n14, n5, n2 F), rest scored S341 (n2 L/G, n3, g57) with the same commands; rc of the S341 part in `s341_rest_rc.txt`. Verdict rule: PASS = every seed passes on both keys (single-scorer rows as in the original runs). "Previous" = PLAN.tsv evidence file.

## Exit codes checked
- All rc 0 except: `n1n4_*.edges` move1-3 rc=1 = scorer FAIL verdict (summary line `"verdict": "FAIL"`, N1 thrust), not a crash. `n1n4_move3/fs2/fs3.hole` rc=1 = `OVERALL FAIL` verdict of hole_report (tables present), not a crash.
- `n2_L_s1.txt` was empty (S340 cut off mid-run); re-scored, PASS.
- `g59k_s*.key2.txt.err`: `g5_rows_key2.py` KeyError `indi_rate_status` (v1 topic absent). Original P6.G5.9K/9 (p6_g5_9_s301 README line 19, p6_g5_9k_s303) hit the same crash and recorded key 2 as NOT-COMPUTED; the second check there was `check_k.py`. Same done here. Not a new scorer failure.

## G5.2 velocity steps (key 1 `g52_check.py` / key 2 `g51_g52_key2.py`; limits z/x overshoot <= 0.3/0.5 m, settle <= 4 s, nav 23 only, no LOC)
| seed | z os m | x os m | x settle s key1 / key2 | LOC | key 1 / key 2 |
|---|---|---|---|---|---|
| 1 | 0.077 | 0.038 | 3.06 / 3.056 | no | PASS / PASS |
| 2 | 0.000 | 0.061 | 0.00 / 0.004 | no | PASS / PASS |
| 3 | 0.000 | 0.038 | 2.92 / 2.918 | no | PASS / PASS |
Row: **PASS 3/3**. Previous (p6_q50_refly_s334): FAILED, s1 x settle 4.20 s > 4 s. Changed: s1 x settle 3.06 s (margin 0.94 s on the 4 s limit).

## G5.3H hold in wind (`g53_hold_check.py` / `g53_hold_key2.py`, RMS <= 0.3 m; validity.py all valid, wind fx mean 0.184 N = 5 m/s profile)
| seed | RMS m key1 / key2 | max m | verdict |
|---|---|---|---|
| 1 | 0.050 / 0.0504 | 0.075 | PASS / PASS |
| 2 | 0.058 / 0.0577 | 0.115 | PASS / PASS |
| 3 | 0.056 / 0.0560 | 0.120 | PASS / PASS |
Row: **PASS 3/3**. Previous: PASS 3/3 (RMS <= 0.053, max 0.093). No change in verdict; RMS up to 0.058, max 0.120.

## G5.3M 4-waypoint mission (`g53_mission_check.py` / `g53_mission_key2.py`; waypoint pass, vmax <= 5.5 m/s)
| seed | worst wp dist m key1 / key2 | vmax m/s | key 1 / key 2 |
|---|---|---|---|
| 1 | 0.077 / 0.057 | 5.247 | PASS / PASS |
| 2 | 0.048 / 0.026 | 5.294 | PASS / PASS |
| 3 | 0.048 / 0.048 | 5.259 | PASS / PASS |
Row: **PASS 3/3**. Previous: PASS 3/3 (wp <= 0.050, vmax 5.280). Unchanged.

## G5.5 offboard trajectories (`score_g55.py --nav 23`, key 1 and key 2 inside, limits H 0.5 m (o2 0.5685), V 0.3 m; vel step rms3 <= 0.2, end <= 0.1, dz <= 0.3)
| scenario | s1 H/V m | s2 H/V m | s3 H/V m | keys |
|---|---|---|---|---|
| o1 lemniscate | 0.226/0.059 | 0.223/0.033 | 0.239/0.069 | PASS 3/3 both |
| o2 circle_z | 0.226/0.042 | 0.222/0.052 | 0.227/0.042 | PASS 3/3 both |
| o3 lemniscate gust | 0.222/0.105 | 0.219/0.054 | 0.222/0.021 | PASS 3/3 both |
| o4 payload | 0.211/0.027 | 0.213/0.071 | 0.221/0.041 | PASS 3/3 both |
| o5 zsine com shift | 0.039/0.089 | 0.058/0.045 | 0.044/0.029 | PASS 3/3 both |
| o6 zsine mass | 0.028/0.083 | 0.031/0.019 | 0.055/0.033 | PASS 3/3 both |
| o7 lemniscate tau2 | 0.215/0.052 | 0.212/0.087 | 0.208/0.046 | PASS 3/3 both |
| offb_vel_step (rms3/end/dz) | 0.012/0.003/0.070 | 0.011/0.007/0.060 | 0.010/0.002/0.052 | PASS 3/3 both |
Key 1 and key 2 agree to 1 mm on every H/V. No invalid cases (invalid list empty, nav 23 throughout). Row: **PASS 24/24**. Previous: PLAN row TODO; s311 (0.5 binary) 18/24, o5/o6 fixed in s315. Now o1-o7 and vel step all pass on the 0.137 binary, max H 0.239, max V 0.105.

## G5.7 mode-switch sequence (`g57_check.py` key 1 / `g55_g57_key2.py g57` key 2; the scorers already carry EXPECT_INDI [23,2,23,4,23,1,23,15,23,2] and the S334 INDI edge metrics, so SCORES_S334 adaptation is in code; limits thrust <= 20 % hover, tilt <= 5 deg, speed >= 1.5 m/s on the 2 P>I edges)
| seed | sequence | min speed P>I m/s | max thrust step % key1 / key2 | max tilt jump deg key1 / key2 | key 1 / key 2 |
|---|---|---|---|---|---|
| 1 | indi, 10 edges | 1.66 | 7.2 / 7.23 | 0.49 / 0.487 | PASS / PASS |
| 2 | indi, 10 edges | 1.65 | 8.5 / 8.48 | 0.46 / 0.462 | PASS / PASS |
| 3 | indi, 10 edges | 1.67 | 7.3 / 7.33 | 0.40 / 0.397 | PASS / PASS |
Row: **PASS 3/3**, no LOC, validity VALID. Previous (SCORES_S334): PASS 4/4, worst thrust 8.6 %, tilt 1.05 deg. Unchanged; worst now 8.5 % / 0.49 deg.

## G5.8 RC loss and link loss (`score_g58.py` key 1, `score_g58_key2.py` key 2; exit <= 1 s after timeout, excursion <= 1 m, no LOC)
| run | exit - ref s (key1) | key 2 lag log / flag s | excursion m k1 / k2 | LOC | key 1 | key 2 |
|---|---|---|---|---|---|---|
| rc1 | 0.010 | -0.220 / 0.010 | 0.027 / 0.027 | no | PASS | PASS |
| rc2 | 0.010 | -0.267 / 0.010 | 0.017 / 0.017 | no | PASS | PASS |
| rc3 | 0.010 | -0.199 / 0.010 | 0.045 / 0.045 | no | PASS | PASS |
| linkq1 | 0.011 | 0.011 / 0.010 | 0.044 / 0.044 | no | PASS | PASS |
| linkq2 | 1.018 | 1.017 / 0.010 | 0.063 / 0.063 | no | FAIL (limit 1.0) | log FAIL, flag PASS |
| linkq3 | 1.020 | 1.020 / 0.010 | 0.053 / 0.053 | no | FAIL (limit 1.0) | log FAIL, flag PASS |
Row rc: **PASS 3/3**. Row link (Q47 C, reference = last logged hb_gcs sample + 3 s, limit 1 s): **FAIL 1/3** (1.018 and 1.020 s, 18-20 ms over). By the flag reference (exit - flag 0.010 s, key 2 primary) 3/3 pass. Previous: link FAIL 0/3 (1.015-1.019 s), rc pre-test PASS. Changed: linkq1 now 0.011 s (the last logged hb=1 sample fell about 3 s before the flag; telemetry_status is 1 Hz so this is sample phase); linkq2/3 unchanged margin. Stock-commander behaviour, not the INDI module.

## G5.9K kill in flight / G5.9R re-arm (`score.py` + `check_k.py`; key 2 NOT COMPUTED, see above)
| seed | (a) outputs 0 after kill flag | module after kill | G5.9c first second % (<= 5) | N1 re-entry thr % / tilt deg / dip m | verdict |
|---|---|---|---|---|---|
| 1 | 0.00 ms PASS | 1 NaN stop sample at 0 ms, status mode_active 0, no status until re-entry (0 between disarm and re-arm) | 0.01 | 0.14 / 0.013 / 0.0034 | PASS |
| 2 | 0.00 ms PASS | same | 0.00 | 0.34 / 0.012 / 0.0000 | PASS |
| 3 | 0.00 ms PASS | same | 0.01 | 0.01 / 0.013 / 0.0083 | PASS |
G5.9K row: **PASS 3/3 (single scorer pair; key 2 NOT COMPUTED, as in the original)**. G5.9R row: **PASS 3/3** (N1 re-entry, first-second, reset state read from the stop status sample). G5.9b/9d NOT-COMPUTED (v1 topics absent), as in s301/s303. Previous: PASS 3/3 (s303, N1 re-entry 0.11-0.71 %). Unchanged. Caveat as s303: non-zero actuator_motors after the NaN sample (<= 0.45) is the stock RTL path, attribution by status only.

## G5.11 estimator reset in hold (`g511_check.py` key 1, `key2_g511.py` key 2)
| seed | yaw: tilt jump deg / excess (<= 1) / exc 3-D m | xy: tilt jump deg / horiz excursion m (limit 0.5) | yaw k1/k2 | xy k1/k2 |
|---|---|---|---|---|
| 1 | 0.27 / -0.28 / 0.049 | 8.85 / 1.089 | PASS / PASS | FAIL / FAIL |
| 2 | 0.29 / -0.81 / 0.062 | 8.39 / 1.061 | PASS / PASS | FAIL / FAIL |
| 3 | 0.32 / -0.36 / 0.078 | 9.32 / 1.028 | PASS / PASS | FAIL / FAIL |
Valid in all (one counter increment, nav 23 constant). Row: yaw **PASS 3/3**, xy **FAIL 3/3**, G5.11 **FAIL**. Previous (s308): yaw PASS 3/3, xy FAIL 3/3 (tilt 6.35-6.56 deg, excursion 1.05-1.12 m). Unchanged verdict; xy tilt jump larger (8.4-9.3 vs 6.4-6.6 deg), excursion about the same (1.03-1.09 m, close to the 1 m reset itself).

## N1 bumpless entry / N4 exit silence (`n1n4_edges.py`; N1 thrust <= 10 %, tilt <= 5 deg, dip <= 0.3 m; N4 thrust <= 20 %, tilt <= 5, status silent, single publisher ratio <= 1.1; source truth, not_computed none) and `hole_report.py`
| run | N1 speed / thr % / tilt deg / dip m | N1 | N4 thr % / tilt deg / ratio | N4 | hole_report (sim / controller missing %) |
|---|---|---|---|---|---|
| hover1 | 0.01 / 0.389 / 0.001 / 0.001 | PASS | 0.39 / 0.018 / 1.000 | PASS | PASS (0.021 / 0.035) |
| hover2 | 0.02 / 0.047 / 0.019 / 0.000 | PASS | 0.30 / 0.013 / 1.000 | PASS | PASS (0.019 / 0.043) |
| hover3 | 0.02 / 0.690 / 0.052 / 0.004 | PASS | 0.13 / 0.086 / 1.000 | PASS | PASS (0.012 / 0.041) |
| move1 | 2.99 / **15.118** / 0.347 / 0.000 | **FAIL thrust** | 3.11 / 0.231 / 0.999 | PASS | PASS (0.041 / 0.064) |
| move2 | 3.03 / **15.107** / 0.359 / 0.001 | **FAIL thrust** | 1.13 / 0.091 / 1.000 | PASS | PASS (0.031 / 0.053) |
| move3 | 3.01 / **14.906** / 0.376 / 0.000 | **FAIL thrust** | 1.28 / 0.114 / 1.000 | PASS | **FAIL** (0.172 / 0.075; sim hole max 10 ms) |
| fs1 | 0.02 / 0.097 / 0.004 / 0.001 (hover entry) | PASS | 0.78 / 0.051 / 1.000 | PASS | PASS (0.023 / 0.034) |
| fs2 | 0.02 / 0.189 / 0.034 / 0.001 | PASS | 0.14 / 0.016 / 0.992 | PASS | **FAIL** (0.173 / 0.113) |
| fs3 | 0.02 / 0.053 / 0.032 / 0.000 | PASS | 1.03 / 0.028 / 1.000 | PASS | **FAIL** (0.276 / 0.154) |
Warning hover1: mode_active held under nav_state {2: 1 sample, 23: 2488}, one-sample edge, not a failure.
- **N1 row (moving entry 3 m/s): FAIL 0/3** (thrust step 14.9-15.1 % vs 10 %); hover entry PASS 3/3 (fs entries also PASS). Previous (s295, 0.5 hover binary): PASS 3/3, moving thrust 7.85-9.13 %. Changed: step now ~15 %; consistent with the same absolute thrust step at hover collective 0.137 instead of 0.5 (percent of hover scales up), tilt (0.35-0.38 deg) and dip unaffected. This is a real gate FAIL, not an artefact; unverified whether the cause is the 0.137 normalisation.
- **N4 row: edges PASS 9/9; hole_report FAIL on move3, fs2, fs3** (sim-class holes 0.17-0.28 % > 0.05 %, controller 0.113/0.154 % > 0.1 % on fs2/fs3). Under GATES scorer note (more than 0.1 % holes in a run means re-fly, not a gate failure) fs2 and fs3 (and move3 on sim holes) are re-fly cases; as scored the row is **FAIL (not PASS) pending re-fly**. Previous: s295 fs1-3 hole FAIL was the disarmed-window artefact, fixed by A-64, then PASS. The current FAILs are not that artefact (1 window of 15 s, `INDI mode: 1 window(s)`). Unverified: host load as cause of the sim-hole excess.

## N2 entry refused (`n2_refused_check.py --t-req`; checks a nav never 23, b no module output, c refusal logged, d thrust step, e tilt change)
| case | seeds t_req s | a-e | thrust step % / tilt change deg | verdict |
|---|---|---|---|---|
| F rpm frozen | 58.18 / 57.58 / 58.10 | all True | 0.015, 0.860, 0.057 / 0.30, 0.27, 0.54 | PASS 3/3 |
| L rpm lost | 57.65 / 57.91 / 58.41 | all True | 0.001, 0.022, 0.029 / 0.30, 0.27, 0.22 | PASS 3/3 |
| G landed | 38.18 / 38.15 / 38.98 | all True | 0.000 x3 / 0.035, 0.023, 0.010 | PASS 3/3 |
Row: **PASS 9/9**, refusal event commander_modeswitch_not_avail in all, not-ready reason 3 (F, L) or 4 (G). Previous: PASS 9/9 (s297). Unchanged. Stated limit unchanged: frozen rpm in a calm hover is not detected (cases flown under varying commands, Q41 A).

## N3 stale setpoint hold (`n3_stale_hold.py`; engaged <= 1 s, hold RMS <= 0.3 m, tilt <= 50 deg)
| run | engaged s | hold RMS m | max tilt deg | speed at stale m/s | verdict |
|---|---|---|---|---|---|
| A s1/s2/s3 (hover offset) | 0.014 / 0.006 / 0.002 | 0.052 / 0.052 / 0.051 | 0.5 / 0.8 / 0.9 | 0.02-0.03 | PASS x3 |
| B s1/s2/s3 (1 m/s) | 0.011 / 0.009 / 0.011 | 0.107 / 0.117 / 0.097 | 13.7 / 13.5 / 13.7 | 0.99 / 1.00 / 0.97 | PASS x3 |
Row: **PASS 6/6** (no INVALID, truth at full rate). Previous: PASS 6/6 (s297; RMS <= 0.096, B tilt about 20-21 deg). Unchanged; B RMS up slightly (0.097-0.117), tilt lower (13.5-13.7 deg).

## N5 stock regression, INDI loaded and never entered (`auto_smoke_check.py` + `check_never_entered.py`; overshoot <= 0.5, bounce <= 0.3, vz <= 0.8, tilt <= 10, re-lift <= 0.15, RTL height err <= 1)
Overshoot/bounce computed with `takeoff_overshoot()` as the original `summarize.py` does (`build/p6_refly_frozen_s337/s341_n5_row.py`, output `n5_rows_s341.txt`; auto_smoke_check alone skips overshoot).
| seed | overshoot / bounce m | touchdown vz m/s | tilt deg | re-lift m | RTL err m | never entered (nav 3,4,5,17; 0 INDI status) | verdict |
|---|---|---|---|---|---|---|---|
| 1 | -0.095 / 0.200 | 0.688 | 0.10 | 0.050 | 0.090 | yes | PASS |
| 2 | -0.088 / 0.200 | 0.718 | 0.19 | 0.050 | 0.070 | yes | PASS |
| 3 | -0.076 / 0.200 | 0.713 | 0.51 | 0.050 | 0.120 | yes | PASS |
Row: **PASS 3/3** (single scorer pair, as s301). Previous: PASS 3/3 (s301, EN=1 and EN=0). Unchanged.

## Summary
PASS: G5.2 (changed from FAILED), G5.3H, G5.3M, G5.5, G5.7, G5.8 rc, G5.9K, G5.9R, N2, N3, N5. FAIL: G5.8 link (1/3, Q47 C; 3/3 by flag ref), G5.11 (xy 3/3 FAIL, yaw PASS), N1 (moving entry thrust 14.9-15.1 %, changed from PASS), N4 (edges PASS, hole_report FAIL on fs2/fs3 and move3, re-fly condition). NOT SCORED: G5.9K key 2 (scorer crashes on v1 topic, as in the original), G5.9b/9d (v1 topics).

## S341 N4 re-fly
Re-fly of move3, fs2, fs3 (holes over bound before, README "S341 N4 re-fly (holes)"); rescored with `n1n4_edges.py` and `hole_report.py`, outputs `n1n4_<name>.edges.{json,txt}` and `n1n4_<name>.hole.{json,txt}` overwritten. Old values above stay as the record of the first flights.
| run | N4 thr % / tilt deg / ratio | N4 verdict | hole_report (sim / controller missing %) | N1 thr % |
|---|---|---|---|---|
| move3 | 1.98 / 0.156 / 0.999 | PASS | PASS (0.032 / 0.051; was 0.172 sim) | 14.79 (FAIL, moving entry; same N1 issue as above) |
| fs2 | 0.06 / 0.062 / 1.000 | PASS | PASS (0.007 / 0.043; was 0.113 controller) | 0.116 (PASS) |
| fs3 | 0.48 / 0.052 / 1.000 | PASS | PASS (0.020 / 0.053; was 0.276 / 0.154) | 0.215 (PASS) |
Row: N4 **PASS 3/3**, hole_report **PASS 3/3**. N1 entry values for fs2 and fs3 are hover entries (PASS). The N1 moving-entry thrust step stays at ~14.8 % (move1-3 FAIL).
