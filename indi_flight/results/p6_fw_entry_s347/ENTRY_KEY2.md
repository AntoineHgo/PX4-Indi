Key 2 of 5bc955f99b: AGREES

Reviewer: independent second key, coded against "## D-Q56-ENTRY" of indi_flight/DECISIONS.md, implementer notes not read.
Worktree /tmp/indi_pr_control stayed clean at 5bc955f99b (all mutations reverted, build dir rebuilt from the clean tree).
Findings: BLOCKER 0, MAJOR 0, MINOR 6.

All paths below are relative to /tmp/indi_pr_control/src/modules/mc_indi_control unless stated.

## 1. Seed value at entry

Code: IndiPositionLoop.cpp:84-88, `_demand_m_s2 = Dcmf(q_d) * f_b + (0, 0, g)`.

Frame and sign: correct.
- The accelerometer measures f_b = R^T (a - g_vec) in FRD. NED has z down, so g_vec = (0, 0, +g) and a = R f_b + (0, 0, g).
- The formula is the same as `a_f` in src/lib/indi_accel_control/indi_accel_control.cpp:409 (`R * f_bf + Vector3f(0, 0, kGravity)`).
- a_ref is the kinematic acceleration, not the specific force. PositionControl::_acc_sp excludes gravity (mc_pos_control/PositionControl/PositionControl.cpp:214-220), and `a_c = a_ref` in accel_only mode (indi_accel_control.cpp:363).
- Hover check: f_b = (0, 0, -g) gives seed (0, 0, 0). A gravity sign flip is caught by 5 tests.

Raw or filtered: `state.specific_force_body_m_s2` comes from `_acceleration.xyz` (McIndiControl.cpp:324). That is the `vehicle_acceleration` topic, a single sample.
- It is low-passed by the sensors module at IMU_ACCEL_CUTOFF (default 30 Hz, imu_accel_parameters.yaml).
- It is not filtered by the INDI law's own filter (MC_INDI_POS_LPF, 10 Hz, 2nd order).

Should the seed use the filtered acceleration the INDI law uses? It cannot at the instant of reset.
- Nothing in the module feeds that filter before entry. `sampleSpecificForce()` is never called outside the library test.
- The control-rate filter is seeded in `_accel_control.reset(state.specific_force_body_m_s2, ...)` (IndiPositionLoop.cpp:78, indi_accel_control.cpp:164) from the same single sample.
- So the filtered value at entry equals the raw sample. The seed is exactly as good as the existing filter seed, and a_c - a_f is about 0 on the first cycle. That is the bumpless property.

Residual effect of a noisy seed s0 = A + e, where A is the true acceleration and e the sample error:
- a_f settles to A within about 30 ms (10 Hz, 2nd order).
- a_c stays near s0 and moves towards the demand at J. The INDI increment t_c = t_f + (a_c - a_f) therefore carries e for about |e|/J seconds. Before this commit the e from the seeded filter decayed with the filter time, about 30 ms.
- Entry in hover (demand about 0), J = 30:

| e (m/s2) | duration (s) | extra velocity, e^2/(2J) (m/s) | tilt demand error, atan(e/g) (deg) |
|---|---|---|---|
| 1 | 0.03 | 0.02 | 6 |
| 3 | 0.10 | 0.15 | 17 |
| 5 | 0.17 | 0.42 | 27 |

- Entry at speed: e only shifts the start of the ramp by |e|/J, with the same tilt transient.
- Sensor error at the 30 Hz cutoff on a 5-inch quad is about 0.5-1 m/s2 rms in normal vibration. At 5x that is e = 2.5-5 as a typical-to-peak sample.
- The effect is bounded and transient, not a blocker. It is the new behaviour the spec asks for ("starts from the measured acceleration"), but it makes a single-sample error persist about 5x longer than before.

MINOR-1 (IndiPositionLoop.cpp:84). Recommendation, one of:
- keep the INDI force filter warm while the mode is inactive (feed it every vehicle_acceleration sample) and seed the demand from its output, or
- average the last few pre-entry samples.
Not required for this evidence flight. Check the first 0.3 s of the entry log for tilt-demand jitter before the first cycle in vibration.

## 2. Limiter logic

IndiPositionLoop.cpp:99-112 (limitDemand), 151-159, 182-183. All correct.
- Vector step: step = demand - previous, |step| <= J*dt, direction preserved by scaling the vector (not per axis). Equality holds while limited.
- Release: `caught_up = !(norm > max_step)`. It releases on the first cycle where the remaining step is at most one J*dt, so the demand never jumps by more than the limit. `_entry_limit_active = still_limited` is permanent for the activation, because the limiter is not re-entered once false.
- Held and rejected cycles do not advance:
  - dt outside [kMinDt, kMaxDt], including NaN, returns at the top (:116).
  - a tiny or non-finite q returns before any state change.
  - `_position_control.update()` false returns before the limiter.
  - `_accel_control.update()` false returns at :179 before `_demand_m_s2` is written (:182).
- Non-finite demand: `PositionControl::update` returns false unless `_acc_sp.isAllFinite()` (PositionControl.cpp:124). A NaN or inf demand therefore never reaches `limitDemand`. The `!(norm > max)` form would release on NaN, but that is unreachable.
- dt = 0 or NaN: rejected before use, so `max_step/step_norm` and `/dt_s` are safe (dt >= kMinDt).
- Non-finite seed (non-finite f_b at entry): `_entry_limit_active = false`, so the limiter is skipped. The accel-control reset substitutes (0, 0, -g), so this is safe.
- Re-arm on every activation: McIndiControl.cpp:626 calls `enterMode`, which calls `_cycle.enter` (:331), which calls `_position_loop.reset` (IndiControlCycle.cpp:119). That is the only entry path, so every activation re-arms. A parameter update (`setConfig`) updates J without re-arming, which is fine.
- `isValidPositionConfig` requires J finite and > 0. It is evaluated on the parameter-update path (McIndiControl.cpp:122) and at entry (:317), where the return value is ignored. That is the existing pattern for every other config field.

## 3. Jerk feedforward

IndiPositionLoop.cpp:152, 106, 169-171.
- Limited cycles: j_ref = (commanded demand - previous demand)/dt, which is J along the step direction. That is consistent with the commanded demand. The setpoint jerk is dropped while limited.
- The release cycle uses the setpoint jerk again with a demand step of at most J*dt. The acceleration is continuous. The jerk (hence omega_ff = j.y_b/c, about 3 rad/s at J = 30 and c about g) steps from J to the setpoint jerk. This is inherent to an acceleration ramp and not a defect.
- The limited jerk magnitude is at most 30-50, and kMaxJerk is 50 per axis, so the clamp in IndiAccelControl does not distort the ramp. The yaml maximum (50) equals kMaxJerk.

## 4. Parameter MC_INDI_ENT_JERK

mc_indi_control_params.yaml (end of file), McIndiControl.cpp:112, McIndiControl.hpp:251.
- Unit m/s^3 (same unit text as other PX4 jerk parameters), min 1, max 50, default 30, decimal 1. Good.
- Wiring: ParamFloat -> positionConfig() -> `setPositionConfig` at the parameter update and at entry -> `setConfig`. Correct.
- parameters.instructions.md applied:
  - `long` partly restates the short text and the unit ("changes by at most this per second").
  - It does not say the limit is released after catch-up for the rest of the activation, which is the one fact that matters for configuration.

MINOR-2 (yaml long). Suggested: "Until the acceleration demand has caught up with the position controller. Applies once per mode entry."

MINOR-3 (docs/en/flight_modes_mc/indi.md:89). Every other parameter in that page is a link to `../advanced_config/parameter_reference.md#NAME`. The new one is plain backticks. docs.en.instructions.md: use the link style.

MINOR-4 (duplicated default). The 30 appears three times: `Config::entry_jerk_limit_m_s3{30.f}` (IndiPositionLoop.hpp:80), `_entry_jerk_limit_m_s3{30.f}` (IndiPositionLoop.hpp:157) and the yaml. The member default is dead after `setConfig`. Initialise the member from `Config()` or leave it uninitialised-safe via a named constant.

## 5. Tests

Build and run at 5bc955f99b, all pass:

| Binary | Result |
|---|---|
| unit-IndiPositionLoop | 42/42 |
| unit-IndiControlCycle | 15/15 |
| unit-IndiAccelControl | 63/63 |
| unit-IndiAllocator | 19/19 |
| unit-indi_rate_control_test | 77/77 |
| unit-IndiRateLoop | 27/27 |
| unit-MeasuredRotor | 15/15 |
| unit-SetpointHold | 14/14 |

astyle with Tools/astyle/astylerc on the 7 changed C++ files: Unchanged (clean).

Mutations (one at a time, each reverted):

| Mutation | Result |
|---|---|
| Seed at zero | caught (EntryDemandStarts..., NewEntryRearms...) |
| Seed gravity sign flipped | caught (5 tests) |
| No release (limit always active) | caught (EntryLimitReleases...) |
| No re-arm on reset | caught (NewEntryRearms... and 3 others) |
| Feedforward not the commanded jerk, or sign flipped | caught (EntryRateFeedforward...) |
| Fixed dt instead of the cycle dt | caught (3 tests) |
| Config value ignored | caught (many tests, including IndiControlCycle) |
| Seed without the Dcmf rotation | NOT caught |
| Seed with the transposed rotation | NOT caught |
| Demand advanced before `_accel_control.update` (a rejected accel update still advances) | NOT caught |
| Per-axis clamp instead of the vector clamp | NOT caught |
| Release threshold 2x J*dt instead of 1x | NOT caught |

Behaviours with no failing test:
- MINOR-5, seed rotation by q_d (IndiPositionLoop.cpp:86). Every entry test uses identity q (IndiPositionLoopTest.cpp:104 `hoverState`), so a missing or transposed rotation passes. Add one entry test with a tilted/yawed q and a body-frame force whose NED acceleration is known.
- MINOR-6, three more cases not tested:
  - the vector clamp with a multi-axis step (the tests only step along x);
  - the exact release step: a demand within one J*dt, and just outside it, behaves differently;
  - the rejected-cycle test only covers the dt path (the early return), not the `_accel_control.update` failure (invalid f_b with `specific_force_valid = true`, :179).
- IndiControlCycleTest sets J = 1e6 (IndiControlCycleTest.cpp:106), so no cycle-level test exercises `enter()` re-arm. The McIndiControl wiring has no unit test (module code is build-checked only).

## 6. F-10

The diff has no project ids, session or question ids, or paths in code, comments or the commit message. A grep for S3xx, Qnn, Gn.x, indi_flight, /tmp, /home, probe, draw and campaign found nothing. Names are explicit (`entry_jerk_limit_m_s3`, `limitDemand`, `still_limited`, `kEntryJerk_m_s3`). Comments are short. The commit message follows the repo format. astyle is clean.

## Verdict

AGREES. No BLOCKER or MAJOR. The seed frame and sign are right, the limiter logic is correct and not re-enterable, and the feedforward is consistent. The residual risk is the raw single-sample seed (MINOR-1, quantified above), and the test gaps in MINOR-5 and MINOR-6 are cheap to close.
