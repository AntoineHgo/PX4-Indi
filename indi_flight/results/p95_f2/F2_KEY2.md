VERDICT: AGREES WITH MINORS (one MAJOR that is pre-existing and outside the F2 change, see M1; no BLOCKER for F2)

Reviewed: /tmp/indi_pr_control, pr/indi-control, 8f56fd4240 + 5aa6f56fb0 (F2 parts) + 2ca437a08a, read-only. Paths below are
under src/modules/mc_indi_control/ unless noted. Nothing was built or run; test statements are by reading.

## Findings

M1 MAJOR (pre-existing, not introduced by F2, same class as the BLOCKER the revision fixed)
  The tilt/rate refusal is gone from the entry, good (IndiControlCycle.cpp:68-73 no longer has omega/tilt). But enterMode
  (McIndiControl.cpp:319) can still return false after commander has switched: !_rotor.valid, !_geometry_valid,
  entryEstimatesUsable (acceleration/attitude older than the age limit, xy/z/v_xy/v_z invalid). Then _cycle_running stays
  false (Run :648), runRate/publishMotors are never reached, so the module publishes no actuator_motors until it succeeds.
  Readiness does not cover this: evaluateReadiness (McIndiControl.cpp:192-224) has no acceleration/attitude age check and no
  v_z/v_xy check, and while _mode_active it even accepts a missing rotor speed for kRotorSpeedLoss_us (:208-209) although
  enterMode needs _rotor.valid. Only rotor loss > 100 ms and gyro stale turn readiness false while active. Commander covers
  xy/z validity only through the mode_req_* flags the module sets (:262-270), not acceleration age or v_z.
  Not verified: what the output driver / commander do with no actuator_motors after the direct-actuator config is applied
  (stopAndReset's comment, :462-, says the driver keeps the last sample).
  Suggestion: add the entryEstimatesUsable inputs and the rotor/geometry check to readiness while inactive, or report not
  ready while active-but-not-running beyond a short time. Does not block F2 flight if the re-entry flights keep estimates healthy.

m1 MINOR  Bound is only as fresh as the commander's arming-check cadence. The commander asks every 300 ms
  (commander/HealthAndArmingChecks/checks/externalChecks.hpp:71 UPDATE_INTERVAL, reply dropped if older than 300 ms,
  externalChecks.cpp:246-251). The reply is built from _not_ready computed that Run (McIndiControl.cpp:629, :259), so it is
  current at reply time, but the switch can come up to ~300 ms later. At 1 rad/s that is up to ~17 deg more tilt than the
  20 deg bound. Once switched the module takes over whatever it finds (by design, :219 true when active). Spec point 2
  ("must not take over a tilted vehicle") is therefore best effort, not a hard guarantee. Acceptable, but say so in the docs/PR.

m2 MINOR  No hysteresis on the bound. Near 20 deg / 1 rad/s, can_arm_and_run toggles per request (<=3 Hz).
  Consequence is harmless while inactive (commander only rejects the switch). But reportNotReady (:226-247) sends an event
  every time the reason goes None -> 6 (the None branch clears _reported_not_ready, :229), so a chattering vehicle can emit
  a Warning event each toggle, not once per 10 s. Cosmetic spam only.

m3 MINOR  Entry no longer checks that omega is finite (removed from entryEstimatesUsable in 2ca437a08a; it was added in
  8f56fd4240, so it is not a regression against 6a129c5d4b). Inactive readiness checks it (IndiControlCycle.cpp:83), but
  a NaN gyro arriving in the mode-switch gap would be passed to _rate_loop.reset via state.omega_rad_s (McIndiControl.cpp:~327).
  Very low likelihood; one isAllFinite() in enterMode would close it without re-adding a refusal on tilt/rate.

m4 MINOR  Attitude age is not checked in readiness; a stale but finite _attitude.q passes the bound. Same family as M1.

m5 MINOR  Naming: kMaxEntryTilt_rad, kMaxEntryRate_rad_s, entryAllowedAtAttitudeAndRate, test suite EntryBoundTest
  (IndiControlCycle.hpp:60-61, :83) still say "entry" although the bound is now an offer/readiness bound. Suggest
  kMaxOfferedTilt_rad / modeOfferedAtAttitudeAndRate (or similar). Also the function returns true for any input when
  active, so the "mode_active" bool parameter makes a pure function carry state; fine, just unusual.

m6 MINOR  Retention is not tied to the arm cycle, only to observing a vehicle_status with !armed (McIndiControl.cpp:564-567).
  Practically sufficient (Run is gyro-driven, kHz). A disarm+arm both unobserved within 10 s would keep gains; the
  10 s window bounds the harm. Optional: also drop retention when the arming transition timestamp changes.

m7 MINOR  Header comment of kReentryKeepWindow_us line is 134 columns (IndiControlCycle.hpp:90); other pre-existing lines
  exceed 120 too, so check_format is probably tolerant, but `make check_format` was not run (read-only).

F-10 style: no project ids (D-, S4xx, F2, gate, freeze, owner) in any added line of the three commits or the F2 comments I
checked; comments are short and say why. Only issue is m5 (names) and m7.

## (a) Readiness / entry interface

- Published: McIndiControl::Run computes _mode_active from ModeActivation (McIndiControl.cpp:581) BEFORE
  _not_ready = evaluateReadiness(now) (:629), so the bound sees the up-to-date active flag in the same Run. The
  arming-check reply is built from _not_ready only when a request is pending (:631-635, replyToArmingCheck :251-272,
  can_arm_and_run at :259).
- Consumed: commander sets mode_req_other and clears the mode's arming bits when can_arm_and_run is false
  (externalChecks.cpp:181-182, :211-212). While inactive that rejects the switch. While active the bound is skipped
  (IndiControlCycle.cpp:77-80), so the mode is not dropped for tilt/rate; a drop for tilt would otherwise show up as a
  failsafe via mode_req_other.
- Entry gate: enterMode (McIndiControl.cpp:306-341) has no tilt/rate refusal any more. The F2 BLOCKER (switch done, bound
  refused entry, no output) is fixed for tilt/rate. Residual no-output paths: see M1.
- Mid-switch: vehicle_status (nav_state==mode_id) is read first in the same Run as any pending request (:557-567 before
  :629-635), so a request published before the switch but read after it is answered with _mode_active true. A request that
  is answered while the vehicle crosses the bound before the switch just yields a rejection, no controller gap. A vehicle
  that crosses the bound after the commander cached an OK reply is taken over (m1).
- Flapping: none handled (m2). Harmless to control.

## (b) Retention

- Short exit = kReentryKeepWindow_us = 10000000 us = 10 s (IndiControlCycle.hpp:90), measured from retainLearned(now)
  (McIndiControl.cpp:588, hrt_absolute_time taken at the start of Run) to enter(state.now_us) (:649 path, state.now_us=now of
  the successful enterMode). Same clock (hrt), unsigned, guarded against now < retained time
  (IndiControlCycle.cpp:120-121). The window runs to the time enter() really succeeds, not to the first selection, which is
  the safe direction.
- What is retained: allocator gain (kGainMin 0.5 .. kGainMax 1.2, clamped again in resetGain, IndiAllocator.cpp:232) and the
  rate-loop actuator blend (clamped +-2 in IndiRateControl::setActuatorBlend, lib/indi_rate_control/indi_rate_control.cpp:202-206).
  The allocator model state is restarted at u_meas/gain (IndiAllocator.cpp:233-244 area) so the first command equals the
  measured state; u_prev uses min(u_meas/gain, 1) (IndiControlCycle.cpp:~134).
- Single use: _retained_valid cleared at every enter() (:122), also by reset() (stopAndReset -> reset() -> enter(EntryState()),
  now_us 0 so keep is false).
- Retained only if _cycle_running && !left_by_kill_or_disarm (McIndiControl.cpp:587-589). Kill/lockdown/disarm exits are not
  retained and reset the cycle (:597-599).
- Discard on disarm: any vehicle_status with ARMING_STATE != ARMED calls discardLearned (:564-567). Also covers the
  disarm-in-stock case where the mode was already inactive.
- Staleness: gain learning is gated on usable rpm (tests GainIsHeldWithoutUsableRpm,
  GainOfAMotorWithoutUsableRpmIsNotLearned, GainIsNotLearnedWhileTheRecoveredRpmIsHeld...), so a motor that stopped
  reporting keeps its last learned gain (bounded) rather than a drifting one; entry needs _rotor.valid so every motor has
  fresh rpm at re-entry (McIndiControl.cpp:319). 10 s on the ground cannot happen without a disarm. In air within 10 s the
  physical gain could have changed (e.g. a prop loss between exit and re-entry); the allocator relearns, bounded to
  [0.5, 1.2], so a wrong retained value is corrected, not integrated. I see no harmful staleness path.
- Retained blend: the blend is model minus measured torque, with the gains retained it is consistent with the restarted model.
  Not verified by simulation that restoring it at re-entry gives no step in the first cycles (the test asserts the value
  and the command/state relation, not a flight response).

## (c) Hand walk-throughs (McIndiControl.cpp glue)

1. Active -> exit -> re-entry after 2 s.
   - t0 active, _cycle_running true, gains learned. nav_state leaves the mode (failsafe from rotor loss or the pilot).
     Run: status update sets _mode_selected false (:565); activation.left true, left_by_kill_or_disarm false (armed, not
     killed) -> :587-589 retainLearned(now): gain, blend, time stored, valid. _cycle_running=false; no stopAndReset, no NAN
     output (stock owns the motors again).
   - 0..2 s: _mode_active false -> rotor must be valid and the bound applies (:208, :219); readiness may report 3 or 6.
   - t0+2 s: pilot/commander switches (only possible if can_run true, i.e. steady, flying, rpm valid). Run: activation.entered
     -> configureMode; _mode_active true so readiness skips the bound; gyro_updated and !_cycle_running -> enterMode (:648).
     entryEstimatesUsable and _rotor.valid pass -> _cycle.enter(state): keep_learned true (2 s < 10 s) -> resetGain(u_meas,
     retained gain), blend restored. Returns true; next gyro sample runs runRate and publishes motors (:~653-665).
     Note one gyro cycle without output at entry (pre-existing).
   - If entryEstimatesUsable fails here: no output, retry each gyro update, window keeps running (M1).
2. Active -> exit -> disarm -> arm -> entry.
   - Exit as above, retained. Disarm: vehicle_status arming_state != ARMED -> _armed false -> :564-567 discardLearned
     (_retained_valid=false). Mode inactive, so no stopAndReset (cycle state stale but unused).
   - Arm, select mode, take off: entered -> enterMode -> enter(): _retained_valid false -> unit gains; IndiRateLoop reset
     zeroes the blend (indi_rate_control.cpp:181). Fresh start as before. Case disarm while the mode is still active:
     left_by_kill_or_disarm true -> not retained, stopAndReset (NAN motors, cycle.reset) -> same outcome.
   - Weak spot: relies on the module observing the disarm status (m6).
3. Inactive, tilted 40 deg -> level -> entry.
   - Inactive: _mode_active false; evaluateReadiness reaches :219: cos_tilt = 1-2(x^2+y^2) < cos 20 deg -> TiltOrRateTooHigh
     (6). Reply can_arm_and_run false at the next request (<=300 ms) -> commander sets mode_req_other and clears the arming
     bits -> switch to INDI rejected; event 6 sent (throttled, :226-247).
   - Level and below 1 rad/s: next evaluateReadiness returns None, reply true, reportNotReady(None) clears the reported
     reason; switch accepted; entry as in walk-through 1 but with unit gains (no valid retention) unless a retention under
     10 s exists.
   - If the switch arrives from a reply cached while level but the vehicle has tilted since (<=300 ms): the mode is active,
     bound skipped, entry takes over the vehicle at 40 deg (m1). No refusal, no gap.

## (d) Tests

Behaviour -> test (all in IndiControlCycleTest.cpp unless noted; by reading, tests were not run):
- Keep gains and offset within window: IndiControlCycleTest.ReentryWithinTheKeepWindowKeepsGainsAndOffset (asserts gain and
  blend equal the retained, and the weak motor command*gain = state; ASSERT_GT guards that gain and blend were actually
  learned). Would fail if keep_learned were always false or the blend not restored.
- Window edge inside: ReentryJustInsideTheKeepWindowKeepsTheGains (9.9 s, gain only). Outside: ReentryAfterTheKeepWindowStarts
  FromUnitGainsAndZeroOffset (10.1 s, gain and blend). Would fail if the window were removed or doubled.
- Single use: second enter() at the end of the first test.
- Discard: DiscardedGainsAreNotKeptAtTheReentry (cycle level only).
- Allocator start at a gain: IndiAllocatorTest ResetWithAGainStartsTheEstimateThere, ResetWithAGainBoundsAndSanitisesIt.
- Rate loop offset: IndiRateLoopTest ActuatorBlendStartedAfterTheResetIsKept (plus the non-finite/bounded variant).
- Tilt/rate bound inactive: EntryBoundTest.InactiveModeIsOfferedOnlyWithinTheTiltAndRateBound (tilt both sides of 20 deg on
  three axes, upside down, yaw not counted, norm of rate, NaN, zero quaternion). Active never refused:
  EntryBoundTest.ActiveModeIsNeverRefusedForTiltOrRate. Both would fail if the active shortcut or the thresholds were wrong.

No test for:
- The glue: retain only when _cycle_running && !left_by_kill_or_disarm (McIndiControl.cpp:587-589); discardLearned on
  !armed (:564-567); _mode_active being the value passed to the bound (:219); reason code 6 reaching the reply. If any of
  these lines were deleted or wrong, no test fails. Suggest extracting the exit/disarm decision into ModeActivation or
  IndiControlCycle (testable) or a small readiness helper taking (mode_active, q, omega, ...).
- A re-entry that keeps the blend at the window edge (JustInside checks gain only); exactly 10 s; clock going backwards
  (now < retained time) branch.
- Readiness hysteresis/flapping (not implemented).
- "Entry never refused when tilted": the test is on the free function only; the absence of a refusal in enterMode is
  covered indirectly (EntryEstimatesTest has no omega/tilt cases any more) but no test enters the cycle tilted.

## Could not verify
Build and unit-test run (read-only, nothing built); make check_format; commander behaviour with a selected external mode
that publishes no motors (M1); that the commander does reject the switch through mode_req_other in the current checkout
for a mode registered via this path (read externalChecks.cpp only); flight response of the restored blend at re-entry.
