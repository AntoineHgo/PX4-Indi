# Re-check of N1-N3, `495b5515d9..dd4eb90006` (verdicts written without fix_n1_n3.md)

Programs ran on /tmp/indi_upstream HEAD 65a0faf934 (on top of dd4eb90006; differs in comment/param-yaml files only by diffstat).
Paths below: src/modules/mc_indi_control unless stated. No new BLOCKER or MAJOR. Not covered: SITL/Gazebo, unit tests.

## N1: FIXED
- Limits scaled by gain: IndiPositionLoop.hpp:214-215, IndiPositionLoop.cpp:141 (re-applied on every setMotorGain, hpp:168: entry
  IndiControlCycle.cpp:210, each position cycle :276), anti-windup :273-274. grep: no other use of thrust_min/max as a limit;
  cpp:49-65 and hpp:159 compare command with command. Lost-position thrust is hover x gain (cpp:423). Contact thrust x gain (cpp:424).
- Run (touchdown_stages): hover 0.137/0.16/0.2/0.5 x gain 0.8/0.9/1.0 all land, 1.16-1.20 s. Gain 1.2, hover 0.137/0.2: land.

## N2: FIXED for a contact that maybe_landed does not confirm
- TouchdownState.hpp:103,107-112: gc only lowers the collective; rate loop `landed` needs maybe_landed (IndiControlCycle.cpp:407).
- Run: forced gc, 0.1-0.5 s, trim 0.03, hover 0.137: tilt 0.0, drop beyond setpoint <=0.38 m. Contact minimum 0: tilt <=2.8 deg.
- Detector: direct actuator setpoint (McIndiControl.cpp:411) enables no control flag (commander/ModeUtil/setpoint_types.cpp:51-53),
  so climb_rate is false (read): maybe_landed needs thrust <= MPC_MANTHR_MIN+0.01 (MulticopterLandDetector.cpp:289-297), plus
  gc and no rotation for 1/3 s. McIndiControl.cpp:444 gives that. Holding MPC_THR_MIN .12 never reaches it (run).
- Not easier than before (read): same threshold, same ramp slope (2 /s), so .09 is reached no sooner than with the ramp to 0.
- Residual: once maybe_landed is falsely set, tilt passes 30 deg in 0.17 s (trim .03), 0.28 s (trim .01) (run, flags forced).
  From a persisting false gc that is about 0.6 s at hover 0.137, MANTHR .08 (computed: ramp ~0.13 s + 1/3 s + 0.17 s).
  It needs |vz| < 0.25 m/s all that time at low thrust: held-up vehicle or stuck vz. Stuck vz in a steady descent at hover
  thrust did not even set gc (run).

## N3: FIXED
- IndiControlCycle.hpp:211 50 ms; position loop runs per vehicle_local_position (McIndiControl.cpp:724,801), ~100 Hz with EKF2
  (not measured here), so about 5 periods. An estimator below 20 Hz would drop the feedforward every cycle.
- cpp:395-398 feedforward cut in one step (no ramp), q_d held. Run: heading 0.5 deg from last q_d after 0.9 s at 1 rad/s.
- Exit: cpp:374 uses the flags read in the same Run (McIndiControl.cpp:711, read). Run: flags lost in a stalled touchdown ->
  touchdown ends, thrust .080 -> .120.

## New defects
- MINOR (run): leaving the contact stage restores the thrust in one cycle (TouchdownState.hpp:111), .080 -> .120 in the run;
  from the landed stage, 0 -> position thrust, as before the change. maybe_landed dropping with gc still set jumps 0 -> contact
  thrust and closes the rate loop again (read).
- MINOR (read, not run): contact command is mean(c x meanGain / gain_i) >= c. With very unequal motor gains (0.5 / 1.0:
  about 1.125 c = .090) it reaches the maybe_landed threshold limit; the touchdown would then stop at the contact stage.
- No defect found: state reset (`_landed` in reset(), TouchdownState.hpp:121); maybe_landed flicker from ground attitude error
  (run: roll 3/8, yaw 5/15/45 deg at contact) or trim up to .08 (run), contact 0 and .08: all land, motors end at 0.
  Sim limit: on the ground the model freezes rotation, no bounce, ideal sensors.

## Run / read
Run: law/touchdown_stages.cpp (0 failed) and variants w.cpp (ground errors), f.cpp (forced flags, stuck vz, gain 1.2),
t.cpp (trim) in /tmp/indi_rekey. Read: diff, land detector, control mode, rates and topic timing.
