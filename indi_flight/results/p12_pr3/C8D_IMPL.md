# C8D impl (unused accel paths)
Commit f2a8c2d12f on pr/indi-control (parent a967fe5a05), not pushed. One commit, trailer `Assisted-by: Claude Code`.

## Removed (grep of src/ outside *Test.cpp: only IndiPositionLoop.cpp sets accel_only=true; nothing else sets any of these)
- IndiAccelControl::Input: p, v, p_ref, v_ref, accel_only, z_only, thrust_dir. a_c is now a_ref (the only production path).
- update(): v_sp/p_term/v_ff block, z_only validation, z_only tilt/clamp/omega_ff branches, the early p/v finiteness check.
- setGains(), _k_pos, _k_vel. setBlendHold(), _blend_hold (blend_frozen no longer ORs the hold flag).
- _vel_xy_max, _vel_z_up_max, _vel_z_down_max storage (only used by v_sp). setLimits() KEEPS the vel_* arguments and their validation, because an invalid vel value made the whole call a no-op and production passes them. They are now only checked, not applied (documented). Dropping the arguments would be a follow-up that changes validation.
- IndiPositionLoop.cpp: `accel_input.accel_only = true;` deleted.
- 5 non-test lines >120 cols wrapped (indi_rate_control.cpp:595, IndiPositionLoop.cpp tilt_limited, McIndiControl.hpp:179, IndiControlCycle.hpp:327, indi_accel_control.hpp Limits doc). No raw non-test line >120 left in the three INDI dirs (tab=1 count). make check_format passes (4 s), fix_code_style.sh run on the changed files.

## Tests (before -> after), all pass
IndiAccelControl 68 -> 52 (16 dropped), others unchanged: IndiRateControl 83, MeasuredRotor 15, ModeActivation 19, ArmingCheckEvents 4, IndiAllocator 41, IndiPositionLoop 66, IndiRateLoop 28, EstimatorResets 5, SetpointHold 14, IndiControlCycle 77.
Dropped (only exercised removed paths): 12 IndiAccelZOnlyTest tests (all of the fixture), ReferenceHandlingAndVelocityLimits, IndiAccelBlendTest FrozenOnLandedHold, FrozenAtBypass, FrozenAtHoldReleaseSingleCycle.
Adapted: fixture SetUp/hoverInput lose setGains and p/v/p_ref/v_ref; AccelOnlyEntryStartsAtARef -> ThrustFollowsARefStep; NonFiniteInput test loses the p and v cases (7 -> 5); NoDriftAfterResetWithoutHold -> NoDriftAfterReset and NoCollectiveStepAtBypassEdgeModuleConvention lose the hold calls (same checks).
(Baseline counts taken at a967fe5a05 in /tmp/c8d_counts_before.txt, after in /tmp/c8d_counts_after.txt.)

## Disassembly (method as C8N: objdump -d -r per function, both builds; before /tmp/c8d_before_x, after /tmp/c8d_after)
The plain comparison (c8n_cmp.py) reports many diffs because IndiAccelControl shrinks: member offsets shift in every function that touches it, and .LC constant labels renumber. /tmp/c8d_cmp3.py masks displacements, immediates, .LC numbers and registers; remaining differences below.
SITL objects: 134 functions: 83 byte-identical, 43 offsets-only (member displacement or constant label renumbered, same instruction sequence), 4 changed, 4 removed. Unit-build objects: 547 functions: 514 identical, 25 offsets-only, same 4 changed, 4 removed.
Offsets-only functions: the rest of IndiAccelControl (reset, resetJerkHistory, sampleSpecificForce, setBlendTimeConstant, setFilter, setThrustModel, bodyzToAttitude, updateJerkDifference, LowPassFilter2p helpers), IndiPositionLoop members other than update/ctor, IndiControlCycle (accelerationSetpoint, enter, onAttitudeReset, positionLost, retainLearned, setPositionConfig, updatePosition, updateRate) and all McIndiControl members and the McIndiControl ctor/dtor: the nested IndiAccelControl member sits at a lower size so later members move; no instruction changed.

Changed or removed (reason, production outputs unchanged):
- IndiAccelControl::update: drops the accel_only/z_only/p/v/gain/hold branches. In production accel_only is true, z_only false, hold flag never set, so a_c = a_ref, tilt/clamp/omega_ff take the former else-branches, blend_frozen is the same OR without the always-false term.
- IndiAccelControl::setLimits: the three stores of the vel_* limits are gone (nothing read them any more); validation and the tilt/thrust stores are identical.
- IndiPositionLoop::update: 14 fewer instructions, all stores that initialised the removed Input fields (p/v/p_ref/v_ref NaN defaults, accel_only, z_only, thrust_dir); the rest is instruction scheduling and register allocation. Inputs actually read by the library are written as before.
- IndiPositionLoop::IndiPositionLoop(): IndiAccelControl() constructor is now inlined (it was an out-of-line call) and initialises the same members minus the removed ones.
- REMOVED: IndiAccelControl::setGains, IndiAccelControl::IndiAccelControl() out-of-line copy (inlined into the position loop ctor), two matrix template instances (Vector::norm, Matrix slice ctor) that only the removed branches used.
Test objects excluded.

## SITL
`ninja -C build/px4_sitl_indi px4` links.

## Unverified
- Equivalence of IndiAccelControl::update and IndiPositionLoop::update is argued from the source diff plus the instruction multiset (only removed-field stores differ), not an instruction-by-instruction proof; unit tests pass. No SITL flight, no replay run.
- Only the 11 INDI unit binaries were run.
- Remaining stale text: indi_accel_control.hpp doc of the Limits vel args is the only trace of the velocity limits; config still passes them from IndiPositionLoop::setConfig.
