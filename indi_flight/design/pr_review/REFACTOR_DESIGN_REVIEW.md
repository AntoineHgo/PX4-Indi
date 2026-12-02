# Independent review of REFACTOR_DESIGN.md against the code (S271)

Scope: design note vs current firmware code. Written from the code and the owner plan (comment 7355967856 plus the
Q38 amendments in JOURNAL.md). REFACTOR_INVENTORY.md and DECISIONS.md were not read. Read only, no build or sim.
Verified at the start: `git diff main --stat` is empty for src/modules/control_allocator, src/lib/control_allocation
and src/modules/mc_pos_control, so the zero-diff baselines hold today.

Count: 0 BLOCKER, 5 MAJOR (A1, A2, B1, B2, D1), 9 MINOR (A3-A7, B3, B4, C1, D2).

## Section A: measured torque and thrust in control_allocator

### A1 MAJOR: the shadow allocation needs an explicit allocate() call, and a shadow is not needed at all
Evidence: the normalisation scale is lazy. `ControlAllocationPseudoInverse::setEffectivenessMatrix()` only sets
`_mix_update_needed` and `_normalization_needs_update` (src/lib/control_allocation/control_allocation/
ControlAllocationPseudoInverse.cpp:48-61). The pseudo-inverse and `_control_allocation_scale` are computed in
`updatePseudoInverse()` (same file :64-80), which only `allocate()` calls (:186-193). Today's rate module knows this: it
runs a zero-setpoint `allocate()` after each `setEffectivenessMatrix()` (src/modules/mc_indi_rate_control/
IndiMeasuredTorque.cpp:83-86). The note (A, bullet 3) says only "given the same setEffectivenessMatrix() call". An
implementation that follows the note literally gets scale = 1 (ControlAllocation.cpp:46), so torque and thrust are off by
the normalisation factor, silently. Note: ControlAllocator also calls `setHadActuatorFailure(true)` on a motor failure
(ControlAllocator.cpp:878-880, 890-892) which freezes the scale (PseudoInverse.cpp:70). A shadow that does not mirror it
recomputes the scale on the zeroed matrix after a failure, so its torque no longer matches the real allocator's. A
method change (PSEUDO_INVERSE or SEQUENTIAL_DESATURATION, ControlAllocator.cpp:168-200) deletes and recreates the real
instance, so the shadow would also have to be recreated. The shadow also needs `setActuatorMin/Max` (defaults 0 and 1,
ControlAllocation.cpp:46-48), because `setEffectivenessMatrix` clips trim and linearization point with them
(ControlAllocation.cpp:58-61).
Fix: do not build a shadow. `ControlAllocation` already declares `friend class ControlAllocator`
(ControlAllocation.hpp:261), so ControlAllocator can read `_effectiveness`, `_actuator_trim` and
`_control_allocation_scale` of `_control_allocation[0]` directly and compute `(E * (u - trim)).emult(scale)` itself.
Same matrix, same scale, same failure and dropped-axes state, no copy, no edit of src/lib/control_allocation, and the
equivalence is by construction. If a shadow is kept anyway, write into the note: zero-setpoint allocate(),
setActuatorMin/Max, setHadActuatorFailure mirror, recreate on method change, heap allocation (the lib comment at
PseudoInverse.cpp:50 warns about small work-queue stacks), and a unit test that feeds the real instance's
`getActuatorSetpoint()` and compares with the shadow torque.

### A2 MAJOR: one extra cycle of latency on the measured torque, so MC_INDI_ERPM_DLY no longer means what was flown
Evidence: today the rate module computes the measured torque inside its own Run and uses it in the same cycle
(McIndiRateControl.cpp:168-221 publishes and stores `_torque_measured`, consumed at :348-353). After the move the
allocator computes it after the rate module has published the torque setpoint (ControlAllocator.cpp:383 callback,
:465 publish), so the rate module reads the value of cycle k-1 in cycle k. `MC_INDI_ERPM_DLY` (default 1,
mc_indi_rate_control_params.yaml:152-160, "pure delay ... to match its latency to that of the filtered angular
acceleration") is applied on top, so the total delay is one cycle more than the validated one. Gate evidence for G2 to G6
(tuned with the old timing) is not carried over by the "K defaults" argument alone.
Fix: say it in the note; set the new default `MC_INDI_ERPM_DLY` to 0 to keep the total delay, or re-tune in P5/P6. Add
the item to "What would overturn this" (A).

### A3 MINOR: collective thrust equals mean u only when the mix column for thrust Z is uniform
Evidence: the allocator thrust scale is `norm_sum / num_non_zero` of `|mix(i, THRUST_Z)|` (PseudoInverse.cpp:132-150),
so `thrust_z = -ct * sum(u_i) * mean|mix_z|`. On a symmetric quad (all CA_ROTORn_KM/CT equal, balanced geometry)
`mean|mix_z| = 1/(N*ct)` and the result is -mean(u), equal to IndiEscThrust (IndiEscThrust.hpp:56-86, mean of the 4
motors). With unequal thrust coefficients or an off-centre rotor layout the pseudo-inverse column is not uniform and the
value differs from the plain mean. That is arguably the more consistent number (same normalisation as
`vehicle_thrust_setpoint`), but "any geometry otherwise" in the note is a claim, not a fact. Also the sign: thrust_body
is negative in FRD (`-thr.xyz[2]` is used at McIndiPosControl.cpp:125-126), IndiEscThrust and `in.mean_u` are positive.
The note should state `mean_u = -thrust_body[2]` and add a test: symmetric quad equals IndiEscThrust to 1e-6, asymmetric
case documented. IndiEscThrust also requires exactly motors 0-3 (:63-70); the new valid flag covers all rotors of
matrix 0, which is stricter for hex and unchanged for a quad.

### A4 MINOR: motor ordering and failed-motor behaviour
Evidence: matrix column i is motor i (actuator order, motors first, ControlAllocator.cpp:511-545) and the rate module maps
`esc.actuator_function - MOTOR1` to the same index (McIndiRateControl.cpp:194-204), so ordering is equivalent. The
failed-motor column zeroing (ControlAllocator.cpp:575-578) is applied before the 0.05 row zeroing (:596-609): the
note's "same" is right only if the measured computation hooks in at the same point (after both). The failed motor still
has rpm 0 and offline, so `valid` stays false after a failure as today; consider ignoring motors whose bit is in
`_handled_motor_failure_bitmask`, otherwise INDI drops to modelled torque after any handled failure.

### A5 MINOR: arming check inputs are not all in the message
Evidence: `IndiErpmArmingCheck::evaluate` needs `enabled()` (distinguishes "not configured" event text), the unusable
motor mask and the rotor count (IndiErpmArmingCheck.cpp:41-68). The message has `valid`, `motor_valid_mask`,
`motor_frozen_mask` only. "Missing topic = refuse" merges "CA_ROTOR_W_MAX = 0" and "allocator not running" and
cannot say which parameter to set. Fix: publish the topic with `valid=false` and a `not_configured` flag (or a
`num_rotors` field) even when CA_ROTOR_W_MAX = 0, but only while a consumer exists, or keep W_MAX=0 reporting in the
rate module by reading CA_ROTOR_W_MAX (parameters can be read across modules). Also fix the event text that names
MC_INDI_W_MAX (McIndiRateControl.cpp:290-294).

### A6 MINOR: timing, publishing rate
The allocator publishes on the same callback as today's measured torque (one per rate-controller cycle), plus the 50 ms
backup Run (ControlAllocator.cpp:309); no rate problem. Compute and publish only inside `do_update` or the esc poll
changes, otherwise a backup Run republishes an identical sample with a new timestamp. Cost: one 6x16 matrix-vector
product per cycle, only when CA_ROTOR_W_MAX > 0. `timestamp_sample` from the oldest esc sample keeps the
freshness check at the consumer (McIndiRateControl.cpp:350-351) unchanged.

### A7 MINOR: commit order, two publishers
Commit 1 makes the allocator publish `actuator_torque_measured` while the rate module still does, until commit 2. With
both W_MAX values set, two publishers interleave. Either stop the rate module publisher in commit 1 or have the
allocator publish only while MC_INDI_W_MAX is 0.

## Section B: INDI acceleration stage inside mc_pos_control

### B1 MAJOR: the list of what the stage must carry is incomplete
The note lists IndiAccelControl, StageMode, EKF reset edge, vehicle_acceleration and jerk feed-forward. The fork's
stage (McIndiPosControl.cpp:112-421) also depends on:
- `vehicle_thrust_setpoint` for the commanded collective: used for reset, Hold re-entry and bypass (:125-131, :219,
  :274, :413). This is not the measured thrust of section A.
- `control_allocator_status` saturation, which holds the collective blend (:173-183, :306).
- `vehicle_attitude` freshness and quaternion (:79-86, :193).
- Hold mode: zero-order hold of the last INDI setpoint, `storeHeld`, `_held_valid`, and the fallback hold thrust
  (:371-403, :434). This is what keeps INDI always on without a PID fallback when an input goes stale. The stock
  thrust is never published in Hold. Note: B must say Hold is kept.
- Position-control entry: `_pos_entry_pending` refresh of the held setpoint and loop restart (:216-235, :820-823),
  arm/disarm state reset (`shouldResetStageState`, :811-813, `resetStageState` :423-431), Hold-to-run restart (:238).
- Blend hold on landed, maybe_landed and modelled force (:319-320), acceleration freshness hysteresis
  (`kAccRecoverTime`, :194-209), `stageIntervalOk`/true dt for the library (:140-160), thrust limits and tilt limit passed
  to the library (:168-170), `z_only` handling with the zero thrust direction fix (:291-297), `in.a_ff` taken from the
  edited `_setpoint.acceleration` (:1088, after the takeoff and failsafe edits), `trackDegraded` and the
  `indi_pos_status` publication (:362, :391-399).
- Overwriting `local_pos_sp.thrust` with the INDI thrust (:356-358): mc_hover_thrust_estimator and land_detector read
  `vehicle_local_position_setpoint`.
Fix: add these to B as the stage's contract and give each an existing unit test (IndiStageModeTest already covers
selectStageMode and the reset predicates; those files stay).

### B2 MAJOR: MPC_INDI_EN=1 with MC_INDI_EN=0 cannot be decided reliably from the parameter, and "refused" is not enforced
Evidence: MC_INDI_EN is `reboot_required: true` (mc_indi_rate_control_params.yaml:5-13) and rc.mc_apps reads it once at
boot (ROMFS/px4fmu_common/init.d/rc.mc_apps:15-25). A parameter read in mc_pos_control sees the value set after boot,
not the controller that is running. Case 1: MC_INDI_EN changed to 1 without reboot, MC_INDI_EN reads 1, mc_rate_control
runs, the stage activates and the feed-forward is dropped silently (the exact thing the owner forbids). Case 2: reverse.
On a board without the rate module the parameter does not exist (`param compare -s` convention, rc.mc_apps:13) and
param_find returns PARAM_INVALID: handle it as refuse. Also the note only says "the stage does not activate and a
critical message names the cause": the vehicle then flies on the PID acceleration path with an INDI rate loop (or arms
and flies PID), which contradicts "no PID fallback".
Fix: decide at runtime from what is running: the rate module's liveness (`indi_rate_status` advertised and fresh, or a
field the rate module publishes), evaluated each cycle, not a parameter. Enforce with an arming refusal: the stage owner
cannot deny arming without commander, but rc.mc_apps can (a) not start the stage and echo an error when MPC_INDI_EN=1
and MC_INDI_EN!=1, and (b) the rate module's existing arming check can also refuse when it runs and MPC_INDI_EN is 0 only
if wanted. Document that MPC_INDI_EN is reboot_required.

### B3 MINOR: PID path, scheduling and integrator
- Scheduling: stock wakes on `vehicle_local_position` only (MulticopterPositionControl.hpp:106, Run :373-389). The fork
  also registers `vehicle_acceleration` and drains it on every wakeup (McIndiPosControl.cpp:67, :95-110, :792). A callback
  registered only when the stage is enabled keeps the PID path unchanged; do the registration in `init()` after the
  parameter is known, and unregister in the should_exit path. The extra Run calls also re-arm `ScheduleDelayed(100_ms)`
  (:382), harmless. A separate work item on the same WQ is the safer option for the "behaviour-identical" claim.
- Hover thrust: stock applies every valid estimate, also on the ground (MulticopterPositionControl.cpp:423-430 via
  `PositionControl::updateHoverThrust`, which also shifts `_vel_int(2)`, PositionControl.cpp:75-91). The fork uses the
  estimate only while flying and MPC_THR_HOVER otherwise (McIndiPosControl.cpp:946). The note says "the stage gets its own
  copy (valid + value)" but does not say which rule; state "flying && valid ? estimate : MPC_THR_HOVER" or the stage
  changes the validated thrust model on the ground.
- Integrator flag: fork zeroes `_vel_int` before and after update (:1049-1051, :1093-1095) and keys it on `want_indi`
  (armed and mode flags), not on "stage active". The new flag must follow the same condition, otherwise the integrator
  grows in Hold and Bypass cycles. Skipping `_vel_int += ...` (PositionControl.cpp:204) and zeroing in
  `updateHoverThrust` (:88) and `_velocityControl` (:146, :150) keeps the default path bit-identical; the tests in
  PositionControl/PositionControlTest.cpp must run with the flag in both states.
- Call order: "between `_control.update(dt)` and `getLocalPositionSetpoint()`" conflicts with the stage needing
  `local_pos_sp.acceleration` and `.thrust` (the fork calls it after getLocalPositionSetpoint and getAttitudeSetpoint,
  McIndiPosControl.cpp:1081-1090). Pick one: stage after both getters, overwriting `local_pos_sp.thrust` and the
  attitude setpoint.
- Frames/ramp: stock Takeoff state, tilt limit slew, idle setpoint [0,0,100] and `flying_but_ground_contact` are all in
  stock (MulticopterPositionControl.cpp:501-535, :522-530) and are the same as the fork's, so the stage can reuse them
  unchanged; the only fork-specific input is `model_force` (`useModelledForce`, :1040) which needs the takeoff state and
  land detector, both available in stock. No edit of stock Takeoff is needed on this evidence.

### B4 MINOR: what removing the fork changes for gates
SetpointExtrapolation acts on position/velocity setpoints only (SetpointExtrapolation.hpp:34-60); the jerk feed-forward is
taken before it (McIndiPosControl.cpp:1088 vs :1013), so the feed-forward is not affected. Effect is on offboard streams
slower than the loop. FailsafeSetpoint is a tested copy of the stock rules (FailsafeSetpoint.hpp:36-39); stock
`generateFailsafeSetpoint` will serve. Both removals only matter for offboard flights in G-gates; list them in P5 re-flight.

## Sections C and D

### C1 MINOR: removals that touch other code
- RateSetpointWatchdog is not only a protection: `rate_sp_stale` feeds `rate_sp_break_allowed` of the system-
  identification injection (McIndiRateControl.cpp:361), `IndiRateFeedforwardGate::allow(... stale)` (:507),
  `IndiRateSetpointSource::mask` (:515-516) and the `indi_rate_status` log fields (:389), and bench/attitude_break_check.py
  reads `rate_sp_stale` (indi_flight/bench/attitude_break_check.py:32). Removal means rewriting those signatures and the
  analysis script on feat/indi-flight, plus dropping or reserving the msg field. PID parity of "no watchdog" is correct
  (stock mc_rate_control keeps the last rate setpoint). Behaviour difference: with the watchdog off a dead mc_att_control
  leaves rates and thrust at the last value (the watchdog zeroes rates and holds thrust, :495-500); say that this is
  accepted, since the owner plan has it.
- TorqueStampTracker removal: no gate dependence found beyond the `foreign_torque_pub` log field (:390); rc.mc_apps
  starts one rate controller (rc.mc_apps:15-25). Note that the "refuses to start if another rate controller already
  publishes" comment at rc.mc_apps:17 must be removed with it.
- MC_INDI_ID_OK removal: the repo scripts that set it (indi_flight/bench/run_scenario.py, actc_grid.py,
  g7_defaults_diff.py) must be updated in the same change, otherwise the param set fails.

### D1 MAJOR: "K defaults halved = today's default behaviour" is exact only for untouched parameters
Evidence: `indiEffectiveGainK` returns `k_set * 0.5` when ID_OK is 0 (src/lib/indi_rate_control/indi_rate_control.hpp:
390-393) and the K defaults are 20 with min 1 (mc_indi_rate_control_params.yaml:85-114). Halved defaults are 10, inside
the range. Exact for a user who never touched K or ID_OK. Not exact for: (a) anyone who set K explicitly and left ID_OK
0, now flying 2x gain (this includes any bench or airframe file that sets MC_INDI_K_*; check indi_flight/bench scripts
and the INDI SITL airframe), (b) anyone with ID_OK=1 and default K (20 before, 10 after), (c) saved params. Also the
description text ("applied at half its value") must go. The ID_OK=1 meaning ("full K") is lost; the gate statement that
K was only valid after identification (G1/G2) needs to move to the docs.
Fix: state "exact for default parameters only", add a migration line to docs and PR body, and grep the airframe and the
bench scripts for K and ID_OK before the commit.

### D2 MINOR: owner plan items the note omits or softens
- Plan section 1/3: "light rework possible to reduce files number" of the two libraries is not mentioned (acceptable, it
  said "possible"), but say it is deferred.
- Plan section 5: `indi_*_status` to debug profile and board variant are in D; the follow-up PR list of the plan (gz_bridge
  injectors, `SimGroundTruth`, `sim_scenario_player`, `server.config`) is only partly named ("Sim tooling ... stay on
  feat/indi-flight"): list them explicitly so the diff of indi-fw-pr can be checked.
- Plan "Trade-off" says every new path is behind a parameter defaulting to off; the note adds a Kconfig switch, which is
  stricter. Fine, but the owner constraint "PID path behaviour-identical, one PID SITL before/after" should name the
  px4_sitl_default target (not px4_sitl_indi) for the before/after comparison, since only default exercises the module with
  the Kconfig off.
- msg/IndiRateFeedforward.msg header says "Published by mc_indi_pos_control" (line 3); update with commit 3.
- msg/ActuatorTorqueMeasured.msg header still says "Only published while MC_INDI_W_MAX > 0" (line 7); update with the
  param rename.

## Unverified
- No build or test was run. Equivalence claims in A1/A3 are from reading code, not from numbers.
- Whether `ControlAllocator`'s friend access to `_effectiveness`/`_control_allocation_scale` compiles through a
  `ControlAllocation*` pointer was not compiled; standard C++ allows it for a friend of the declaring class.
- B2 liveness signal choice (indi_rate_status vs a new field) is a proposal, not tested.
- ESC telemetry timestamps vs `actuator_motors.timestamp` equivalence (inline 4774696466) was not examined beyond the note.
