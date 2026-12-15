# C2F key 2 (code vs D-PR3-C2F, commit bac581dccc)

Verdict: AGREE WITH MINORS (one MAJOR on the test, no firmware blocker)

## Item 1: diff vs spec
The diff matches D-PR3-C2F: torque_meas (IndiControlCycle.cpp:278), rate_input.motor_state (:293) and the allocator base u_base (:302-306)
all use clamp(u, 0, gain) per motor with the same _allocator.gain(). Status fields (:327-331, u_state_feedback) stay unclamped. No other change.
- MINOR F1 :142,:157-161,:174 (enter/reset path): _u_state_prev, rate-loop reset torque/motor_state and the position-loop reset thrust still use
  unclamped u_meas. Spec silent; first cycle after entry with an over-gain motor starts from an unclamped base (torque_allocated_prev, filter seed).
  The per-cycle u_base clamp covers the allocation, so no wrong command; record, not fix.
- NOTE :302-306 the second clamp of motor_state_filtered is needed (filter lags a gain drop). Not a deviation.
- NOTE motor_state fed to the rate loop is clamped (filter now sees the clamped signal). Consistent with "one base"; spec lists torque/thrust only.

## Item 2: tests
Ran unit-IndiControlCycle in /tmp/indi_pr_control_build_s482 (incremental ninja, no rebuild from scratch): 42/42 pass. Worktree restored (git status clean).
Break-checks I ran:
- remove the allocator-base clamp (:305): new test FAILS (good).
- remove the feedback clamp (:278 and :293 back to u_state): new test still PASSES, all 42 pass.
- MAJOR F2: the test does not detect removal of the clamp in the feedback path, which is the C2F change. It compares delivered torque with
  output.rate.torque_cmd, and the allocator delivers torque_cmd whatever the feedback base (increment = cmd - clamped base). The test only guards the
  allocator-base clamp (already needed by C2/C1). The spec says "command = target", and with unclamped feedback torque_cmd itself is shifted by the excess.
  Fix: compare against an independent target, e.g. run the same inputs twice (motor 1 measured at gain + 0.15 vs exactly at gain) and assert
  torque_cmd and delivered torque are equal (or assert torque_cmd against the rate law value computed without the motor 1 excess). Break-check on :278/:293.
  Spec says "break-checked": the implementer's break-check reverted the whole file, so it did not isolate this.

## Item 3: thrust target on unclamped measured thrust
Recommendation: KEEP and RECORD (no fix inside C2F), with a correction of the stated reason.
- Physical: in the cycle update path the position-loop thrust is built from the accelerometer specific force and mean_u (:188-200), not from the
  motor base; it is an absolute target, and the thrust increment is target - B*clamped base (:312), so delivered thrust equals the target whatever
  the base. Nothing in the thrust path depends on the clamp, so there is no base mismatch to fix.
- An over-gain motor flags thrust_unachieved because the allocator limit [0, gain] (IndiAllocator.cpp:490-519) cannot reach what the accelerometer says
  is being produced, i.e. the learned gain is below the real one. That is the "gain learning must correct it" case, and the unclamped status keeps it visible
  (consistent with the spec Overturn clause). It was the same before C2F.
- The IMPL note ("position loop thrust follows the unclamped measured thrust") is imprecise: only the enter path (:174-175) uses B*u_meas; the update
  path does not. Only :174 would differ if clamped, and it is a one-shot seed (MINOR F1).

## Item 4: F-10 style
Comments short, no project ids, names explicit (u_state_clamped, u_base). MINOR F3: the Cycle loop clamping is written twice (:272-276, :303-306);
a small helper clampedToGain(u) would remove the duplication (optional). Commit message fine; Assisted-by trailer present.

## Unverified
Only unit-IndiControlCycle was run by me (not the other suites listed in C2F_IMPL.md). No SITL/log check of the over-gain behaviour.
