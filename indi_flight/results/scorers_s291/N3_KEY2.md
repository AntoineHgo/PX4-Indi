Independent second-key review of commit 8777261ae3 (indi_flight/bench/n3_stale_hold.py, indi_flight/bench/tests/test_n3_stale_hold.py) against MODE_GATE_AMENDMENTS.md row N3 (line 97), open point 4 (line 112) and GATES.md "Owner amendment Q39". Findings formed before reading N3_KEY1.md. Nothing flown, built, committed or edited; scorer untouched. Firmware read-only at /tmp/indi_pr_control (mc_indi_control).

Result: 1 BLOCKER, 3 MAJOR, 6 MINOR. Verdict on the scorer as evidence: usable for hover and for a log with full-rate truth only after the BLOCKER and the MAJOR items are fixed or the report states them.

## Criteria vs the row
| row N3 | scorer | match |
|---|---|---|
| engaged <= 200 ms + 1 s | marker - (last setpoint + 0.2) <= ENTRY_LIMIT_S 1.0 (n3_stale_hold.py:127, :191) | yes for the upper bound; no lower bound (F-5) |
| hold RMS <= 0.3 m (G5.3) | 3-D RMS over [t_stale + 5 s, end] (:171-176, :196) | window start NOT in the row (F-2) |
| tilt <= MPC_TILTMAX_AIR + 5 deg | max truth tilt over [t_stale, end] <= param + 5, param at t0 (:159, :179, :197) | yes |
| (not named) horizontal excursion <= 1 m | pass condition (:193) | added, see F-3 |
| (not named) yaw dev <= 5 deg | pass condition (:194, docstring :28-29 admits it) | added, see F-3 |
| reference = truth position and yaw at the stale instant | truth linear interpolation at the marker (:135-136) | yes |

## Findings

### F-1 BLOCKER: a re-entry (or any status stream restart) is scored as a stale event
n3_stale_hold.py:101-106 (`status_events`): event = `h[i]==1 and h[i-1]==0 and act[i]==1`. Firmware publishes `indi_control_status` only while the mode is active and the cycle runs (McIndiControl.cpp:588-601: `runRate`/`publishStatus` are not reached when `!_mode_active` or `!_cycle_running`), so `mode_active` is always 1 in the log and there is no inactive sample between sessions. On entry `SetpointHold::reset` sets `_holding = true` (IndiControlCycle.cpp:121), so the first status of a second session reads hold=1 with the last sample of the first session at hold=0: a false rising edge at the entry capture, which the spec (Q39: "entry capture only if no fresh setpoint arrived since entry") excludes. Reproduced (scratchpad k2.py case D): status gap 15-25 s, flag 0 before, 1 after: scorer returns one event at t=25.0 s, engage delay 4.8 s, verdict FAIL. In a campaign log with several entries (N1/N3 seeds in one flight, mode exit and re-entry) this makes false FAILs and, for the genuine events, no protection. The test (test_n3_stale_hold.py:51-53) puts the entry flag at samples before index 1 only, so the loop never sees a 0 -> 1 at entry; `entry_only` (all ones) likewise. The tests do not cover this.
Fix: reject an edge when the previous status sample is more than ~3 status periods earlier (gap), or require a fresh `trajectory_setpoint` timestamp in (t_prev_status, t_edge], i.e. j >= 0 with t_last_sp > t_prev_status. Treat the first status sample after a gap as session start (flag 1 = entry capture). Add a test: two sessions, second begins with flag 1 after a gap, expect only genuine events. Also drop the dead "mode_active fell" end reason (:252) or derive session end from the status gap.

### F-2 MAJOR: RMS window starts 5 s after the stale instant; the row names no settle time
n3_stale_hold.py:50 `SETTLE_S = 5.0` (taken from g510 `back_s`, not from N3 or G5.3), :171-176. The row says "hold RMS <= 0.3 m (G5.3)"; G5.3 (g53_hold_check.py:14-39) is the 3-D RMS over the whole window from the event onset, with no exclusion of the first seconds. For a vehicle moving at 1 m/s the first 5 s are exactly the braking transient. Example (independent): x = tau e^(-0.5 tau), max dev 0.74 m (< 1 m): RMS over [0,15] s = 0.365 m (FAIL on the literal row), RMS over [5,15] s = 0.158 m (PASS in the scorer). Also, with SETTLE_S the 2 s minimum means any window shorter than 7 s is INVALID (a 5 s test cannot be scored).
Fix: compute `hold_rms_full_m` over [t_stale, end] (the G5.3 reading) and `hold_rms_settled_m` over [t_stale + 5 s, end]. Pass condition = the full-window figure unless the owner states a settle time (open point 4 asks only about the 1 m excursion, not the settle); report the settled figure next to it. If the owner has accepted a settled reading it should be written into the row, not decided in the scorer.

### F-3 MAJOR (policy): added pass conditions, excursion 1 m and yaw 5 deg
:193-194, :28-29. The row has three criteria; neither the 1 m horizontal excursion nor a yaw limit is in it. Open point 4 (line 112) itself says the 1 m excursion "may not suit" N3 (hold returns to the captured point after braking, overshoot of a 1 m/s stop is the normal case), and the scorer's own docstring labels the yaw limit "unverified". As pass conditions they can fail a vehicle that meets the owner-accepted row, or (if the row is later amended) hide that the row was changed by the scorer.
Fix: keep both in the report (`max_horiz_dev_m`, `max_yaw_dev_deg`) as REPORTED-ONLY columns; remove them from `chk` in `finish` (:193-194), or keep them as a separate flag "advisory_exceeded" that does not enter the verdict. Update test_drift_fails / test_yaw_fail / test_slow_creep (they currently assert FAIL via these checks: drift still fails on RMS; test_yaw_fail will then expect PASS plus the advisory). Hold-moving at 1 m/s: with RMS (full window), an excursion of order 1 m will show in RMS anyway.

### F-4 MAJOR: truth-rate dependence makes the scorer INVALID (or flaky) on the stock log profile
:53 `TRUTH_GAP_MAX_S = 0.05`, :113 uses `>`. logged_topics.cpp:271-274 and :286-289 log `vehicle_attitude_groundtruth` at 10 Hz and `vehicle_local_position_groundtruth` at 20 Hz (the S289 probe log has ~800 Hz truth, status 100 Hz, so it passed). Reproduced: truth 20 Hz exact spacing 0.05 s -> INVALID (float spacing 0.05000000000000071 > 0.05); attitude 10 Hz -> always INVALID "truth samples do not bracket the stale instant". Fail-safe (not a PASS) but a campaign run with the default profile yields no evidence, and the INVALID message does not say that it is a logging-rate problem. Interpolating over a 0.1 s gap at 1 m/s adds at most the curvature error (here braking a ~ 2 m/s^2: 1 cm), so a limit of 0.1-0.2 s is defensible for position; the yaw at hover is flat.
Fix: separate limits (position <= 0.12 s, attitude <= 0.22 s), compare with a small tolerance (`> limit + 1e-6`), and state the gap and the topic in the INVALID text. Document in the report that the retest profile must log both truths at >= 50 Hz (or confirm the S289 profile is the retest profile). The same applies to `trajectory_setpoint` (logged_topics.cpp:138 interval 200) and `indi_control_status` (:347 interval 50): a decimated setpoint log inflates `engage_delay_s` by up to the interval (conservative), a decimated status delays the edge (reference taken late by up to the interval x speed, e.g. 5 cm at 1 m/s for 50 ms).

### F-5 MINOR: negative engage delay passes silently
:127, :191. `engage_delay_s <= 1.0` has no lower bound. A flag edge before (last setpoint + 200 ms) means the firmware went to hold with a still-fresh setpoint (e.g. an unusable/NaN setpoint, SetpointHold::isUsable false, or entry-capture hold), which is not the Q39 stale event and puts the reference at the wrong instant. Reproduced (case E): flag edge 0.2 s early -> engage delay -0.2 s, PASS. Fix: if `engage_delay_s < -0.02` (one status period + margin) mark the event INVALID ("marker before the staleness limit"), and test it.

### F-6 MINOR: NaN truth gives FAIL, not INVALID; INVALID hides FAIL
- :153-159, :176: a NaN in a truth window makes `max` and comparisons NaN, so checks are False (case F: FAIL with value nan). Should be INVALID ("non-finite truth in the window") or use finite-masking. 
- :200-203 `finish` and :276-279 `analyse`: an event with one definite failed check plus any INVALID reason is reported only INVALID, and one INVALID event masks a FAIL on another event. Not unsafe (never PASS), but the FAIL is lost from the headline. Fix: verdict order FAIL > INVALID > PASS when a check with a valid value already failed, or at least print "FAIL (also INVALID: ...)" in the markdown.

### F-7 MINOR: marker time is the status publish time, not the capture time
Firmware captures the position in `SetpointHold::select()` on the position-loop cycle (SetpointHold.cpp:117-134), status is published by `runRate` (kStatusInterval_us 10 ms, McIndiControl.hpp:118) and carries `holdingSetpoint()` of the same object, so the edge appears at most one position period + 10 ms after the capture. Scorer uses the status `timestamp` (:103) for t_stale; `timestamp_sample` is the gyro sample, no better. Bias <= ~20-30 ms, 3 cm at 1 m/s: negligible against 0.3 m but should be stated as the reference-time uncertainty; the sp_gap fallback (last + 200 ms) is the upper bound on the true capture time, they agree to 2.5 ms in the probe. No change needed beyond a docstring sentence (the docstring :12-14 claims "exactly the cycle").

### F-8 MINOR: test hook in production code and weak test coverage items
- :134, :269-270 `ref_at="last_sp"` / `t_ref` hook in `analyse`/`score_event` only for the break-check test. Acceptable but keep it out of `main`; better to move the instant into a tiny function the test monkeypatches.
- Tests do not cover: re-entry (F-1), early marker (F-5), 20 Hz / 10 Hz truth (F-4), NaN truth (F-6), multiple events in one log, a FAIL event next to an INVALID event, status without `mode_active`, `vehicle_status` absent (window then does not end on mode exit; the scorer does not say so beyond nothing: add a note). `test_hover_hold_passes` wobbles 3 cm only; yaw wrap tested only at +179.5 (positive side, reference-side wrap); my case A at -179.9 with a drift through the wrap passes.

### F-9 MINOR: window end by nav_state depends on the 2 Hz vehicle_status log
:259-267. vehicle_status is logged at its own change rate (S289: 0.5 s median spacing), so a mode exit is seen up to 0.5 s late and tilt/RMS include that tail. Since the status stream stops at exit (see F-1), use the status gap (> 3 periods) as the window end as well. Minor.

### F-10 MINOR: 1 -> 0 transition inside the window shortens it silently
:249-254: if the setpoint resumes (hold falls) after < 7 s the event is INVALID (correct), but the text says "window ... need >= 2 s" without the cause; add `end_why` to the INVALID reason.

## Checks passed (no finding)
- (2) Marker: rising edge of `setpoint_hold`; firmware sets `_holding` true only on the fresh->stale cycle (SetpointHold.cpp:107-134) or at entry (IndiControlCycle.cpp:121); staleness is age > 200 ms (:41), the scorer's 0.2 s constant matches `kSetpointMaxAge_us` (SetpointHold.hpp:56). Logged rate in the S289 profile 100 Hz (status), 10 ms edge resolution. Entry capture is excluded in the single-session case (F-1 is the multi-session hole).
- (3) Time base: truth `timestamp_sample` else `timestamp` (identical in the probe, ts - tss median 0), same SITL hrt clock as status and setpoint stamps; NED local frame for position and velocity; yaw from the quaternion by atan2, unwrapped over the log before interpolation and re-wrapped for the deviation (my case A: reference -179.9 deg, drift 0.75 deg through the wrap read 0.75 deg); linear interpolation of position at the stale instant (A: reference exact 3.0 / 4.0 / -3.0); no zero-order hold of a decimated topic (but see F-4 for what happens when truth is decimated: INVALID, not ZOH).
- (4) INVALID never turns into PASS: `finish` forces INVALID if any reason; `analyse` INVALID if any event INVALID or no events; main exit code 0 only for PASS. A NaN gives FAIL, not PASS.
- (5) The 13 existing tests run OK (`python3 indi_flight/bench/tests/test_n3_stale_hold.py`) and assert what their names say, with the gaps listed in F-1, F-5, F-8.

## Independent synthetic case (scratchpad k2.py, host python3, own topic builder)
Case A: truth NED, 1 m/s east to the stale instant (20.2 s), braking at 2 m/s^2 for 0.5 s then rest, final offset 0.25 m; reference (3, 4, -3); yaw -179.9 deg, drifting 0.05 deg/s; tilt 3 deg from stale + 1 s; setpoints 50 Hz to 20.0 s; status 100 Hz; truth 250 Hz.
Expected: reference (3, 4, -3), speed 1.0, max horizontal dev 0.25 at t+0.5 s, settled RMS 0.25 (full-window RMS 0.248), yaw dev 0.75 deg, tilt 3, engage delay 0. Scorer: ref (3.0, 4.0, -3.0), ref yaw -179.9, speed 0.998 (gradient), max dev 0.25 at 0.5 s, settled RMS 0.25, yaw 0.75, tilt 3.0, delay 0.0, verdict PASS. Agrees.
Case B (final offset 0.35 m): FAIL on RMS only (0.35 > 0.3), excursion 0.35 ok, as expected.
Cases C/C2 (20 Hz truth, 10 Hz attitude): INVALID (F-4). D: re-entry false event, FAIL (F-1). E: early marker passes (F-5). F: NaN truth: FAIL with nan (F-6).

## S289 probe re-run
Re-ran the scorer on results/pr_control_setpoint_probe_s289/flight/rootfs/fs/log/2026-12-04/06_38_02.ulg (host python3): PASS, 1 event, t_stale 82.7075 s, same as n3_probe_s289.md. Status transitions in the log: 62.5675 s hold 1 -> 0 (first fresh setpoint after entry, not an event), 82.7075 s 0 -> 1 (the event). Log truth ~800 Hz, status 100 Hz, trajectory_setpoint median 22 ms; so the probe is not evidence for F-4 or the moving case (speed at stale 0.016 m/s; the 4.86 s settled window is short of the 7 s design).

## Recommended order
F-1 (BLOCKER) and F-2/F-3 (policy: report both RMS, excursion and yaw reported-only) before the scorer is used; F-4 needs a decision on the retest log profile; F-5/F-6 cheap robustness; the rest documentation.
