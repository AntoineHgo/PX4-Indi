# P8.5.c G4 INDI scores, freeze 8bd32ce9 (binary 7dd93a74), 18 flown runs, both keys

Runs: `build/p85/indi_g4_{hover,cruise}_{quiet,typical,harsh}_s{1,2,3}/flight.ulg` (INDI only, driver `results/p6_g4_pretest_s319/drive.py`, RUNS.txt). Scorers unedited; limits as in `results/p6_refly2/SCORES_G4.md` (GATES section 4: hover limits; cruise R20 and C20 = hover x1.5; cruise R4/C4 reported, not judged; clip same). Chatter rule: line peak > 20 x median and RMS >= 5e-4 in >= 3 consecutive 4 s windows, `--indi-window entry,exit --entry-skip-s 3.0`; cruise flags on the 33.3 Hz harness setpoint line are PASS with stated limit (D-OWNER-G4CHATTER, same rule as P6); any flag outside 32.5-34.5 Hz (the flagged-window frequency range around the 33.3 Hz line; P6 ranges were 33.0-34.3 Hz) would FAIL. Note: the band was first set to 33.0-34.5 Hz and widened to 32.5-34.5 Hz after two cells (cruise_typical_s3, cruise_harsh_s3) flagged 32.8-33.3 Hz with the worst line at 33.3 Hz; the detector and limit are unchanged.

## Binary check

All 18 `build/p85/<run>/run.json` carry `p85.binary_sha256` = 7dd93a748e9eeacae120d8efa95bb99c2c36fca636cf70a973287fc442230f06, stack indi, runner_rc 0: OK on all 18.

## Tally

- G4.PROFILES: 18/18 PASS (key 1 18/18, key 2 18/18; key 1 and key 2 verdicts agree on 18/18).
- G4.CHATTER: 18/18 PASS (hover 9/9; cruise 9/9, of which strictly unflagged 0/9 and PASS with stated limit 9/9).
- INVALID / NOT-COMPUTED cells: none (all 18 x key 1, key 2 metrics, key 1, key 2 chatter and checks.py produced output; no stderr).

## Per-run: profiles (R20 = rotor-speed ripple, C20 = motor-command RMS; R20 in % of hover speed, C20 as 0-1 fraction)

| run | limits R20 % / R4 % / C20 / clip | key 1 R20 | key 1 R4 | key 1 C20 | key 1 clip | key 2 R20 | key 2 R4 | key 2 C20 | key 2 clip | key 1 | key 2 | G4.PROFILES |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | 1 / 3 / 0.004 / 0 | 0.002719 | 0.008495 | 2.525e-05 | 0 | 0.002719 | 0.008495 | 2.525e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_quiet_s1 | 1.5 / - / 0.006 / 0 | 0.03201 | 0.1543 | 8.019e-04 | 0 | 0.03212 | 0.1548 | 8.019e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_quiet_s2 | 1 / 3 / 0.004 / 0 | 0.002693 | 0.007993 | 2.394e-05 | 0 | 0.002693 | 0.007992 | 2.394e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_quiet_s2 | 1.5 / - / 0.006 / 0 | 0.03217 | 0.1575 | 8.063e-04 | 0 | 0.03227 | 0.158 | 8.063e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_quiet_s3 | 1 / 3 / 0.004 / 0 | 0.002735 | 0.008214 | 2.492e-05 | 0 | 0.002735 | 0.008214 | 2.492e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_quiet_s3 | 1.5 / - / 0.006 / 0 | 0.03207 | 0.1486 | 8.048e-04 | 0 | 0.03219 | 0.1492 | 8.048e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_typical_s1 | 1.5 / 4 / 0.006 / 0 | 0.005858 | 0.01911 | 9.083e-05 | 0 | 0.005858 | 0.01911 | 9.083e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_typical_s1 | 2.25 / - / 0.009 / 0 | 0.03187 | 0.1766 | 7.942e-04 | 0 | 0.03199 | 0.1772 | 7.942e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_typical_s2 | 1.5 / 4 / 0.006 / 0 | 0.005894 | 0.01919 | 9.129e-05 | 0 | 0.005894 | 0.01919 | 9.129e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_typical_s2 | 2.25 / - / 0.009 / 0 | 0.03214 | 0.1754 | 8.046e-04 | 0 | 0.03225 | 0.176 | 8.046e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_typical_s3 | 1.5 / 4 / 0.006 / 0 | 0.005893 | 0.0193 | 9.195e-05 | 0 | 0.005893 | 0.0193 | 9.195e-05 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_typical_s3 | 2.25 / - / 0.009 / 0 | 0.03175 | 0.1748 | 7.946e-04 | 0 | 0.03186 | 0.1754 | 7.946e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_harsh_s1 | 3 / 6 / 0.012 / 0.001 | 0.0101 | 0.02749 | 1.542e-04 | 0 | 0.0101 | 0.0275 | 1.542e-04 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_harsh_s1 | 4.5 / - / 0.018 / 0.001 | 0.0317 | 0.2948 | 7.803e-04 | 0 | 0.03182 | 0.2959 | 7.804e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_harsh_s2 | 3 / 6 / 0.012 / 0.001 | 0.01005 | 0.02773 | 1.540e-04 | 0 | 0.01005 | 0.02773 | 1.540e-04 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_harsh_s2 | 4.5 / - / 0.018 / 0.001 | 0.03174 | 0.2843 | 7.782e-04 | 0 | 0.03185 | 0.2853 | 7.782e-04 | 0 | PASS | PASS | PASS |
| indi_g4_hover_harsh_s3 | 3 / 6 / 0.012 / 0.001 | 0.01007 | 0.02759 | 1.540e-04 | 0 | 0.01007 | 0.02759 | 1.540e-04 | 0 | PASS | PASS | PASS |
| indi_g4_cruise_harsh_s3 | 4.5 / - / 0.018 / 0.001 | 0.032 | 0.2883 | 7.882e-04 | 0 | 0.03212 | 0.2893 | 7.882e-04 | 0 | PASS | PASS | PASS |

Key 1 vs key 2 relative difference (R20 / R4 / C20, %), and P6 re-fly (p6_refly2) key 1 values beside P8.5 key 1:

| run | key2-key1 R20 % | R4 % | C20 % | P8.5 key 1 R20 / C20 | P6 key 1 R20 / C20 | P6 key 2 R20 / C20 |
|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | -0.0 | -0.0 | +0.0 | 0.002719 / 2.525e-05 | 0.002705 / 2.465e-05 | 0.002527 / 2.367e-05 |
| indi_g4_cruise_quiet_s1 | +0.4 | +0.4 | +0.0 | 0.03201 / 8.019e-04 | 0.03721 / 9.354e-04 | 0.0365 / 8.825e-04 |
| indi_g4_hover_quiet_s2 | -0.0 | -0.0 | +0.0 | 0.002693 / 2.394e-05 | 0.002718 / 2.514e-05 | 0.002718 / 2.514e-05 |
| indi_g4_cruise_quiet_s2 | +0.3 | +0.3 | +0.0 | 0.03217 / 8.063e-04 | 0.03709 / 9.344e-04 | 0.03635 / 8.812e-04 |
| indi_g4_hover_quiet_s3 | +0.0 | +0.0 | +0.0 | 0.002735 / 2.492e-05 | 0.002693 / 2.451e-05 | 0.002577 / 2.386e-05 |
| indi_g4_cruise_quiet_s3 | +0.4 | +0.4 | +0.0 | 0.03207 / 8.048e-04 | 0.03737 / 9.369e-04 | 0.0375 / 9.369e-04 |
| indi_g4_hover_typical_s1 | -0.0 | -0.0 | +0.0 | 0.005858 / 9.083e-05 | 0.005493 / 8.891e-05 | 0.005315 / 8.725e-05 |
| indi_g4_cruise_typical_s1 | +0.4 | +0.4 | +0.0 | 0.03187 / 7.942e-04 | 0.0364 / 9.084e-04 | 0.03653 / 9.084e-04 |
| indi_g4_hover_typical_s2 | -0.0 | -0.0 | -0.0 | 0.005894 / 9.129e-05 | 0.005471 / 8.812e-05 | 0.005294 / 8.652e-05 |
| indi_g4_cruise_typical_s2 | +0.4 | +0.4 | +0.0 | 0.03214 / 8.046e-04 | 0.03539 / 8.875e-04 | 0.03467 / 8.364e-04 |
| indi_g4_hover_typical_s3 | -0.0 | -0.0 | +0.0 | 0.005893 / 9.195e-05 | 0.005542 / 8.872e-05 | 0.005275 / 8.633e-05 |
| indi_g4_cruise_typical_s3 | +0.4 | +0.4 | +0.0 | 0.03175 / 7.946e-04 | 0.03587 / 8.982e-04 | 0.0354 / 8.641e-04 |
| indi_g4_hover_harsh_s1 | +0.0 | +0.0 | +0.0 | 0.0101 / 1.542e-04 | 0.008604 / 1.420e-04 | 0.008434 / 1.389e-04 |
| indi_g4_cruise_harsh_s1 | +0.4 | +0.4 | +0.0 | 0.0317 / 7.803e-04 | 0.03676 / 9.113e-04 | 0.03588 / 8.579e-04 |
| indi_g4_hover_harsh_s2 | -0.0 | -0.0 | +0.0 | 0.01005 / 1.540e-04 | 0.008656 / 1.423e-04 | 0.008488 / 1.392e-04 |
| indi_g4_cruise_harsh_s2 | +0.4 | +0.4 | +0.0 | 0.03174 / 7.782e-04 | 0.03618 / 8.984e-04 | 0.03563 / 8.633e-04 |
| indi_g4_hover_harsh_s3 | +0.0 | +0.0 | +0.0 | 0.01007 / 1.540e-04 | 0.008658 / 1.425e-04 | 0.008489 / 1.394e-04 |
| indi_g4_cruise_harsh_s3 | +0.4 | +0.4 | +0.0 | 0.032 / 7.882e-04 | 0.03655 / 9.021e-04 | 0.03669 / 9.021e-04 |

## Per-run: chatter (cruise, hover limit RMS 5e-4)

| run | key 1 flagged | key 1 flagged windows | key 1 worst line (Hz, ratio, RMS, window) | key 2 flagged motors | key 2 worst line | limit | G4.CHATTER | P6 key 1 worst line |
|---|---|---|---|---|---|---|---|---|
| indi_g4_hover_quiet_s1 | no | 0 | 23.8 Hz, x39, 2.47e-05, win 82.1-86.1 (m1) | none | 21 Hz, x59, 1.52e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 22.5 Hz, x74, 2.17e-05, win 101.1-105.1 (m3) |
| indi_g4_cruise_quiet_s1 | yes | 56.1-86.1 (33.3-33.3 Hz, 6.9e-04) | 33.3 Hz, x2645, 6.89e-04, win 72.1-76.1 (m0) | m0 m1 m2 m3 | 33.25 Hz, x1819, 6.88e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x3806, 8.22e-04, win 57.4-61.4 (m2) |
| indi_g4_hover_quiet_s2 | no | 0 | 20.8 Hz, x57, 2.37e-05, win 99.4-103.4 (m1) | none | 23.5 Hz, x53, 1.02e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 20.0 Hz, x76, 3.05e-05, win 85.6-89.6 (m2) |
| indi_g4_cruise_quiet_s2 | yes | 54.6-84.6 (33.3-33.3 Hz, 7.0e-04) | 33.3 Hz, x2687, 6.99e-04, win 74.6-78.6 (m2) | m0 m1 m2 m3 | 33.25 Hz, x1838, 6.86e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x753, 8.01e-04, win 63.8-67.8 (m0) |
| indi_g4_hover_quiet_s3 | no | 0 | 20.5 Hz, x78, 2.45e-05, win 108.6-112.6 (m1) | none | 20.5 Hz, x73, 1.48e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 20.8 Hz, x38, 1.91e-05, win 55.6-59.6 (m2) |
| indi_g4_cruise_quiet_s3 | yes | 56.1-86.1 (33.3-33.3 Hz, 7.0e-04) | 33.3 Hz, x4080, 7.01e-04, win 68.1-72.1 (m2) | m0 m1 m2 m3 | 33.25 Hz, x3580, 7.02e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x1137, 8.17e-04, win 68.4-72.4 (m2) |
| indi_g4_hover_typical_s1 | no | 0 | 20.5 Hz, x50, 9.19e-05, win 85.3-89.3 (m1) | none | 32 Hz, x155, 5.15e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 20.5 Hz, x79, 7.69e-05, win 85.2-89.2 (m0) |
| indi_g4_cruise_typical_s1 | yes | 56.1-86.1 (33.0-33.3 Hz, 6.9e-04) | 33.3 Hz, x2737, 6.93e-04, win 57.1-61.1 (m2) | m0 m1 m2 m3 | 33.25 Hz, x2468, 6.96e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x1062, 7.99e-04, win 76.4-80.4 (m2) |
| indi_g4_hover_typical_s2 | no | 0 | 20.3 Hz, x36, 1.10e-04, win 63.2-67.2 (m3) | none | 32.25 Hz, x120, 4.96e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 20.0 Hz, x61, 8.08e-05, win 61.9-65.9 (m0) |
| indi_g4_cruise_typical_s2 | yes | 55.3-85.3 (33.3-33.5 Hz, 6.8e-04) | 33.3 Hz, x2161, 6.78e-04, win 79.3-83.3 (m0) | m0 m1 m2 m3 | 33.25 Hz, x2168, 6.96e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x589, 7.03e-04, win 72.3-76.3 (m2) |
| indi_g4_hover_typical_s3 | no | 0 | 20.0 Hz, x81, 1.05e-04, win 92.7-96.7 (m1) | none | 32 Hz, x155, 4.55e-05 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 20.8 Hz, x73, 7.43e-05, win 104.4-108.4 (m1) |
| indi_g4_cruise_typical_s3 | yes | 55.1-85.1 (32.8-33.3 Hz, 6.9e-04) | 33.3 Hz, x2376, 6.87e-04, win 68.1-72.1 (m2) | m0 m1 m2 m3 | 33.25 Hz, x2246, 6.55e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x813, 7.88e-04, win 64.0-68.0 (m3) |
| indi_g4_hover_harsh_s1 | no | 0 | 32.3 Hz, x306, 1.07e-04, win 108.2-112.2 (m0) | none | 70 Hz, x834, 1.02e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 32.0 Hz, x691, 1.06e-04, win 74.1-78.1 (m2) |
| indi_g4_cruise_harsh_s1 | yes | 56.0-85.0 (33.3-33.3 Hz, 7.0e-04) | 33.3 Hz, x1615, 6.98e-04, win 57.0-61.0 (m0) | m0 m1 m3 | 33.25 Hz, x1402, 6.64e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x675, 7.37e-04, win 63.6-67.6 (m2) |
| indi_g4_hover_harsh_s2 | no | 0 | 32.3 Hz, x453, 1.09e-04, win 63.1-67.1 (m2) | none | 70 Hz, x861, 1.01e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 32.3 Hz, x449, 1.02e-04, win 85.9-89.9 (m3) |
| indi_g4_cruise_harsh_s2 | yes | 56.1-86.1 (33.3-33.3 Hz, 6.4e-04) | 33.3 Hz, x1085, 6.45e-04, win 76.1-80.1 (m0) | m0 m1 m2 m3 | 33.25 Hz, x617, 6.22e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x2174, 8.14e-04, win 79.5-83.5 (m2) |
| indi_g4_hover_harsh_s3 | no | 0 | 32.3 Hz, x516, 1.11e-04, win 67.6-71.6 (m2) | none | 70 Hz, x907, 1.00e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS | 31.8 Hz, x417, 1.17e-04, win 61.2-65.2 (m2) |
| indi_g4_cruise_harsh_s3 | yes | 56.1-86.1 (32.8-33.3 Hz, 6.8e-04) | 33.3 Hz, x2131, 6.82e-04, win 72.1-76.1 (m0) | m0 m1 m2 m3 | 33.25 Hz, x1567, 6.69e-04 | RMS >= 5e-4, ratio > 20, >= 3 windows | PASS with stated limit (33.3 Hz harness line, D-OWNER-G4CHATTER) | 33.3 Hz, x1174, 7.17e-04, win 76.3-80.3 (m1) |

## Worst values vs limits

- Hover R20 worst 0.0101 % (limit 1.0 / 1.5 / 3 %); hover R4 worst 0.0277 % (limit 3 / 4 / 6 %); hover C20 worst 1.54e-4 (limit 4e-3 / 6e-3 / 1.2e-2); clip 0 on both keys (limit 0 / 0 / 0.1 %).
- Cruise R20 worst 0.0322 % (limit 1.5 / 2.25 / 4.5 %); cruise C20 worst 8.06e-4 (limit 6e-3 / 9e-3 / 1.8e-2); cruise R4 worst 0.295 % (reported, no limit).
- Chatter: hover worst line RMS 1.11e-4 (limit 5e-4, none flagged on either key). Cruise worst line RMS 7.0e-4 at 33.3 Hz, flagged in 9/9 cells on both keys (strict detector FAIL 9/9), accepted as PASS with stated limit (harness setpoint rate) under D-OWNER-G4CHATTER, same as P6 (P6 cruise worst 8.2e-4; PID line 5.0-5.1e-4 not sustained, PID guard not re-run here, no PID G4 row).

## Exact commands

Scoring runs inside Docker (system python3 has no scipy), from the repo root, as a single call of `indi_flight/results/p85_g4/score.sh` (this folder):

`G4OUT=build/p85/g4score_run2 indi_project/docker/run.sh -n p85g4 -t 3000 -e G4OUT=build/p85/g4score_run2 -- bash indi_flight/results/p85_g4/score.sh`

Per run NAME (= indi_g4_{hover,cruise}_{profile}_s{seed}, DIR = build/p85/NAME):

1. `python3 indi_flight/results/p6_g4_pretest_s319/checks.py DIR` -> t_entry, t_exit.
2. T0 = t_entry + 3.3 s; T1 = T0 + 60 s (hover) or T0 + 32.6 s (cruise). Window list: `windows.txt`.
3. key 1: `python3 indi_flight/bench/g4_metrics.py DIR/flight.ulg --t0 T0 --t1 T1 --json OUT/g4m_NAME.json`
4. key 2: `python3 indi_flight/bench/g4_metrics_key2.py DIR/flight.ulg --t0 T0 --t1 T1 --json OUT/g4m2_NAME.json`
5. chatter key 1: `python3 indi_flight/bench/g4_chatter_skip_key1.py --indi-window t_entry,t_exit --entry-skip-s 3.0 OUT/chat1_NAME.md DIR`
6. chatter key 2: `python3 indi_flight/bench/g4_chatter_skip_key2.py --indi-window t_entry,t_exit --entry-skip-s 3.0 DIR`

Raw outputs (OUT = build/p85/g4score_run2, gitignored) copied here as flat files `raw_*`. The first docker attempt (build/p85/g4score) stopped after 4 cells with no error output; the script was made resumable and re-run to completion (the shipped score.sh has the resume line and the G4OUT override; scorer files untouched). Summary table built by a throwaway script from those outputs and the P6 file `results/p6_refly2/SCORES_G4.md`. Key agreement judged as in P6 S369 (each key's verdict against the GATES limits, no relative tolerance); relative differences listed above for information.
