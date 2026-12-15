# C3/C4/C5 + C2FT key 2 (code vs D-PR3-C3/C4/C5/C2F), worktree /tmp/indi_pr_control, read-only

Verdict: AGREE WITH MINORS. No BLOCKER, no MAJOR.

## C3 (ae07ae5f55)
- Increment zero: McIndiControl.cpp runRate `input.landed = landed || ground_contact`; indi_rate_control.cpp torque_increment
  `landed ? 0.f : constrain(...)`. Feedback ramp/resets untouched. Collective follows thrust: thrust increment path not touched;
  test LandedHasNoTorqueIncrement... asserts -thrust_setpoint.z == position.thrust while landed.
- Thrust setpoint: IndiControlCycle.cpp updateRate (single return, so set every cycle): collective = constrain(-(B*u_state)(3), 0, 1),
  xyz (0,0,-collective), NaN -> 0. McIndiControl publishThrustSetpoint: timestamp_sample = _angular_velocity.timestamp_sample, called
  from runRate, which runs every gyro update while _mode_active && _cycle_running.
- Gate on !flag_control_allocation_enabled: no gap, no double publish. DirectActuators sets nothing (setpoint_types.cpp:51-53), so
  rates_enabled=false and mc_rate_control publishes nothing (it is the stock publisher, MulticopterRateControl.cpp:192/273); while
  allocation_enabled is still true (commander has not applied the direct setpoint) the stock chain publishes and this module does not,
  same condition as publishMotors/outputs_published. Land detector validity window is 1 s (MulticopterLandDetector.cpp:229), the
  one-cycle enterMode gap is harmless. MINOR M1: if the mode ever ran with allocation_enabled true AND mc_rate_control not running,
  there would be no thrust setpoint; not reachable with the stock mode table.

## C4 (f90b26eabe)
- u_state(i) = gain(i) * actuatorModelState(i) for weight==0 (IndiControlCycle.cpp ~l.258-276); model is advanced inside updateGain
  (IndiAllocator.cpp:307-308) with the command of the previous cycle, so current-cycle timing; command units -> state units by gain,
  same convention as base clamp (IndiAllocator.cpp:501-502 u_cmd = u_state/gain).
- Moving updateGain before the loop is safe: updateGain consumes only u_meas, _u_prev, saturated, dt, blend_complete (none depend on
  u_state). Previously u_state loop did not feed it either. Gain is read after updateGain (restoreOnUnusable restore included), so
  u_state uses the restored gain consistently. Gain learning skips non-usable motors (IndiAllocator.cpp:319 continue), so the model
  never feeds learning during the stale window; blend_complete gates it afterwards (unchanged).
- Recovery blend start = u_model_state at the weight 0->positive edge: continuous with the stale-window value. Consistent.
- MINOR M2: _u_state_prev is still written/used elsewhere but no longer the stale source; comment in header updated, fine.

## C5 (90afa574f0)
- Every vehicle_acceleration sample (McIndiControl.cpp:641-645) -> cycle.sampleSpecificForce -> IndiPositionLoop::sampleSpecificForce
  forwards once to _accel_control.sampleSpecificForce (IndiPositionLoop.cpp:126) before the seed EMA (kept as a separate raw-sample
  EMA for entry only, allowed by spec). Non-finite samples dropped before the filter. Position update: indi_accel_control.cpp:400-402
  uses _force_native_last when f_b_valid && _native_fed (now true). No second feed in update().
- Redesign: setSampleRate (IndiPositionLoop.cpp:90-102) ignores NaN/<=0/within 10 % of designed rate; else setFilter, which re-seeds
  each filter from its last output (indi_accel_control.cpp:86-99), so no output step; reference rate updated. Called from Run()
  only when _cycle_running after each learned-period update. Nothing else in the law changed (setConfig only stores two members).
- MINOR M3: setFilter at redesign resets the native filter's internal delay elements to the steady state of its last output (state
  loss, output continuous); a transient of the higher-order internal state is possible with a non-steady input. Not tested non-steady.
- MINOR M4: _acceleration_sub is a plain uORB::Subscription read once per gyro cycle; if two accel samples arrive between gyro
  cycles one is skipped (dt covers the gap). Wiring pre-existing, not part of this change; spec says "each sample once" which holds
  for samples seen. The McIndiControl call site of setPositionSampleRate has no test (agent says so too).

## Tests / break-checks (run by me, shared build dir, restored, git status clean, 48/48 pass after restore)
- C2FT (5c4aae6472): torqueOf(u_state_clamped) -> torqueOf(u_state) in updateRate: MeasuredStateAboveTheMotorGainGivesTheCommandOf
  TheStateAtTheGain FAILS (only that test; 47 pass). Test is a real key.
- C4 units: drop the gain factor in u_model_state: StaleMotorStateIsTheModelTimesTheGainOfThatMotor FAILS (only that test).
- Reading only (not re-run): C5 tone / redesign / no-step tests are on the lib, with the agent's four recorded break-checks; the tone
  test's unfed twin proves the margin. C3 tests assert zero vs >0.005 increment and z = -collective incl. reduced collective.
  C4 step test checks k=0 equals old command, k=1 small non-zero move, ~63 % at one time constant.

## F-10 style
- grep of added lines in the four commits for D-/C<n>/P12/gate/review/session/owner/indi_flight/indi_project: no hits. Comments short,
  names explicit (u_model_state, kRedesignRelativeChange). Assisted-by trailers present (5c4aae6472 names the model in parentheses,
  AGENTS.md only asks for the trailer).
