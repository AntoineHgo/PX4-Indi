# N3 stale-setpoint hold scorer, key 1 (S291)

Files: `indi_flight/bench/n3_stale_hold.py`, `indi_flight/bench/tests/test_n3_stale_hold.py`; probe output `n3_probe_s289.md/.json` in this directory.
Run: `python3 indi_flight/bench/n3_stale_hold.py run.ulg --out-json F --out-md F` (exit 0 only on PASS). Nothing flown, built or committed.

## 1. Stale-instant marker: the status flag
Firmware read-only at /tmp/indi_pr_control/src/modules/mc_indi_control/ (HEAD f65b3a6227 per the S289 README).
- `SetpointHold.hpp:56` `kSetpointMaxAge_us = 200000`; `SetpointHold.cpp:41` `isFresh`: age <= 200 ms (stale when age > 200 ms).
- `SetpointHold.cpp:107-108` a fresh, usable setpoint sets `_holding = false`; `:117-121` on the first cycle where it is no longer fresh the hold is
  cleared to NAN, filled from `position_m`/`yaw_rad` of the same cycle (`:125-134`), and `_holding = true`. Capture is once, on the fresh -> stale edge.
- `IndiControlCycle.cpp:135` `select(input.now_us, ..., input.position_m, psi)`; `IndiControlCycle.hpp:144` `holdingSetpoint()` returns `holding()`.
- `McIndiControl.cpp:467` `status.setpoint_hold = _cycle.holdingSetpoint()` in the same cycle; `msg/IndiControlStatus.msg:6` documents it.
- `IndiControlCycle.cpp:121` entry does `_setpoint_hold.reset(...)` which sets `_holding = true` (`SetpointHold.cpp:99`): the flag is 1 from entry
  until the first fresh setpoint, so only a 0 -> 1 edge (with `mode_active` 1) is a stale event; the entry capture is not one.
Decision: marker = rising edge of `indi_control_status.setpoint_hold` (status timestamp, publish time, no timestamp_sample). The flag edge is the capture cycle itself, so it is exact up to the log
interval of the status. Fallback (log without the field): last `trajectory_setpoint` timestamp + 200 ms (every gap > 200 ms). The scorer always
reports marker minus (last setpoint + 200 ms); S289 probe: +2.5 ms. `logged_topics.cpp:347` `add_topic("indi_control_status", 50)` suggests a 50 ms
logging interval in that profile (probe log has 10 ms): worst-case edge resolution 50 ms = 5 cm at 1 m/s (unverified which profile the retest logs use).

## 2. Definition and limits (all imported from the existing scorers, none re-invented except yaw)
Reference = ground-truth position (`vehicle_local_position_groundtruth`, sample time = timestamp_sample else timestamp, as g53) and yaw (`vehicle_attitude_groundtruth`)
linearly interpolated at the stale instant (refuses if truth samples around it are > 50 ms apart). No estimator, no zero-order hold. Window = stale instant until
the first of: `setpoint_hold` falls, `mode_active` falls, nav_state change, 15 s (g58 WIN_MAX_S), end of truth.
| check | limit | source |
|---|---|---|
| engaged: marker - (last setpoint + 200 ms) | <= 1.0 s | g58_moving_check ENTRY_LIMIT_S, MODE_GATE_AMENDMENTS N3 "200 ms + 1 s" |
| max horizontal truth distance to the captured point | <= 1.0 m | g58_moving_check EXC_LIMIT_M |
| settled 3-D RMS over [stale + 5 s, end] (needs >= 2 s of it) | <= 0.3 m | g53_hold_check RMS_LIM; 5 s from g510_check back_s |
| max truth tilt over the window | <= MPC_TILTMAX_AIR + 5 deg (from log params) | g510_check tilt_limit_from_params |
| max yaw deviation from the captured yaw | <= 5 deg | by analogy to G5.11 "yaw 5 deg in hold"; N3 names no yaw limit (see unverified) |
Reported, not judged: speed at the stale instant, time until horizontal speed < max(10 % of it, 0.1 m/s), settled speed max, vertical and 3-D deviation.
Verdict per event PASS / FAIL / INVALID; INVALID (no truth, no attitude truth, truth not bracketing, window too short, no MPC_TILTMAX_AIR, no setpoint before
the marker) and "no stale event" are never PASS. Overall = INVALID if any event is, else FAIL if any fails.

## 3. Self-test (host python3, 13 tests, OK)
`python3 indi_flight/bench/tests/test_n3_stale_hold.py`. Synthetic topic dicts, known answers: hover hold pass (wobble, yaw reference 179.5 deg across the wrap,
entry-capture flag ignored); moving 1 m/s braking pass with analytic overshoot x = v0 t e^(-2t): max horizontal dev 1/(2e) = 0.184 m at t+0.5 s, reference
equals truth at the stale instant, speed 1.0 m/s, settled RMS < 1 mm; drift fail (excursion and settled RMS); slow creep (only settled RMS fails); yaw fail
(0.8 deg/s, only yaw fails); tilt fail (52 > 50); late flag 1.5 s -> engaged fails; missing truth / missing attitude truth -> INVALID; short window -> INVALID;
entry-only flag -> INVALID; no status topic -> sp_gap marker, same instant; fresh setpoint ends the window; hook test for a wrong reference instant.

## 4. Break-check
Replaced the reference instant `t_ref = ev.get("t_ref", t0)` with `t_ref = ev["t_last_sp"]` (reference at the last setpoint, 0.2 s early). Result: 2 of 13 failed:
`test_moving_1ms_braking_passes_with_analytic_overshoot` (reference no longer XREF, max dev 0.384 m instead of 0.184 m) and
`test_break_check_hook_reference_at_last_setpoint` (settled RMS 0.200 m instead of 0). Hover tests cannot see it (the vehicle is at rest, so both instants give the same point), the 1 m/s test can. Restored from a copy; 13/13 OK again, no `BREAK` text left.
The hook (`ref_at="last_sp"` argument of `analyse`) stays in the code only for that test.

## 5. Real log: S289 probe, results/pr_control_setpoint_probe_s289/flight/rootfs/fs/log/2026-12-04/06_38_02.ulg
Scenario = sender stopped at hover at a 5 m offset (the "hover at offset" case; no 1 m/s case in that log). Output n3_probe_s289.md / .json. Verdict PASS (1 event).
- Marker: status edge at 82.7075 s; last trajectory_setpoint 82.505 s; marker - expected = +2.5 ms (engaged delay 0.0025 s <= 1 s). The 1 -> 0 edge at 62.5675 s (first fresh setpoint after entry hold) is not an event.
- Window 9.86 s (ends at the commanded nav_state 23 -> 2 exit). Reference NED (5.002, -0.008, -2.979) m, yaw 90.1 deg.
- Max horizontal deviation 0.030 m (<= 1); max 3-D 0.071 m (vertical 0.066); settled RMS 0.047 m over 4.86 s (<= 0.3); max yaw dev 0.026 deg (<= 5); tilt max 0.45 deg (limit 50).
- Speed at stale 0.016 m/s (already at rest, so the decay time is 0.00 s and says nothing); settled speed max 0.036 m/s.
Agrees with the README item 5 (drift 0.055 m, excursion 0.07 m: those are 3-D / start-to-end figures, mine are about the captured point).

## 6. Unverified
- No real log of the 1 m/s case; only the synthetic braking model checks that path. The real braking overshoot at 1 m/s is unknown, the 1.0 m excursion limit for it is the g58 value (MODE_GATE_AMENDMENTS open point 4 questions whether it suits N3).
- Yaw 5 deg limit is by analogy (not from N3); the settle time 5 s and MIN_SETTLED_S 2 s are my choices (5 s from g510 back_s). The probe window has only 4.86 s settled.
- "Engaged <= 200 ms + 1 s" is read as marker - (last setpoint + 200 ms) <= 1 s; with the status marker this is close to tautological (flag appears when the firmware captures). Behavioural engagement is covered by excursion and settled RMS, not by a separate check.
- Reference is truth at the stale instant; the firmware captures the ESTIMATE of that cycle, so estimator-truth offset (probe LPE error 0.01-0.05 m) shows up as constant deviation (not removed, unlike g58's frame offset).
- Status log interval in the retest profile (see section 1). Window end by nav_state change needs vehicle_status in the log; without it only the other ends apply.
- Scorer reads multi_id 0 topics only; scenario-player runs with several instances are untested.
