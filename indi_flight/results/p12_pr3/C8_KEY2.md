# C8 second key (independent review), branch pr/indi-control, worktree /tmp/indi_pr_control

## 1. C8D production equivalence (a967fe5a05..f2a8c2d12f)

Production call graph: the only non-test user of IndiAccelControl is IndiPositionLoop (src/modules/mc_indi_control/IndiPositionLoop.cpp:76 setLimits via setConfig, which the ctor at :57-60 calls with Config(); :235-252 builds Input and calls update). grep of src (excluding IndiAccelControlTest.cpp) for accel_only, z_only, thrust_dir, setBlendHold, _blend_hold, setGains, .p_ref, .v_ref, _vel_xy_max finds no remaining reference in INDI code (hits are unrelated adc v_ref / other PID setGains).

Pre-change values production used (a967fe5a05 IndiPositionLoop.cpp): accel_only = true (always, set unconditionally), z_only = default false (never set), thrust_dir/p/v/p_ref/v_ref never set, setGains never called, setBlendHold never called (so _blend_hold stays false, the member default; written only by the setter).

update():
- early check: `(!in.accel_only && (!allFinite(p)||!allFinite(v)))` = false with accel_only true; remaining terms unchanged. Same reject set.
- z_only validation block: only entered if z_only (false). Removed unreachable. n_dir only used in z_only branches.
- p_term / v_ff: both `(!accel_only && ...) ? .. : 0` = 0 in production, and only fed v_sp. v_sp block (xy norm scale, z constrain with _vel_*) only fed a_c's non-accel_only arm. a_c(i) = accel_only ? a_ref(i) : ... = a_ref(i). New `const Vector3f a_c = a_ref;` identical; out.a_c = a_c (cpp:472) and t_c = t_f + (a_c - a_f) (cpp:379) unchanged. No other use of v_sp/p_term/v_ff/_vel_* before the change (grep of the old file).
- blend_frozen: `_blend_hold || ...` with _blend_hold always false = new expression. Comment/out doc updated only.
- tilt: z_only false -> old else branch, now unindented, same arithmetic. clamp: `c > c_max && z_only` false -> old `else if (c > c_max)`, new `if (c > c_max)`; the rest of the chain (else-if for c < c_min etc.) not touched by the diff. omega_ff: `_jerk_ff && !z_only && c >= kMinThrustForFf` = `_jerk_ff && c >= ...`.
- State: removed members (_k_pos,_k_vel,_vel_*,_blend_hold) were never read on the production path any more; no state written differently (no change to any filter / blend / jerk history statement).
setLimits(): the validation expression is textually unchanged (still checks the three vel args, so an invalid vel arg still makes the call a no-op: same as before); only the three vel stores were removed and they were read only by the removed v_sp block. _tilt_max/_thr_min/_thr_max/_thr_xy_margin stores identical.
IndiPositionLoop::update(): only `accel_input.accel_only = true;` deleted (field gone); every other Input field assignment is unchanged; the line wrap of tilt_limited is token-identical. Ctor: unchanged source; it runs setConfig(Config()) which hits the same setLimits path; IndiAccelControl default member init loses removed members only.
Other hunks: indi_rate_control.cpp wrap (token-identical expression, same operator order), IndiControlCycle.hpp comment, McIndiControl.hpp wrap of a member declaration: no behaviour.
Cross-check with implementer disassembly claim (C8D_IMPL.md): consistent with the source argument; I did not redo the disassembly.
Verdict 1: AGREE. Note (MINOR-info, not a defect): setLimits keeps vel args that are only validated; documented in the hpp.

## 2. C8B tests vs C8B_SPEC
Spec items with a FIX (tests only), and what the commits contain:
- C1 6d motor path parity (98c8dd0cef, IndiRateControlTest.cpp:2511-2594): one test, cases landed / sample rate step / reset / cutoff change, compares torqueOfMotors(filtered motor state) with filtered measured torque to 1e-5 while measurementInUse(), more than 200 cycles compared per case. Reset and cutoff change are compared only after a 100 cycle settle window (spec expected all cycles; the difference is a real firmware property, see A-83). AGREE.
- C2 F2 clamp test (IndiAllocatorTest.cpp:466-480): asserts thrust_unachieved and scale_thrust == 1 - largest_increment/0.8 instead of the collective of u_state the spec named. The implementer's correction (u_state is the same with or without the clamp, only scale_thrust differs) is borne out by my break-check B below (u_state assertions of the old test do not fail on that line, the new line 478 does). AGREE.
- C2 F5(1) negative collective (IndiAllocatorTest.cpp:483-498): asserts saturated, scale_roll_pitch 0, scale_yaw 0, valid, u_state/u_cmd finite and in range. AGREE.
- C2 F5(2) ~0 collective with scale_thrust == 0 / thrust_unachieved: NOT delivered (dropped, C8B_IMPL.md item 4, reasoning given: a roll increment on a zero collective gives no reduction). The else branch `: 0.f` at IndiAllocator.cpp:519 stays untested. MINOR (spec item dropped with a stated reason, not independently disproved).
- C35 M3 redesign on a moving measurement (IndiPositionLoopTest.cpp:1777-1811): 2 Hz tone, setSampleRate 50 -> 80 Hz near the peak, one-cycle step bounded by A*omega*dt. AGREE.
Break-checks (production edited, built, run, reverted; `git diff --stat` empty after each and at the end; binaries rebuilt at HEAD and re-run, all green):
- A. IndiRateControl.cpp:455 motor delay write only when !landed: new test fails, "worst < 1e-5 actual 0.3326" (1 of 83 fails, the new one only).
- B. IndiAllocator.cpp:439 base = max(u_meas,0) (clamp to gain removed): new assertion IndiAllocatorTest.cpp:478 (scale_thrust) fails, plus the older ones at 513-515.
- D. IndiAllocator.cpp:506 clip at 0 removed (min only): F5 test fails at :494 and :496 (u_state -0.25 vs >= 0).
- C. indi_accel_control.cpp:71 `_force_lowpass.reset(_last_f_b)` -> reset(zero): M3 test fails at :1811 (also the older RedesigningTheFiltersDoesNotStepTheMeasurement).
- E. IndiRateControl.cpp:442 motor reseed after reset disabled: the new C1 6d test does NOT fail (it settles 100 cycles), but the existing ResetStartsTheFilteredMotorStateAtTheMotorState does. So the reseed is guarded, as the implementer implied.
Verdict 2: AGREE WITH MINOR (F5(2) dropped).

## 3. A-83
Row (ANOMALIES.md:53): status open; closing test = "C8K traces whether a mid-flight reset() or filter cutoff change can happen while the mode is active; if so FIX before freeze, else ACCEPT and state as limit".
These four commits do not meet that test: C8B only adds the test that documents the mismatch, C8D/C8N touch neither IndiRateControl logic. The C8K trace has not been done in the commits, so formally still OPEN.
My trace (evidence for C8K, not a closure):
- Cutoff change: IndiRateLoop::setConfig (IndiRateLoop.cpp:60) -> setFilterCutoffs only stores. It is reached from McIndiControl::updateConfiguration (McIndiControl.cpp:148) only via ConfigLatch::apply(_cycle_running) (McIndiControl.cpp:683, ModeActivation.hpp:120: not while the cycle runs) and at entry (McIndiControl.cpp:384) before _cycle.enter (:399) -> IndiRateLoop::reset -> resetToSteadyState (indi_rate_control.cpp:274-335), which calls designFilters and seeds measured and motor paths alike (motor_reset_pending cleared). So not reachable in flight.
- Reset: IndiRateLoop::reset (IndiRateLoop.cpp:80-82) calls reset() then resetToSteadyState, which reseeds both paths alike, so the 0.0037 mismatch (bare reset()) is not seen there. Mid-flight bare reset()/resetStates() only comes from the fault path of update() (indi_rate_control.cpp:244, 253: non-finite states/increment, after kFaultHoldCycles), the already ACCEPTed C1 1g case; measurement is then not in use until kMeasValidCycles valid cycles, where divergence is by design.
- Sample-rate redesign in flight (designFilters rate_changed) keeps both paths in step: test case "sample rate step" holds 1e-5 with no settle.
Conclusion: closing test not yet met formally (C8K not recorded); the trace points to ACCEPT as a limit (fault-recovery path only). Status: STILL OPEN until C8K is written.
Verdict 3: AGREE (open, evidence above).

## 4. Tests (build dir /tmp/indi_pr_control_build_s482, config px4_sitl_test, HEAD f2a8c2d12f; ninja said the INDI binaries up to date, the rest built now)
Run directly (gtest), all PASSED, 0 failed:
IndiAccelControl 52, IndiRateControl 83, IndiAllocator 41, IndiControlCycle 77, IndiPositionLoop 66, IndiRateLoop 28, MeasuredRotor 15, ModeActivation 19, ArmingCheckEvents 4, EstimatorResets 5, SetpointHold 14 (INDI total 404);
neighbours: AttitudeControl 21, AttitudeControlMath 3, PositionControl 17, ControlMath 9, ControlAllocationPseudoInverse 5, rate_control_test 1.
Counts match C8D_IMPL.md. (unit-indi_rate_control_test in the dir is a stale binary from 21:21, not a ctest target, ignored.)
Not run: the other ~100 unrelated unit targets of the repo (EKF etc., untouched by these commits). SITL px4 not rebuilt.
Verdict 4: AGREE.

## 5. Format
`make check_format` in /tmp/indi_pr_control: "Format checks passed" (whole repo, which covers every changed file; run after the break-checks, worktree clean). Verdict 5: AGREE.

## 6. F-10 on the diff (24ca6854a8..f2a8c2d12f, added lines and commit messages)
- grep of added lines and the four commit messages for D-nn, A-nn, Cnn/C8x, Snnn, gate, freeze, F-nn, indi_flight, indi_project: no hit. Trailers: only `Assisted-by: Claude Code`, no Co-Authored-By.
- Added test comments are short and explain a non-obvious number (IndiAllocatorTest.cpp:467-468, :484; IndiRateControlTest.cpp:2514-2517, 2562, 2589); no doubts.
- MINOR: C8N (15e226b631) reflow of long comments to 120 columns left one- or two-word orphan lines: indi_accel_control.hpp ("outputs.", "ignored."), indi_rate_control.hpp ("it, as"), IndiPositionLoop.cpp setConfig ("// the" on its own line before "// collective blend of ..."), jerk/derivative comments in test files ("// derivative", "// path;", "// 0.15", "// forgotten"). Cosmetic, but they read as noise; rewrap or join. The "ignored." orphan in the Limits doc is from C8D.
- MINOR: indi_accel_control.hpp Limits doc now says "vel_*_max > 0 (only checked, not applied)": setLimits keeps three arguments that do nothing but veto the call. Behaviour-preserving by design (stated in C8D_IMPL.md), follow-up candidate.
Verdict 6: AGREE WITH MINORS.

## Summary
BLOCKER 0, MAJOR 0, MINOR 3 (F5(2) dropped; orphan comment wraps; dead vel args in setLimits). A-83 still open (C8K trace pending, evidence favours ACCEPT).
Unverified: C8D equivalence is by source trace (and implementer's disassembly note, not redone); no SITL flight/replay; other ~100 unrelated unit targets not run; px4 SITL binary not rebuilt; F5(2) unreachability not independently re-derived.
