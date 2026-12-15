# S483 P12.M pre-test on pr/indi-control 559856b9ab

Verdict: **FLIES** (3 of 3 flights: no loss of control, land, disarm).

## Build
- Worktree /tmp/indi_pr_control, branch pr/indi-control, HEAD 559856b9ab63ef51db6caa2514d9fdd367b8ea75 (clean).
- Command: `indi_flight/bench/run_wt_control.sh -n p12mbuild -t 2300 -- "cd /tmp/indi_pr_control && ninja -C build/px4_sitl_indi"` (717 steps, rc 0).
- Binary build/px4_sitl_indi/bin/px4 sha256 1bf59b0e43bdea6e19dbae3c2ddb8e4808b473f6a66e3318424e6a26efa224c5 (stale one was eef0cb6f...).

## Commands (runner bench/run_wt_control.sh, `-e PX4_INDI_BUILD=/tmp/indi_pr_control/build/px4_sitl_indi`, nominal plant, seed 1; drivers set SIM_GZ_GPS_DLY 110 and SENS_GNSS0_DELAY 110 themselves; helper /tmp/p12m_fly.sh, raw logs build/p12m/<cell>/)
- a: `python3 indi_flight/results/p6_g4_pretest_s319/drive.py hover quiet 1 <rel build/p12m/indi_g4_hover_quiet_s1>` (take-off, 60 s INDI hold, land)
- b: `run_wt_control.sh -n p12m_indi_g2rate_roll_800hz_s1 -t 150 -e PX4_INDI_BUILD=... -- python3 indi_flight/results/p6_g2_rate_s329/drive.py 4 /home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p12m/indi_g2rate_roll_800hz_s1 1 roll 10 0.003 800`
- c: `python3 indi_flight/results/p6_g4_pretest_s319/drive.py cruise quiet 1 <rel build/p12m/indi_g4_cruise_quiet_s1>` (o1 lemniscate, 4 laps)
- Scorer for b: `/usr/bin/python3 indi_flight/bench/g2_rate_cell.py build/p12m/indi_g2rate_roll_800hz_s1 --axis roll --rate-hz 800 --out-json ...` (metrics file in this folder).
- Other numbers: ad hoc pyulog script (/tmp/p12m_score.py, not committed) over the INDI window (nav_state 23, hover rate RMS excludes the first 3 s). Rate RMS is of vehicle_angular_velocity.

## Results
| flight | flies / lands / disarms | INDI window | max tilt (est/truth) | rate RMS x/y/z rad/s | motor pinned 0 or 1 > 0.2 s | saturated / thrust_unachieved | note |
|---|---|---|---|---|---|---|---|
| a G4 hover quiet s1 | yes / yes / yes (armed 32.0 to 147.6 s) | 62.2-131.1 s | 0.5 / 0.6 deg | 0.0089 / 0.0070 / 0.0010 | none (longest 0 s) | 0 / 0 | outputs_published 100 % |
| b G2 rate roll 800 Hz s1 | yes / yes / yes (30.0 to 125.4 s) | 61.7-109.7 s | 10.4 / 10.4 deg | 0.522 (injection) / 0.0066 / 0.0012 | none | 0 / 0 | scorer VALID, PASS: PM 51.63 deg, GM 8.73 dB, DM 37.8 ms, hole report PASS, no flags |
| c G4 cruise quiet s1 (lemniscate) | yes / yes / yes (32.0 to 122.2 s) | 61.8-105.6 s | 43.2 / 43.2 deg | 0.217 / 0.694 / 0.179 | none | 0 / 0 | |

## Comparison to ba446c3a
- G2 rate roll 800 s1 (p98 g2g4_refly SCORES_R4_G2RATE.md line 14): PM 45.33, GM 10.70 dB, DM 24.1 ms (hole report FAIL there on sim topics); now PM 51.63, GM 8.73, DM 37.8 ms, hole report PASS. All gates (PM >= 45, GM >= 6, DM >= 2.5 ms) pass; GM is 2 dB lower, PM and DM higher.
- Cruise tilt 43.2 deg is in line with the p98_pretest G3 pre-test values (42.7 to 43.5 deg). The old README has no max-tilt or pinned-motor value for hover/cruise quiet, and the G4 profile metrics (R20/R4/C20) were NOT computed here: g4_metrics.py needs scipy, absent from /usr/bin/python3 (needs docker). Hover rate RMS above is therefore not directly comparable to the G4 R20 values (0.0028 old).

## G2 injection signals
Logged in flight b: disturbance.csv/.log/trigger (injection 30 s window), esc_status instances 0 and 1 (about 800 Hz), actuator_motors 800 Hz, vehicle_angular_velocity 800 Hz, indi_control_status, vehicle_attitude. Margin scorer ran with c_source measured (esc_status rpm x B), 0 bad ESC samples, coherence min 0.996, leak 0.014. Not compared byte-for-byte with the S473 logs (not located); all the signals the scorer needs are present.
