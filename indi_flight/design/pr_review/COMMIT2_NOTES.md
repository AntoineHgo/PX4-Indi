# Commit 2 notes: rate module consumes the allocator's measured torque

Firmware commit 85f874b526 `refactor(mc_indi_rate_control): consume measured torque from control_allocator`;
tooling commit c67467bc00 `chore(indi-flight): rename rotor speed parameters in bench params`.

## Files (firmware commit)
- Removed: IndiMeasuredTorque.{cpp,hpp}, IndiMeasuredTorqueTest.cpp (matrix copy, frozen/stale rpm detection, esc_status and
  actuator_motors polling, actuator_torque_measured publication, ActuatorEffectivenessMultirotor member).
- New: IndiMeasuredTorqueGate.hpp (isSampleFresh moved here, isUsable = valid && fresh && finite) + IndiMeasuredTorqueGateTest.cpp.
- IndiErpmArmingCheck.{hpp,cpp,Test}: new inputs (see below). CMakeLists: library IndiMeasuredTorque -> IndiMeasuredTorqueUse.
- McIndiRateControl.{hpp,cpp}: subscription `actuator_torque_measured`, `updateMeasuredTorque()` is one `update()` at the same
  place in the cycle as before (end of cycle, after the torque setpoint publication), param_find CA_ROTOR_W_MAX, new event
  texts, usage text. mc_indi_rate_control_params.yaml: MC_INDI_W_MAX and MC_INDI_ERPM_FRZ removed; texts "Only used when
  CA_ROTOR_W_MAX is set". MC_INDI_ERPM_DLY and MC_INDI_ERPM_TO kept (the law uses both).
- ROMFS 4040_gz_quad5in: `CA_ROTOR_W_MAX 2700` (same value). CA_RPM_FRZ_T not set: its default 0.5 s equals the old ERPM_FRZ default.
- Outside the stated scope, one-word renames needed so the commit does not break INDI flight: mc_indi_pos_control
  (`param_find("CA_ROTOR_W_MAX")`, it read MC_INDI_W_MAX for the mean rotor thrust) and a comment in msg/IndiPosStatus.msg.
  Both disappear with the removal of that module (commit 4).

## Normalisation check (design "What would overturn this", A): no difference
Old: `(E * (u - trim)).emult(scale)` of a pseudo-inverse allocation set up with the multirotor effectiveness (0.05 row zeroing,
normalize_rpy, one zero allocation for the scale), torque = elements 0..2, u = clamp((omega/W_MAX)^2, 0, 1), same mapping
(`actuator_function - MOTOR1`, `esc_online_flags` bit j). New (commit 1, MeasuredRotorControl::compute): the same expression with the
live allocator's effectiveness/trim/scale, torque = elements 0..2. Same sign and units (normalised like vehicle_torque_setpoint).
Known intended difference (accepted in commit 1): a handled-failed motor is zeroed in the matrix and not required.
No numeric comparison of old vs new on a log was run (unverified, see below).

## Age bound
The law keeps `MC_INDI_ERPM_TO` (default 0.02 s) applied to `now - timestamp_sample`, exactly as before; 20 ms is also the old
sample age limit (SAMPLE_MAX_AGE_US, now inside the allocator). The old module recomputed every rate cycle, so `valid` dropped
after 20 ms whatever ERPM_TO was; now `valid` cannot expire in the topic, so ERPM_TO is the only bound. With ERPM_TO > 0.02 the
measured torque is therefore used up to ERPM_TO after the last sample (before: 20 ms); at the default there is no change.
Modelled fallback (complementary blend, modelled actuator state) is untouched: `measurement_valid` false -> same path.

## Arming check
`IndiErpmArmingCheck::evaluate(rotor_speed_max, const actuator_torque_measured_s *, now, timeout, armed)`. Armed: never refuses.
W_MAX not > 0 (0, negative, NaN): refuse, event "set CA_ROTOR_W_MAX and the rotor geometry". Topic never received (nullptr),
num_rotors 0, or oldest sample older than ERPM_TO: refuse, new event "no rpm telemetry from the motors". Not valid or a bit of
the first min(num_rotors, 8) motors missing in motor_valid_mask: refuse, event with the missing-motor mask (old text kept).

## Tests (all via indi_project/docker/run.sh, build/px4_sitl_test)
New unit tests (they need no uORB runtime, so unit not functional): unit-IndiErpmArmingCheck 9, unit-IndiMeasuredTorqueGate 7.
Break-checks (break, rebuild, run, restore; final 9 + 7 pass):
- gate age check removed: 3 fail (Stale, Future, DegenerateTimeout); valid ignored: 1 fail; finite check removed: 1 fail.
- arming W_MAX 0 accepted: 1 fail; missing topic accepted (nullptr guard removed): test binary crashes on nullptr (counts as fail);
  stale accepted: 1 fail; motor mask ignored: 2 fail; valid flag ignored: 1 fail.

## Build and test results
- `make px4_sitl_default`: rc 0, 0 warnings (rebuild of the touched modules, log grep).
- unit: IndiInjection 10, IndiInjectionStep 8, IndiRateFeedforwardGate 6, IndiRateSetpointSource 3, IndiRateSetpointWatchdog 6,
  IndiTorqueStampTracker 6, indi_rate_control_test 77; functional MeasuredRotorControl 16: all pass.
- Tools/astyle/check_code_style.sh on the changed C++ files: clean. F-10 grep on added lines: only licence text.
- Zero diff vs main in src/lib/control_allocation, mc_rate_control, mc_att_control, mc_pos_control, commander: confirmed.

## Tooling commit
Pinned by hash in indi_flight/results/*/chain_freeze.sha256 (59 pins), therefore left unchanged: bench/params/quad5in_indi_g1.params,
run_scenario.py (renames CA_R_W_MAX to MC_INDI_W_MAX at line 1027), run_validity.py (alias + tests/test_run_validity.py).
Changed: bench/params/quad5in_indi_defaults.params only (W_MAX -> CA_ROTOR_W_MAX, ERPM_FRZ -> CA_RPM_FRZ_T). Left because they
read old logs or compare frozen files: g5_rows_key2.py, s5_gap_check.py, g7_defaults_diff.py, margins_models.py (comment).
Consequence: run_scenario.py would set a parameter that no longer exists; any new bench run on this firmware needs it updated
first (and a new freeze). test_g3_refly_s212.py not run (no pytest).

## Unverified
- No SITL flight or ulog: topic rate, valid = true and equal torque values old vs new are not shown. A SITL run with
  CA_ROTOR_W_MAX 2700 should confirm the INDI path uses the measured torque (indi_rate_status.measured_torque_in_use).
- Timing: read happens at the same point as the old poll, but the value now carries the allocator's publication delay;
  the 'no extra delay' claim (A2) rests on commit 1 reasoning, to be checked with MC_INDI_ERPM_DLY margins in a flight.
- NuttX targets not built.

## Key 2 fixes
Fix commits 7c801d1181 (behaviour) and ec1331b61e (test and rename), on top of 85f874b526; findings in COMMIT2_KEY2.md.
- MAJOR 1: `updateMeasuredTorque()` moved from the end of Run to just before `runIndiRateControl()` (inside the rates-enabled
  branch, after the allocator feedback update). The allocator run for setpoint k-1 is done by then, so the age equals the old
  esc_status poll. Arming check and `measured_torque_in_use` unchanged: the arming check reads `_torque_measured` earlier in Run
  (value of the previous cycle, far inside the 20 ms bound); the status field is set inside the rate law from the gate result.
  The read still only happens while rates control is enabled, as before (the old poll was in the same branch).
- MINOR 2: MC_INDI_ERPM_TO yaml max 0.5 -> 0.02. No value above 0.02 in indi_flight/bench, ROMFS or src (bench defaults 0.02), so
  no clamp in the gate was needed. The old 20 ms sample limit now holds again for a message that stays valid after telemetry stops.
  Not testable in the gate (the gate takes any timeout); added a gate test for the 19.5 ms / 20.5 ms boundary at 0.02.
- MINOR 4: quad X tests with fixed values in MeasuredRotorControlTest (hover: zero torque and thrust -0.25, one motor faster for
  the 4 sign sets, diagonal pair yaw +-0.12), ported from the removed test; plus negative frozen window and saturated constant
  command (already covered: constant command stays valid, saturation dip frozen, window follows config).
- MINOR 5: CMake library IndiMeasuredTorqueUse -> IndiMeasuredTorqueGate. Docs finding (MINOR 3) left for a later docs commit.
- Tests (run.sh, build/px4_sitl_test): ctest on Indi|indi_rate|MeasuredRotor: 14/14 pass (functional MeasuredRotorControl 21 tests,
  gate 8). `make px4_sitl_default` rc 0, 0 warnings, twice (after each commit). astyle check clean on the changed C++ files.
- Break-checks: gate age bound loosened by 1 ms: 3 fail (Stale, new boundary test, Degenerate); restored. Quad X fixture with
  one rotor y position flipped: 3 QuadX tests fail while the allocator round-trip tests stay green (the coverage gap of the
  finding); restored.
- Not verified: SITL log of now - timestamp_sample (the timing fix is by construction, queue order), NuttX targets.

DONE
