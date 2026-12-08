# P6 results inventory (fact base for report v2)

Built 2026-12-07 from `PLAN.tsv` rows `P6.*`, `design/pr_review/MODE_GATE_AMENDMENTS.md`, the "Decided under the 2026-12-05 directive"
digest in `QUESTIONS.md`, and the cited evidence files. Paths are relative to `indi_flight/`. No log was re-scored.

**Which value is final.** Final = frozen config D-FREEZE-0986b4b7 (binary sha 0986b4b7, K_R=K_P 8.5 (K_Y 10, firmware default), ACT_TC 0.033, W_MAX 2700,
attitude P 6.5/6.5/2.8), flown in `results/p6_refly2/` (REFLY2). Where a REFLY2 leaf exists it supersedes the earlier
`p6_refly_frozen_s337` / s341 / s343 value (those were K 8.5 on binary 356c9d3a). Old values are kept in the "earlier" column text.
"Both keys" = two independent scorers agree. The limits come from the SCORES files, which quote GATES.md; the amended rows are in
MODE_GATE_AMENDMENTS.md (no threshold lowered).

Decision ids: D-OWNER-K-RESPONSIVE (K 8.5, highest K with PM >= 45), D-OWNER-ACTC-TUNE, D-OWNER-G4CHATTER, D-OWNER-Q48, D-OWNER-Q49,
D-OWNER-Q56, D-AUTO-A-* (shared PID failure -> NOT PASSED), D-AUTO-B-* (scorer conformance), D-AUTO-C-* (precedent).

## G2 loop margins and steps

Limits: GM >= 6 dB, PM >= 45 deg, DM >= 2 control periods (2.5 / 5 / 7.5 ms at 800 / 400 / 267 Hz). Step roll/pitch (Q55 A metric): overshoot
<= 5 %, 2 % settle <= 450 ms. Step yaw 45 deg: overshoot <= 5 %, settle <= 1350 ms. Amendment: G2 attitude row is scored at the
acceleration input (no break point in INDI mode); acceleration cells need cross-check -c/a vs F within 1.5 dB / 10 deg.

| leaf | what was tested | limit | INDI (final, REFLY2) | PID | verdict | decision | evidence |
|---|---|---|---|---|---|---|---|
| P6.G2.RATE | Rate loop margins, roll/pitch/yaw, multisine, 15 cells (800/400/267 Hz, 2 seeds) | GM 6 dB, PM 45 deg | 15/15 PASS both keys. Worst PM 46.24 deg (key 1) / 46.23 deg (key 2), roll_800hz_s2. Roll/pitch PM 46.24-46.99 deg, GM 9.10-10.87 dB, DM 24.04-29.90 ms. Yaw PM 49.86-52.00 deg, GM 10.66-11.49 dB, DM 25.01-31.80 ms. Keys agree within 0.2 dB / 0.2 deg / 0.2 ms | Old config, 800 Hz roll/pitch: PM 40.86 (roll), 42.06 (pitch) deg, GM 8.87 / 9.45 dB, flagged invalid; INDI same cells then PM 43.44 / 43.40 | PASS (both keys) | D-OWNER-K-RESPONSIVE, D-OWNER-ACTC-TUNE, D-AUTO-B-G2RATEYAW, D-AUTO-C-G2RATECOH, D-AUTO-B-HOLEREPORT | `results/p6_refly2/SCORES_RATE.md` (s337 earlier: 15/15, worst PM 46.19 deg: `results/p6_refly_frozen_s337/SCORES_G2_G4.md`; PID: `results/p6_g2_rate_pid_s333/README.md`) |
| P6.G2.ATT | Attitude row as amended, scored by the xy acceleration-input cells | PM 45 deg | xy PM 30.51-32.84 deg on all 7 cells (4 valid: x s3 30.89, x amp2 31.03, y s1 30.51, y s2 31.87); GM 7.54-8.12 dB (plateau 7.17-7.94), DM 208.6-229.8 ms. Earlier (S341, binary 356c9d3a): PM 30.5-33.9 deg on 4 valid cells | none (no accel-input break in the stock stack) | NOT PASSED | D-OWNER-K-RESPONSIVE (trade-off accepted, K 8.5) | `results/p6_refly2/SCORES_ACCEL.md` (earlier: `results/p6_g2_accel_xy_s341/README.md`) |
| P6.G2.ACCEL | Whole outer chain, acceleration input, z and xy axes | GM 6 dB, PM 45 deg, cross-check 1.5 dB / 10 deg | xy: NOT PASSED, PM 30.51-32.84 deg (valid cells 30.51-31.87), GM >= 7.17 dB, DM >= 208 ms. z: 3/4 valid cells PASS (PM 60.47-62.92 deg, GM 16.11-16.44 dB plateau/classic, DM 244.6-260.5 ms); z amp1 s2 INVALID (cross-check phase 10.3 deg > 10). Row needs all cells valid -> NOT PASSED as written | none | NOT PASSED | D-AUTO-B-G2ACCELZ (Q51), Q42 B | `results/p6_refly2/SCORES_ACCEL.md` (earlier z s335: 2 of 4 valid; xy s341) |
| P6.G2.ACCEL_INV | Is the 8 Hz c->a peak real (d = 0 sine) | investigation | Peak REAL: abs(a/c) 5.5-7.6 at 8 Hz, 9.0 at 8.5 Hz; truth equals firmware a within 1 % (6.32 vs 6.32 at 8 Hz); c->a gain 1.0-1.4 up to 4 Hz | none | not a gate (DONE, investigation) | Q42 B | `results/p6_g2_accel_inv_s304/README.md` |
| P6.G2.STEP_RP | Roll/pitch 15 deg acceleration step (a_sp 2.628 m/s2), 6 cells | OS <= 5 %, settle <= 450 ms | 6/6 never settle. Steady accel gap 7.97-9.42 % (limit band 2 %), overshoot 3.87-6.23 % (> 5 % on roll s1 5.15, pitch s1 5.66, s2 5.17, s3 6.23). Both keys agree 6/6. Earlier (s343): gap 9.0-10.2 %, OS 3.57-5.66 % | none | NOT PASSED (both keys) | Q55 A | `results/p6_refly2/SCORES_STEP.md` (earlier: `results/p6_g2_step_rp_s343/STEP_RP_KEY2.md`) |
| P6.G2.STEP_YAW | Yaw 45 deg step, 3 cells | OS <= 5 %, settle <= 1350 ms | 3/3 PASS both keys. Est OS 0-0.06 %, est settle 1008.75-1058.75 ms, truth OS 0 %. Truth settle 1278.75-2496.25 ms (reported only) | none | PASS (both keys) | D-AUTO-B-G2STEPYAW | `results/p6_refly2/SCORES_STEP.md` (earlier: OS 0.18-0.21 %, settle 999-1035 ms) |

G2 row not flown in P6: G2 "model-only path" and G2 velocity/position rows were dropped or merged into the accel row by the amendments
(no PLAN leaf).

## G3 robustness campaign

Pass rule: 0 LOC, 0 sustained oscillation, items 3-5 met in every valid run, no quota (Q27 item 5). Item 6 dropped. PID60 is reported only.

| leaf | what was tested | limit | INDI value(s) | PID value(s) | verdict | decision | evidence |
|---|---|---|---|---|---|---|---|
| P6.G3.PRE | Pre-test, 19 flights (A-70 set-up fixed) | items 1-5 | 1/19 pass (run 19). Item 4 horizontal RMS 0.58-0.65 m (> 0.5) on 12 runs; run 007 x_weak LOC (tilt 171.3 deg, excursion 92.384 m); runs 016/017/018 item 2 fail | n/a | pre-test only, no gate verdict | D-AUTO-C-G3ITEM2 | `results/p6_g3_pre/README.md` |
| P6.G3.WIND_PID | PID flies 8 m/s + 12 m/s gust corner once (O-13) | corner flyable | n/a | PID: tilt 8.5 deg, xy 0.30 m, no saturation (one seed, +x only; CdA 0.012 m2 scaled from x500) | reported (PID corner flies: yes) | none | `results/g3_wind_corner_pid_s293/README.md` |
| P6.G3.B150 | 150 INDI draws, items 1-5, frozen 0986b4b7, wind 0-8 / gust 12 | zero failing item in a valid run | 150 scored, 29 early-exit draws. Item 1: 146/4 fail (draws 58, 70, 103, 140, all early-exit). Item 2: 19 fail (key1 18, key2 15, 5 key disagreements 10, 34, 74, 82, 88 counted FAIL). Item 3: 121/0 PASS. Item 4: 19 fail. Item 5: 21 fail. 52 draws fail at least one item; 73 non-early-exit draws pass all | see PID60 | NOT PASSED | D-AUTO-B-G3EXIT, D-AUTO-B-G3NAVSKIP, D-AUTO-C-G3ITEM2KEYS | `results/p6_g3_b150/SCORES_P6_G3.md`, `results/p6_g3_b150/TALLY_FINAL.md` |
| P6.G3.PID60 | Stock PID on the same seeds 0-59 | reported, not a pass condition | n/a | Item 1: 0 fail. Item 2: 1 (draw 21, key disagreement). Item 3: 1 (draw 44). Item 4: 60/60 (known PID guard). Item 5: 0. INDI-only fails on draws 0-59: item 1 draw 58; item 2 draws 3, 10, 30, 34; item 5 draws 12, 18, 26, 36, 46, 47, 49; shared: item 4 draws 24, 28, 32, 47 | reported | none | same two files |

## G4 command effort and chatter

Limits (hover R20 / R4 / C20 / clip; cruise R20 / C20 / clip): quiet 1.0 % / 3 % / 0.004 / 0 and 1.5 % / 0.006 / 0; typical 1.5 % / 4 % / 0.006 / 0
and 2.25 % / 0.009 / 0; harsh 3 % / 6 % / 0.012 / 0.1 % and 4.5 % / 0.018 / 0.1 %. Chatter: no sustained line 20-100 Hz, PID guard.

| leaf | what was tested | limit | INDI value(s) | PID value(s) | verdict | decision | evidence |
|---|---|---|---|---|---|---|---|
| P6.G4.PROFILES (final: P6.REFLY2.G4) | Hover 60 s and cruise lemniscate, 3 noise profiles, 3 seeds = 18 cells | table above | 18/18 PASS both keys. Worst cruise R20 0.03737 % (quiet s3), worst R4 0.2479 % (cruise harsh s2), worst C20 9.369e-4 (cruise quiet s3, limit 0.006), clip 0 on all. Earlier (s337): worst R20 0.0375 %, R4 0.34 %, C20 9.4e-4 | n/a | PASS (both keys) | D-AUTO-C-G4AGREE | `results/p6_refly2/SCORES_G4.md` (earlier: `results/p6_refly_frozen_s337/SCORES_G2_G4.md`, `results/p6_g4_s320/SCORES.md`) |
| P6.G4.CHATTER (final: P6.REFLY2.G4) | Command chatter detector with PID guard, 9 hover + 9 cruise | no sustained line 20-100 Hz | Hover 9/9 PASS both keys. Cruise flagged 9/9 on the 33.3 Hz line (RMS 7.0e-4 to 8.2e-4), traced to the harness setpoint stream (S346 probe: 33.3 Hz line 5.8e-4 -> 8e-5 at a 50 Hz stream, 50 Hz component 2.7e-4 not flagged, one seed) | PID guard line 20.3 Hz RMS 5.82e-4 (cruise harsh s1); PID 33 Hz line 4.96e-4 | PASS with stated limit (harness setpoint rate); strict scoring was NOT PASSED 9/9 | D-OWNER-G4CHATTER (supersedes D-AUTO-A-G4CHATTER) | `results/p6_refly2/SCORES_G4.md`, `results/p6_g4_s320/CHATTER_SCORES.md` |

## G5 integration rows and N rows

| leaf | what was tested | limit | INDI (final) | PID | verdict | decision | evidence |
|---|---|---|---|---|---|---|---|
| P6.G5.2 | Velocity steps in INDI, 3 seeds | z OS <= 0.3 m, x OS <= 0.5 m, settle <= 4 s | REFLY2: 2/3 both keys. Seed 1 x settle 4.06 s (key 2 4.059 s) > 4 s; x OS 0.042 m; s2 0.66 s, s3 0.04 s. Earlier s337 (356c9d3a): PASS 3/3, s1 3.06 s; old 0.137 binary s1 4.20 s FAILED | s1 x settle 4.30 s (key 2 4.301 s), x OS 0.104 m, z OS 0.026 m: FAIL too | NOT PASSED (REFLY2 final) | D-AUTO-A-G52 | `results/p6_refly2/SCORES_G5A.md`, `results/p6_refly2/G52_PID_REF.md` (earlier: `results/p6_refly_frozen_s337/SCORES_G5_N.md`) |
| P6.G5.3H | Hold in wind, 3 seeds | RMS <= 0.3 m | REFLY2: 3/3 both keys, RMS 0.062-0.083 m, max 0.118-0.139 m. Earlier: RMS 0.050-0.058 m | n/a | PASS (both keys) | none | `results/p6_refly2/SCORES_G5A.md` |
| P6.G5.3M | 4-waypoint mission as trajectory setpoints | waypoint <= 1.0 m, vmax <= 5.5 m/s | REFLY2: 3/3 both keys, worst waypoint 0.013-0.061 m, vmax 5.267-5.281 m/s | n/a | PASS (both keys) | none | `results/p6_refly2/SCORES_G5A.md` |
| P6.G5.5 | Offboard-style trajectories o1-o7 and velocity step, 3 seeds | H <= 0.5 m (o2 0.5685), V <= 0.3 m | REFLY2: 24/24 both keys. o1-o4, o7: H 0.214-0.235 m; o5/o6 H 0.031-0.059 m; max V 0.096 m; vel step rms3 max 0.012, dz max 0.058 m (key 1, REFLY2 table). Earlier: max H 0.239 m, V 0.105 m | n/a | PASS (both keys) | none | `results/p6_refly2/SCORES_G5A.md` |
| P6.G5.7 | 10-edge mode-switch sequence | thrust step <= 20 % hover, tilt jump <= 5 deg, speed >= 1.5 m/s on P->I edges, no LOC | REFLY2: 3/3 both keys, thrust step 1.2-2.8 %, tilt jump 1.25-1.37 deg, entry speed 1.65-1.67 m/s. Earlier (s327, 4/4): worst tilt jump 1.05 deg, thrust 8.6 % | n/a | PASS (both keys) | D-AUTO-B-G57 | `results/p6_refly2/SCORES_G5B.md` (earlier: `results/p6_g5_7_s327/SCORES_S334.md`) |
| P6.G5.8 | RC loss and link loss from INDI | failsafe exit <= 1 s after timeout, excursion <= 1 m, no LOC | rc 3/3 PASS. Link 3/3 PASS both keys on the Q48 reference (rise of `gcs_connection_lost`, exit 0.010 s). Old last-heartbeat reference: 1/3 (1.014, 1.013 s, 13-14 ms over, 1 Hz telemetry sample phase), kept as information | n/a | PASS (both keys) | D-OWNER-Q48 | `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.9K | Kill in flight | motors 0 within one command period | 3/3 PASS, outputs 0 at 0.00 ms; key 2 NOT COMPUTED (v1 topic absent), single scorer pair | n/a | PASS (single scorer pair) | none | `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.9R | Re-arm | first second <= 5 %, N1 re-entry thr <= 10 %, tilt <= 5 deg, dip <= 0.3 m | 3/3 PASS: first second 0.00-0.01 %; re-entry thr 0.01-0.75 %, tilt 0.000-0.029 deg, dip <= 0.0044 m; G5.9b/9d NOT COMPUTED (v1 topics) | n/a | PASS (single scorer pair) | none | `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.10 | Saturation step part | all motors >= 0.99 for >= 1 s | INVALID: 0.054 s in INDI (all motors >= 0.99) | 0 s | SKIPPED (covered by G3 C3 per amendment) | none | `results/p6_g5_10_s311/README.md` |
| P6.G5.11 | EKF reset in hold (yaw, xy) | xy excursion <= 0.5 m; key 2 tilt jump <= 1 deg | REFLY2: yaw PASS 3/3. xy FAIL 3/3 both keys: tilt jump 8.67-9.30 deg, excursion 0.985-1.118 m. Pre-test (s342, param3 0.05): INDI 0.771 m / 1.14 deg | Stock Hold 0.530 m / 9.80 deg (same pre-test) | NOT PASSED as written (test defect, both stacks) | D-OWNER-Q49 fallback B (D-Q49-FALLBACK-B) | `results/p6_refly2/SCORES_G5B.md`, `results/p6_g5_11_q49_s342/README.md` |
| P6.G5.N1 | Bumpless entry | thrust <= 10 %, tilt <= 5 deg, dip <= 0.3 m | REFLY2 moving entry 3/3 PASS: thrust 0.20-0.37 %, tilt 0.84-0.93 deg, dip 0.063-0.075 m; hover and fs entries 3/3. s337 on old binary: FAIL 0/3 (14.9-15.1 %). Stop distance (reported): mean first-below 1.377 -> 1.270 m (-7.8 %) | n/a | PASS | D-OWNER-Q56 | `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.N2 | Entry refused (rpm frozen / lost / landed) | nav never INDI, 0 module output, refusal logged | REFLY2 9/9 PASS. Frozen case valid only while commands vary (calm hover not detected: stated limit) | n/a | PASS | Q41 A | `results/p6_refly2/SCORES_G5B.md`, `results/p6_g5_n2_s297/README.md` |
| P6.G5.N3 | Stale setpoint hold | engaged <= 1 s, hold RMS <= 0.3 m, tilt <= 50 deg | REFLY2 6/6 PASS; B max horizontal deviation 0.39-0.41 m reported only | n/a | PASS | none | `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.N4 | Exit silence | thrust <= 20 %, tilt <= 5 deg, publisher ratio <= 1.1, hole report | Edges 9/9 PASS. s337: thrust <= 3.11 %, tilt <= 0.23 deg, ratio <= 1.0. REFLY2 hole_report FAIL on hover2 and move1 (controller holes 271 / 281 ms, 1.04 / 1.08 % missing vs 0.1 %) | n/a | PASS on edges; hole re-fly status unresolved (see Unverified) | none | `results/p6_refly_frozen_s337/SCORES_G5_N.md`, `results/p6_refly2/SCORES_G5B.md` |
| P6.G5.N5 | Stock regression with INDI never entered | overshoot <= 0.5, bounce <= 0.3, vz <= 0.8, tilt <= 10, re-lift <= 0.15, RTL err <= 1 | REFLY2 3/3 PASS, never entered | n/a | PASS (single scorer pair) | none | `results/p6_refly2/SCORES_G5B.md` |

## Other P6 rows (not gate verdicts)

| leaf | what | result | evidence |
|---|---|---|---|
| P6.S1 | Scorer N1 entry / N4 exit edges, two keys | DONE; re-check 0 BLOCKER / 0 MAJOR, 2 MINOR; harness must confirm source == truth | `results/scorers_s290/N1_TILT_RECHECK.md` |
| P6.S2 | Scorer G5 stack validity and N2, two keys | DONE; 2 BLOCKER + 3 MAJOR closed; N2 untested on a real refusal at that time | `results/scorers_s290/G5SV_N2_RECHECK.md` |
| P6.S3 | Scorer G2 acceleration-input cell, two keys | DONE; F1 closed, no new BLOCKER/MAJOR | `results/p6s3_scorer_key2_s294/F1_KEY2.md` |
| P6.S4 | Scorer N3 stale hold, two keys | DONE; F-1..F-3 closed, F-4 partly (truth >= 50 Hz or INVALID) | `results/scorers_s291/N3_RECHECK.md` |
| P6.PRE | Pre-test on pr/indi-control, 1 flight | DONE; all checks PASS (entry thrust 0.33 %, exit 3.57 %; tilt 0.023 / 0.006 deg; esc 742 Hz) | `results/p6_pretest_s294/README.md` |
| P6.FW.KILL, P6.FW.ENTRY | Firmware: kill/disarm reset (Q45 B); rate-limited acceleration demand at entry (Q56 B, J 30) | DONE, key 2 AGREES | `results/p6_fw_kill_s302/KEY2.md`, `results/p6_fw_entry_s347/SEED_KEY2.md` |
| P6.FW.Q57LIT, GAP, GAP.CODE1, GAP.CODE2, GAP.KEY2, GAP.PROBE007 | Allocator command/output gap remover for a weak motor (Q57): literature, code, 27/27 gtest, key 2 AGREES WITH MINORS, probe draw 007 (no LOC at tau_g 0.2/0.3; g_0 0.701, others 1.002; items 4-5 fail, values not extracted) | DONE | `design/q57_literature.md`, `results/p6_fw_gap_code1/CODE1.md`, `results/p6_fw_gap_code2/KEY2.md`, `results/p6_fw_gap_probe007/README.md` |
| P6.REFLY2, .DIFF, .FREEZE | Re-fly on the Q56+Q57 binary; defaults diff; freeze D-FREEZE-0986b4b7 (flown = shipped 16/16, 36 MC_INDI_* params compared, 0 unallowed mismatches) | DONE | `results/p6_refly2/FREEZE_CHECK.md`, `results/p6_refly2/DEFAULTS_DIFF.md` |
| P6.REFLY2.RATE, .ACCEL, .STEP, .G4, .G5A, .G5B | Scoring leaves; they carry the G2/G4/G5 values above (PLAN state FAILED for ACCEL, STEP, G5A, G5B) | see gate tables | `results/p6_refly2/SCORES_*.md` |

## Counts (final values; REFLY2 supersedes earlier)

| gate | PASS | NOT PASSED | SKIPPED | reported / not a verdict |
|---|---|---|---|---|
| G2 (RATE, ATT, ACCEL, STEP_RP, STEP_YAW) | 2 (RATE, STEP_YAW) | 3 (ATT, ACCEL, STEP_RP) | 0 | ACCEL_INV (investigation) |
| G3 | 0 | 1 (B150) | 0 | 3 (PRE 1/19, WIND_PID, PID60) |
| G4 | 2 (PROFILES, CHATTER with stated limit) | 0 | 0 | 0 |
| G5 incl. N rows | 12 (3H, 3M, 5, 7, 8, 9K, 9R, N1, N2, N3, N4 on edges, N5) | 2 (G5.2, G5.11) | 1 (G5.10) | 0 |
| Other P6 rows | n/a | n/a | n/a | 4 scorer leaves, PRE, 6 FW.GAP leaves, 2 FW leaves, 4 REFLY2 process leaves |

Totals: PASS 16, NOT PASSED 6, SKIPPED 1 (gate leaves). With strict G4 chatter scoring the PASS count would be 15 and NOT PASSED 7.

## Unverified

1. **G5.2 verdict conflict.** PLAN row `P6.G5.2` still says "PASS 3/3 both keys" (s337, binary 356c9d3a); REFLY2 `SCORES_G5A.md` says FAIL 2/3 both keys (s1 x settle 4.06 s). I used REFLY2 (D-AUTO-A-G52). The PLAN row text was not updated.
2. **G5.7, G5.3H, G5.3M, G5.5 numbers.** PLAN rows quote older runs (G5.7 4/4 on s327, tilt 1.05 deg, thrust 8.6 %; G5.3 on the 0.137 binary). REFLY2 values differ and are used here. G5.7 REFLY2 has 3 seeds, not 4.
3. **N4 hole re-fly.** `SCORES_G5B.md` calls N4 "FAIL pending re-fly" (hole_report FAIL on hover2, move1); PLAN P6.G5.N4 cites the s337 file (edges 9/9, "all hole reports pass" after S341). I found no REFLY2 N4 re-fly record. I counted N4 PASS on edges only.
4. **G5.11 numbers.** REFLY2 xy excursion 0.985-1.118 m / tilt 8.67-9.30 deg versus the s342 pre-test INDI 0.771 m / 1.14 deg; different test settings (param3 0.05 in s342). The limit also differs: MODE_GATE_AMENDMENTS says "xy 1 m, yaw 5 deg", the scorers use 0.5 m (key 2 adds tilt jump <= 1 deg). I did not find the line that changed it.
5. **G2.RATE PID values.** Only the old-config PID cells (PM 40.86 / 42.06 deg) were found; "PID 40.8/42.1" in the digest matches. PID cells were not re-flown on the frozen config. No PID analogue exists for G2.ACCEL/ATT.
6. **G2.ACCEL, G2.ACCEL xy are single-scorer.** No independent second accel scorer exists (`SCORES_ACCEL.md`); the "two keys" are a code review of the one scorer.
7. **G4 key agreement.** 14 of 18 cells differ by more than 2 % between keys at the noise floor (e.g. hover_quiet_s1 R20 -6.6 %); both pass on limits, judged per D-AUTO-C-G4AGREE.
8. **G4.PROFILES PLAN row** cites worst R4 0.34 % (s337); REFLY2 worst R4 is 0.2479 %. I reported the REFLY2 value as final.
9. **G3.B150 item 2 and key disagreements** (draws 10, 34, 74, 82, 88) are counted FAIL by rule, not adjudicated; item-2 land-entry lines untabled for most draws (`SCORES_P6_G3.md`). Draws 103 and 140 item-1 fails were not investigated. Item 2 failing-draw count: 19 combined, 18 key 1, 15 key 2.
10. **G5.9K/9R key 2** NOT COMPUTED (v1 topic crash); G5.9b and G5.9d not computed. G5.10 cause (scorer span property) not fixed; skipped by amendment.
11. **G3.WIND_PID** CdA 0.012 m2 is an unverified assumption, one seed, +x only (README).
12. **FW.GAP.PROBE007** items 4-5 values "not extracted" (PLAN note); not available.
13. **G5.8 wording:** `SCORES_G5_N.md` (s337) lines still word link on Q47 C; PLAN and REFLY2 use Q48. Wording only (digest).
14. STATE.md line 15 says P6 rows are final with no re-fly; I did not check whether anything after S397 changed a verdict.

## Settled before P7.4 (S397-S398)

- Item 3: N4 holes settled by D-AUTO-C-N4HOLES (only indi_control_status gaps, GATES topics < 0.1 %): N4 PASS.
  The v2 limits chapter mentions the status-topic gaps.
- Item 4: no conflict. "xy 1 m, yaw 5 deg" in MODE_GATE_AMENDMENTS is the injected reset size (GATES G5.11 test column:
  "EKF xy reset 1 m, z 0.5 m, yaw 5 deg during hold"). The pass limit is a truth excursion <= 0.5 m (GATES G5.11 row and
  the Q12 B note). G5.11 xy NOT PASSED: 0.985-1.118 m > 0.5 m. v2 states the reset size and the 0.5 m limit.
- Item 1: use FAILED (PLAN P6.G5.2 corrected S397, D-AUTO-A-G52).
