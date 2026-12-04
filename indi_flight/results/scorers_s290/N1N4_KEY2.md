Independent review of commit 22bdd40fae: indi_flight/bench/n1n4_edges.py and bench/tests/test_n1n4_edges.py (N1 bumpless entry, N4 exit silence). Reviewer 2, written before reading the author's notes (N1N4_KEY1.md was not opened).

Spec used: MODE_GATE_AMENDMENTS.md rows N1, N4; conventions of bench/g57_check.py. Module source: /tmp/indi_pr_control/src/modules/mc_indi_control (McIndiControl.cpp). Scratch code: /tmp/claude-1001/-home-ahugo-Documents-Drotek-Codes-PX4-Indi/58b7f4f5-47aa-4569-8aeb-a1ac65b25a27/scratchpad/hand.py

## Verdict

NOT READY to score gate rows. Two BLOCKER-class holes (NaN or missing data reads as PASS) and two MAJOR holes (a skipped edge is silently ignored; the tilt-jump gate false-fails any legitimate braking entry and does not gate the later window at hover). The arithmetic itself is right: all numbers reproduce by hand, the thrust measure is valid, and the silence proxy works. After findings B1, B2, M1, M2 are fixed it is usable for the S287-type hover entry/exit rows.

## BLOCKER

B1. NaN altitude gives dip PASS. n1n4_edges.py:139 `return float(max(0.0, ref - h[w].min()))`: Python `max(0.0, nan)` returns 0.0. Reproduced with the synthetic fixture (truth z NaN for 1 s after entry): dip_m 0.0, h_min_m nan, verdict PASS. Same hole for LOC: line 129 `(tilt >= 80) or (h0 > 0.5 and low < 0.2)` is False for NaN, and line 211 puts `float(loc)` (0.0, finite) into the criteria, so the bad_data test at line 220 never sees it. Fix: `d = ref - h[w].min(); return d if not np.isfinite(d) else max(0.0, d)`; in `_loc` return loc=None and make crit["no_loc"] value NaN when tilt or low is NaN (or either input array holds a non-finite value in the window), so it becomes NOT-COMPUTED.

B2. Truncated or gapped truth passes LOC. `_loc` only needs one sample in [e, t_stop). With truth pos/att cut at e+0.5 s (status and motors continue) the synthetic run gives PASS with a 0.5 s LOC window instead of 5 s. A log that ends or loses the truth topic 0.5 s after the entry would score N1 PASS even if the vehicle crashed afterwards. Fix: require truth coverage of the window (first sample within 20 ms of e, last within 20 ms of t_stop, max gap < 50 ms, else NOT-COMPUTED); same for the dip window [e, e+1] (`_dip` only checks `w.any()`).

## MAJOR

M1. Skipped edges never affect the verdict (n1n4_edges.py:94-95, 224-225). Only a log with zero scored edges gives NOT-COMPUTED. Reproduced: INDI status samples removed for the first second after entry, the entry is "skipped (module not active)", the exit is scored, overall PASS. A real entry in which nav_state became 23 but the module never published (crash, not-ready, silent module) is exactly an N1 FAIL, not a skip. Only the disarm fallback (armed -> disarmed, nav_state 23 with the module idle) should be skipped. Fix: also load vehicle_status.arming_state; skip only when disarmed at the edge; any other skipped INDI edge makes the log NOT-COMPUTED (entry: FAIL "module did not start"). README of S287 shows the real case, 104.99 s edge 18->23 at disarm.

M2. Tilt-jump gate at e..e+0.3 is not valid for an entry at 3 m/s and is blind at hover after 0.3 s (n1n4_edges.py:99-109, 205).
  - Evidence on the stock vehicle (results/g5_g57_s139/mode_switch10_s{1,2,3}, the same `_tilt_metrics` applied to the G5.7 edges): at the speed-2.3 m/s edges 2>1 and 2>15, which G5.7 passes with setpoint tilt error 0.2-0.5 deg, the scorer's metric gives 8.1-8.4 deg (later window 8.6-8.8). Edges 1>2 and 15>2 (v 1.0): 9.0-9.2 and 6.2-6.7 deg; 4>2: 5-6.5 deg. All are legitimate attitude change (leveling or braking), all pass G5.7. So a correct INDI entry that brakes from 3 m/s will FAIL (the module publishes no attitude setpoint to compare against, so the G5.7 form is not available).
  - Blind spot: the later window [e+0.3, e+1.0] is only reported. At hover entry (v < 0.5 m/s) any tilt excursion after 0.3 s (the module's first status sample is 0.16 s after the edge, S287 03_01_25) passes unless it reaches LOC 80 deg or a 0.3 m dip.
  - Fix: define the jump as a discontinuity, not an offset from the pre-edge mean. For example, tilt jump = max over the window [e-0.1, e+0.3] of the angle between z(t) and z(t-0.05) minus the same quantity's pre-edge maximum, or deviation from a 2nd-order extrapolation of the pre-edge z track. Additionally gate the full [e, e+1.0] offset against 5 deg when the entry speed is < 0.5 m/s (hover seeds), and report it for the 3 m/s seeds. The owner must confirm the 3 m/s definition (spec says only "tilt jump <= 5 deg"); until then the 3 m/s N1 rows should be marked "metric undefined", not FAIL.

## MINOR

m1. N4 status check is close to tautological (n1n4_edges.py:154; module McIndiControl.cpp:466). `outputs_published = !flag_control_allocation_enabled`, and the commander flips that flag at the edge (03_01_25: flag 1 at 86.75375 = edge time; entry flag 0 at 61.76375, 10 ms after). A module stuck in active would still read outputs_published false and publishMotors (line 439) returns early. So `status_silent` cannot fail unless the module's gate is bypassed; the real evidence is `motors_single_publisher`. Keep it, but say so in the output text and do not count it as a second piece of evidence. Suggest also reporting `status_any_after` (already computed) with mode_active, since a module still running after the exit would show mode_active true.

m2. SILENCE_SKIP = 0.05 s (line 37) hides a module that keeps publishing for < 50 ms after the edge. Injected into the real 03_01_25 log: 800 Hz extra publisher for 40 ms after e: PASS (ratio 1.000, short_dt 0). Everything else I injected is caught (extra 100 Hz, 50 Hz, 10 Hz for 1 s: short_dt 95/48/10; single stray sample at e+0.3: short_dt 1; 800 Hz for 0.2 s: ratio 1.15). Fix: start the window at e+0.005 and base the verdict on short_dt (time-sorted dt < 0.5 nominal, or duplicate stamp) which does not depend on rate; keep 5 ms for one module cycle. Spec says "0 samples after the edge".

m3. Missing topic raises KeyError (load_ulog line 236, 240, 243-244) and exits with code 1, the same code as FAIL. Never PASS, but a driver reading rc will count it as a FAIL. Fix: catch in main, print a NOT-COMPUTED line, return 2.

m4. Thrust step uses 0.1 s means (matches g57_check.py) and so dilutes a short spike: a 20 ms, 40 %-of-hover spike averages to 8 % and passes. Report also the peak |u - pre-mean| over [e, e+0.3] (not gated, or gated at 2x the limit) so a transient shows in the notes.

m5. Float32 quaternions: `arccos` of float32 dot products limits the angle resolution near 0 deg to about 0.02 deg (hand check 0.5047 vs scorer 0.5063 deg). Irrelevant for a 5 deg limit; cast to float64 in `zaxis` for cleanliness.

m6. Entry speed is only reported (`speed_mps`); nothing checks that the 3 seeds contain a hover and a 3 m/s entry. The campaign driver should assert it; or add `--expect-speed hover|fast` that returns NOT-COMPUTED when the measured speed is out of band.

## Question-by-question

1. Thrust measure: correct, no quadratic correction needed. THR_MDL_FAC = 1.0 in the S287 log, but the thrust model is applied in the mixer-module output stage (src/lib/mixer_module/mixer_module.cpp:270, FunctionMotors with `_param_thr_mdl_fac`), after actuator_motors; so actuator_motors.control is in normalized-thrust (linear) space, in both the allocator and the module. Proof from the log 02_56_43: mean(actuator_motors[0..3]) over 50-60 s = 0.13665335, mean(-vehicle_thrust_setpoint.xyz[2]) = 0.13665338 (equal to 1e-7; also 0.11932448 vs 0.11932447 at 97.2-97.5 s). Hover normalization: MPC_THR_HOVER 0.137 vs measured collective 0.13665 (g57_check uses the measured one): 0.26 % relative, i.e. a 10 % limit is 9.97-10.0 %. If someone wrongly applied a quadratic model, the entry step would read 0.057 % instead of 0.306 % (03_01_25) and the exit step 0.23 % instead of 1.26 %; not applicable. Caveat: MPC_THR_HOVER is read from initial_parameters; a later in-flight change (hover thrust estimator) is not seen, and for a vehicle whose hover differs from the parameter the percentages scale by that ratio.

2. N4 silence: see m1, m2. Against the module code: publishMotors is gated by `_control_mode.flag_control_allocation_enabled` (line 439) and runRate is only reached with `_mode_active` (line 578), so a correct module is silent from the edge. The rate/short-dt proxy does detect a second publisher at any rate for the window [e+0.05, e+1.05] (injection test above). It does not distinguish a late final module sample (one gyro cycle) from a stray one; that is acceptable, but `grace` should default to about 5 ms for status, not 0 (the 100 Hz status could land in the 1-2 ms between the commander publishing nav_state and the module reading it; the S287 exits had the last status 8.75 ms and 9 ms before the edge, so no case seen).

3. Edges, mode id, time base: mode-id inference (nav_state held while mode_active, majority vote, warning on ambiguity) is right: 23 on all four S287 logs. Edge timestamps are the vehicle_status message timestamps (vehicle_status is logged unthrottled: 0.5 s plus every change, so no decimation delay). Truth vs estimate time base: shifting the truth attitude against the estimate gives best lag +5 ms, mean error 0.019 deg: no systematic offset beyond estimator latency; timestamp_sample == timestamp on actuator_motors and truth in this sim (both 0 us lag), so the choice does not matter here. NaN / missing: see B1, B2, M1, m3; thrust and tilt NaN correctly give NOT-COMPUTED (tested: too few motor samples, NaN quaternion, truncated truth), missing hover and missing indi topic give NOT-COMPUTED.

4. Tilt window: see M2. It misses a jump after e+0.3 at hover and false-fails legitimate leveling/braking tilt at speed (stock evidence 5-9 deg at 1-2.4 m/s).

5. Self-test: pytest is not installed; the file runs as plain asserts. `python3` calling all 19 `test_*` functions: 19 ok, 0 failed. They are synthetic only; none covers NaN altitude, a skipped entry next to a scored exit, or truncated truth (all three reproduced as holes above).
   Real logs (scorer rerun, all PASS, rc 0): 02_56_43 entry 62.1475 thrust 0.05 %, tilt 0.47, dip 0.0006 m; exit 97.1375 thrust 6.28 %, status_after 0, motor ratio 1.000; 03_01_25 entry 61.75375 thrust 0.306 %, tilt 0.506, dip 0.0005, exit 86.75375 thrust 1.26 %, tilt 0.298, status_after 0, ratio 1.0; 03_05_40 entry 0.297 %, exit 2.64 %; 03_03_36 entry 0.73 %, exit 2.93 %. The 104.99 s edge 18>23 was skipped (disarm fallback) as designed.

## Hand check (independent pyulog, scratch hand.py, log flight2/.../03_01_25.ulg, edge 61.75375 s, 2>23)

| quantity | hand | scorer |
|---|---|---|
| mean control[0..3] [e, e+0.1] / [e-0.1, e] | 0.13600044 / 0.13642025 | step 0.306 % of 0.137 |
| step % hover | 0.30643 | 0.30642 |
| tilt jump max over [e, e+0.3] (208 samples) | 0.5047 deg | 0.5063 deg (float32 rounding, m5) |
| dip (pre-edge 0.1 s mean minus min over 1 s) | 0.00055 m | 0.000547 m |
| status samples after exit 86.75375 with outputs_published | 0 (last status 8.75 ms before the edge) | status_after 0 |
| motors in [e+0.05, e+1.05] | 800 (dt 1.25 ms) | ratio 1.000, short_dt 0 |

Exit 86.75375: step 1.2594 % hand vs 1.2594 % scorer.

## Required before use

B1, B2, M1 (fix + one test each: NaN altitude, truncated truth, skipped entry beside a scored exit), M2 (owner decision on the 3 m/s tilt definition), then m2/m3. After that rerun the four S287 logs; expected unchanged PASS.
