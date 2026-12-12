# P9.5.F1 key 2 review: per-motor modelled state on stale rpm

Verdict: AGREES WITH MINORS

Code: 6a129c5d4b on pr/indi-control (/tmp/indi_pr_control), read against D-OWNER-Q62 line F1 (modelled state for a
motor without usable rpm at once, gains and defaults unchanged). results/p95_f1/ was not read before writing this.
Method: code reading only. No test was mutated: the worktree is shared with the running orchestrator, so the breaks below
are argued from the code, not run. 0 BLOCKER, 0 MAJOR, 6 MINOR.

## 1. rpm_usable versus the old u_meas_valid: covered

McIndiControl.cpp:427 builds `!stale && !frozen && !implausible`, which is exactly `usable` in MeasuredRotor.cpp
(`!stale && !frozen && !implausible`, the term that sets `Result::valid`). Each listed cause maps as follows.
- Whole-topic timeout: sample_time_us stops advancing, `has_fresh_time` fails after 20 ms, stale. Never-updated topic:
  has_sample false, stale.
- Offline: `!input.online[i]` gives stale. Telemetry disabled: `!enabled()` marks all four stale. Frozen and implausible
  have their own terms.
- No case was found where the old code was modelled and the new code feeds a measurement for the same motor. Where the
  new code feeds a measurement, that motor passed every check that made `_rotor.valid` true. The other motors being
  measured while one is stale is the intended change.
- u_meas of an unusable motor is 0 in Result, but it is never read (weight 0), and PX4_ISFINITE guards it.
- The mode still leaves after kRotorSpeedLoss_us (100 ms, McIndiControl.cpp:208) when any one motor is unusable, because
  `rotor_ok` still needs all four. So the benefit of F1 is the first 100 ms of a partial loss, not an unbounded run. This
  is consistent with "defaults unchanged", but the owner should know that F1 does not extend ride-through.

MINOR 1 (McIndiControl.cpp:427, untested glue): the `!implausible` term is the only thing that keeps an implausible
motor (u forced to 0 in MeasuredRotor.cpp, `motor.u = plausible ? u : 0`) from being fed as a measured zero thrust.
Before, `u_meas_valid` guarded it centrally. No unit test covers this line (the cycle tests inject rpm_usable). Dropping
`&& !_rotor.implausible[i]` passes the whole suite and sends a zero state into the loops. Suggest exposing a
`usable[]` in MeasuredRotor::Result (and a MeasuredRotorTest line) so the mapping has one definition and one test.

## 2. Mixed state: torque, thrust, gain, recovery

Consistent, checked in IndiControlCycle.cpp:163-236.
- Torque and thrust estimates are built from the same `u_state` (torqueOf(u_state), `effectiveness()*u_state`,
  allocator u_meas = u_state), so rate loop, thrust increment, allocator and status agree.
- `_u_state_prev` is still the allocator's `u_state` output. A modelled motor starts from the previous allocator state,
  which was built from the last measured state plus one increment, so the switch costs one increment, not a step.
- Gain: `gain_input.rpm_usable = blend_complete` (weight reaches exactly 1 through `min(.., 1)`). So there is no learning
  while modelled, held or blending. The `restoreOnUnusable` rollback fires once on the usable-to-unusable edge, and a
  drop during the blend does not roll back a second time because `_was_usable` is already false. The other motors keep
  learning. `gain_input.u_meas` is the raw measurement, which is right because learning only runs at weight 1.
- All four stale: u_state = `_u_state_prev`, `measured_any` false, torque_meas_valid and allocator u_meas_valid false,
  gain held. This is the old state path. The old gain path (all rpm_usable false) is the same.
- dt is clamped upstream (McIndiControl.cpp:630), so a dt hiccup cannot complete the blend in one cycle.

MINOR 2 (IndiControlCycle.cpp:187): the blend is recursive, so the documented 100 ms ramp is not what happens.
`u_model` is `_u_state_prev`, which already contains the previous blended state plus the increment, so the remaining gap
is the product of (1 - w_k). Computed for w_k = 0.02 k: 70 % of the gap is gone after 10 cycles and 99 % after 20
(about 40 ms), with a largest single cycle of about 9 % of the gap. It is step-free, but the header text
(IndiControlCycle.hpp, kRecoveryBlend_s "ramp from the modelled to the measured motor state") overstates the duration.
Either blend against a fixed pre-blend reference or describe it as a ramp of the weight. No behaviour change needed.

MINOR 3 (IndiControlCycle.cpp:187): at weight 1 the state is `u_model + 1*(u_meas - u_model)`, which is not bit-equal to
`u_meas`. Nominal flight (all motors usable) therefore differs from the pre-F1 code at the 1e-7 level. Harmless, but the
claim "unchanged" is cleaner with `weight >= 1.f ? u_meas : ...`.

MINOR 4 (design note, no change requested): the modelled motor contributes `_u_state_prev` (no actuator lag or delay) to a
torque that IndiRateControl takes through its measurement path (indi_rate_control.cpp:300-330). That path assumes the
signal already carries the actuator lag, and it stays in use because the validity never drops while one motor is
measured. The all-stale case instead falls back to the rate control's own lag-and-delay model. During a transient the
stale motor's torque therefore leads the physical response by about the actuator time constant, for at most 100 ms
(item 1). Probably small, and the re-fly will show it, but the stale motor could use the allocator's lagged `_model_state`
instead. Worth a line in the F1 notes.

## 3. Other consumers

- `_mean_u` and `_mean_u_valid` (IndiControlCycle.cpp:204-205): with one stale motor the mean mixes three measured states
  and one modelled state, and the flag stays true. The accel loop (indi_accel_control.cpp:368) keeps its measured path,
  which is continuous because the modelled state is one increment away. All four stale gives valid false and the old
  continuity offset path. Recovery from all-stale: measured_any turns true at the first weight above 0 (after the 50 ms
  hold) and the rate control then needs 20 further valid cycles (kMeasValidCycles), so the measurement takes over after the
  blend has largely finished. No step found.
- Position loop thrust (`thrust_z_meas`, `thrust_z_increment`): built from the same u_state, consistent.
- No other reader of `u_meas_valid` remains in the module (grep). The RateInput field is removed cleanly.

MINOR 5 (status flag semantics, McIndiControl.cpp:489): `status.allocator_valid` is `finite && measured_any`, so it stays
true with one or three stale motors. g2_rate_cell.py:332 and g2_accel_cell.py:287 use `allocator_valid` as a G2 validity
fault bit. A window with a partial rpm loss was flagged before and will no longer be flagged by this bit. The stale and
frozen masks still show it, and implausible is in neither mask, so the scorers should key on the masks if a partial loss
must invalidate a window. The blending phase has no status bit either (`u_state_feedback` is not published).

## 4. Tests and style

Six tests in IndiControlCycleTest.cpp (668-815). Break analysis from the code:
- Feeding the stale motor's measurement (or the zero) instead of the model: caught by tests 1 and 2 (expected state is
  the previous allocator u_state, tolerance 1e-5).
- Removing the weight reset on a drop: caught, because the stale tests start from weight 1 (set in enter()).
- Removing the 50 ms hold: caught by ABreakInTheRecoveryRestartsTheHold and the hold loop in the recovery test.
- Collapsing the blend to one cycle: caught (largest step 0.08 against a 0.008 bound).
- All-stale path: asserted (allocation.valid false, state equals previous).

MINOR 6 (gaps that survive a break):
- `gain_input.rpm_usable = blend_complete[i]` replaced by `input.rpm_usable[i]` passes the suite. GainOfAMotorWithoutUsableRpmIsNotLearned
  only has a motor that is never usable, so it cannot see learning during the hold or blend. A test with 0.7 gain, a
  stale period, then rpm usable and a check that the gain is still 1 for kRecoveryHold_s + kRecoveryBlend_s would pin it.
  There is also no test that the three measured motors still learn while one is stale.
- `rate_input.torque_meas_valid` and `_mean_u_valid` are not asserted anywhere (only `allocation.valid`). Setting either
  to always-true passes.
- The step bound in RecoveredRpmIsHeldBackThenBlendedInWithoutAStep (0.008) is only about 10 % above the real largest
  step (about 0.0072, see MINOR 2), and a linear 100 ms ramp (about 0.0016) would pass equally, so the test does not pin
  the blend duration.
- `hold_cycles` is `(int)(0.05f / 0.002f)`, which is 24 or 25 depending on rounding; the "-2" and "-3" margins absorb
  it, but the test depends on that.

F-10: the diff has no project, session, gate or question ids, comments are short and describe behaviour, and names are
explicit (`measured_any`, `blend_complete`, `kRecoveryHold_s`). No finding. The old comment on the
`input.u_meas_valid ? ... : _u_state_prev` line is replaced by the doc comment on updateRate, which says the same.

## Summary

Spec met: a motor without usable rpm is modelled at once, the others stay measured, gains and defaults unchanged, the
all-stale path is unchanged. No blocker. MINOR 1 (untested implausible mapping) and MINOR 6 (gain-during-blend not pinned)
deserve a small follow-up before the freeze if cheap; the rest are notes.
