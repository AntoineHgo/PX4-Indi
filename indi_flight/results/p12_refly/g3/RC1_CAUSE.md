# RC1 cause: INDI mode entry refused under ESC telemetry dropout (freeze 95a59131)

Paths below are in /tmp/indi_pr_control (src/modules/...). Replay script (not committed): /tmp/rc1/emu.py.

## 1. Condition that rejects
- Chain: Commander `UserModeIntention::change` asks `_health_and_arming_checks.canRun(...)` (commander/UserModeIntention.cpp:57), which is the last arming-check reply of the INDI mode; the reply has `can_arm_and_run = (_not_ready == None)` (mc_indi_control/McIndiControl.cpp:288). Commander answers TEMPORARILY_REJECTED.
- `_not_ready` = `evaluateReadiness` (McIndiControl.cpp:234). Tilt/rate (:260) and estimates (:264) are far inside bounds, so the one that trips is `RotorSpeedMissing` (:249-254): `_rotor.valid` false and `_mode_active` false, so the 100 ms bridge (kRotorSpeedLoss_us, hpp:124) does not apply.
- `_rotor.valid` needs all 4 motors usable at the same call (MeasuredRotor.cpp:155-178). Per motor "stale" = no good sample younger than 20 ms (kSampleMaxAge_us, MeasuredRotor.cpp:157-160).
- A sample is dropped by the failed-frame rule (MeasuredRotor.cpp:86-91): `error_count != last observed error_count` discards the current report, even if the current frame is the good one. The comparison is against the last count the module looked at, not the previous frame.
- Inactive, the module runs at 100 Hz only (GyroCallbackRate kInactiveInterval_us = 10000, ModeActivation.hpp:144; applied McIndiControl.cpp:737-740, commit 1131d8eae5). esc_status arrives at about 800 Hz (log dt 1.25 ms), so each 10 ms run spans about 8 frames. A motor yields a sample only if none of those 8 frames failed: q = (1-p)^8 (p = SIM_GZ_ERPM_DRP). Valid needs a sample in the current or previous run (20 ms), on all 4 motors.
- Frozen-rpm rule is NOT the trigger: it needs command range > 0.02 inside the identical-rpm window (MeasuredRotor.cpp:67, 62-64); logged command range in the last 0.6 s is 0.0016-0.0018.

## 2. Log evidence (build/p12_b150/run_003_lhs.ulg, draw p = 0.1978; run_004 p = 0.0996)
- esc_status topic is NOT stalled: 803 rows/s, every row a new timestamp for all 4 motors, max gap 2.5 ms, no gap > 20 ms, online flags 15, esc_count 4.
- errorcount rises 1600 per 10 s per motor (5539 -> 7163 on m0) = 20 % of 800 Hz = the configured drop. Dropped frames only; rpm held on them (SIM_GZ_ERPM_DRP, GZMixingInterfaceESC.cpp:~250-258).
- rpm is held-looking only because it is quantised: 3-4 distinct values in 10 s, bit-identical runs up to 1.1-1.95 s, at the command the runs are 0.01-0.28 s. This is legitimate hover rpm, not frozen.
- Replay of MeasuredRotor ingest/stale logic on the logged esc_status for the 20 s before the command (ack at log 43.40 s = sim 57.08 s):
  poll 10 ms: draw 3 all-4-valid in 1.5 % of runs (per motor 30-32 %), invalid at the command; draw 4 20 % (per motor 66-69 %), invalid at the command, last 10 runs 0 0 0 1 0 0 0 0 0 0.
  poll 1.25 ms (every frame): 100 % valid for both.
  Matches the formula: p = 0.2 -> per motor 0.31, all 4 0.009; p = 0.1 -> 0.68 / 0.21; refusal rate rises with p as in RC1_CLASS (0.05-0.10: 11/15, > 0.15: 19/19).
- Same draw 3 on the old freeze (build/g3p6/p98_b150/run_003_lhs.ulg): same ESC stream (p 0.1978), replay at 10 ms gives 1.1 % valid, at full rate 100 %. indi_control_status in that ulg shows motor_rpm_stale_mask = 0 and frozen_mask = 0 on all 8109 samples once active; the old firmware polled at the gyro rate while inactive, and MeasuredRotor.cpp is unchanged between ba446c3a and 95a59131. The only relevant change is the 10 ms inactive limit.

## 3. Simulator artefact or too strict?
- Bridge behaviour (held rpm + fresh timestamp + errorcount++ on a failed frame) mirrors the real BDShot path (DShot.cpp:~675-700, 785-801: fresh timestamp, previous rpm kept, cumulative error count). Not an artefact.
- Quantised, long-constant rpm at hover is also realistic (AM32 period quantisation) and harmless.
- The firmware rule is too strict for its own poll rate: the dropout level (0.05-0.2 per frame) is a stress setting, but the rule fails a per-run frame loss that a 100 Hz poll cannot resolve. On a real driver with 1 % errors the same logic gives about 3 % refusal; with 5 % about 40 %.

## 4. Minimal fix (not implemented)
- Firmware (preferred), MeasuredRotor.cpp:86-91: the failed-frame test must not make a poll-interval-wide window of errors reject a good newest report. Options, smallest first:
  a) keep the held sample usable: on error_count change do not skip, but accept the report as a refresh of `sample_time_us` only if `error_count` delta < `esc_status.counter` delta (counter, EscStatus.msg:11, counts publishes) i.e. at least one good frame happened since the last look; else skip as now.
  b) or run the inactive poll at the gyro rate until a first rotor-valid is seen (GyroCallbackRate), keeping the 10 ms limit afterwards.
  Side: firmware. Simulator needs no change.
- Alternative in the bench only (not a fix): lower SIM_GZ_ERPM_DRP in G3 to <= 0.03.

## Unverified
- `_not_ready == RotorSpeedMissing` was not observed directly: the ulgs contain no arming_check_reply and no indi status while inactive; the cause is a replay of the module logic on the logged stream (exact match of valid fractions with the formula). No SITL probe flown.
- Replay assumes polls aligned to 10 ms and a mean-case jitter; the actual commander request timing and the one-frame reply (50 ms timeout) are not modelled.
- Option a) assumes `counter` increments once per publish in the bridge (GZMixingInterfaceESC.cpp publish) and in DShot.cpp; not checked.
