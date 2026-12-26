# Group B result: touchdown in the INDI mode (PR #4 findings 2, 3, 30)

Tree /tmp/indi_upstream, base 9a852bf8b7 (export in /tmp/indi_before for the "before" runs). Commit: see end of file.

## Diff summary (src/modules/mc_indi_control, docs/en/flight_modes_mc/indi.md)
- New `TouchdownState.hpp` (header only, no parameter): descent evidence 0.5 s of velocity setpoint >= 1.1 x LNDMC_Z_VEL_MAX,
  enter on `ground_contact`, leave on no flag / climb setpoint < -0.1 m/s; collective factor 1 -> 0 in 0.5 s, 1 in one step on leave.
- `IndiPositionLoop::Output::velocity_setpoint_down_m_s` (= `local_setpoint.vz`). `IndiControlCycle` owns the state: updated in
  `updatePosition` (new inputs `ground_contact`, `maybe_landed`, `landing_descent_speed_m_s`), reset in `enter()` and on position loss;
  rate loop `landed` = `landed || touchdown`; position loop `landed` the same (from the previous position cycle); collective x factor.
- `McIndiControl`: passes the three flags and 1.1 x LNDMC_Z_VEL_MAX (existing param of another module, read like MPC_*); rate input
  `landed` no longer includes `ground_contact`; `NotReady::Landed` only when not (`_mode_active && _armed`); entry check unchanged;
  event text and docs (table row 4, Limitations bullet rewritten) consistent. CMakeLists lists the header.
- Bench (REPO, uncommitted): `law/sim.hpp` (ground plane, land detector flags; compiles against trees with and without the
  state), new `law/touchdown.cpp`, `law/ground_contact.cpp` prints the touchdown state.

## Numbers (bench, host g++, no noise; "before" = 9a852bf8b7, "after" = this commit)
1. `ground_contact`, light quad hover 0.137, +-1 m sine, trim 0.01: tilt 7.3 deg / rate 1.09 rad/s -> 0.0 / 0.00, touchdown state never
   entered. Payload drops (trim 0.03 / 0.06 / 0.03 with tau 1 s): 37.5 / 54.9 / 1.2 deg -> 0 / 0 / 0.
2. `touchdown`, descent 0.7 m/s onto a plane, stock detector port (x500 hover 0.5 / light hover 0.137):
   before: ground_contact 0.40 / 0.34 s after contact, maybe_landed and landed never, thrust stays 0.12;
   after: touchdown 0.41 / 0.35 s, maybe_landed 0.88 / 0.82 s, landed 1.22 / 1.16 s, thrust 0, bounce 0.000 m.
   Climb setpoint 1 m/s at 0.8 s after contact (in touchdown): lift 0.1 m after 0.46 s (x500), 0.38 s (light), tilt 0.00 deg
   without trim, 0.39 / 2.93 deg with trim 0.01 (same as before, it is the trim torque after lift-off, no transient from the mode).
   Climb at 3 s (landed): 0.47 s, 0.39 deg. Before the change the climb after 3 s also worked (landed was never set).
3. False `ground_contact` 0.5 s at 4 s, with descent evidence (0.7 m/s since 1 s), trim 0.01 x500: before 12.6 deg, 0.00 m drop;
   after 14.1 deg, 0.41 m below the nominal, 2.47 m/s peak, back within 1 deg / 0.1 m/s 1.63 s (before 1.03 s). Light, trim 0.002:
   25.9 -> 29.6 deg, 0.30 m, recovered 1.83 s (before 1.49 s). Same flag in hover or in a descent that started 0.2 s earlier
   (evidence not complete until 4.3 s): x500 hover 12.6 deg -> 0.0 deg; start 3.8 s: 12.6 -> 2.9 deg.
   Light quad, trim 0.01 (17.6 rad/s2 uncompensated): 146 deg tumble before and after (8 m drop before, 8.4 after); recovers
   only after a flip. That is the torque cut by itself, not the collective cut; not made worse in tilt.
4. `unsaturated_sync`, `sanity`, `random_upsets`: output identical (diff empty) to 9a852bf8b7.
5. SITL build px4_sitl_indi: see below.

## Break once
Removing the descent evidence (enter on ground_contact alone) in TouchdownState.hpp: check 1 fails (tilt 6.0 deg, touchdown
state 1, instead of 0.0 / 0) and check 3 hover case enters touchdown (0.59 m drop, 1.77 m/s). Restored afterwards.

## Deviations from design_b.md
- Touchdown state is owned by `IndiControlCycle`, not by McIndiControl, so the rate loop `landed` OR is done there; the module
  passes the raw `landed`. Same behaviour.
- The position loop `landed` input uses the touchdown of the previous position cycle (the setpoint of the current one is the
  evidence). One cycle (10 ms) later than the rate loop.
- "Position estimate is lost" is the existing `positionLost()` (1 s without an accepted position cycle), not a flag check.

## Unverified
- No SITL or Gazebo flight; bench uses rigid body without noise, 50 Hz detector port, rotation locked on the ground.
- The ground-contact tilt: a real vehicle with the cut collective and a skewed landing is not modelled.
- Auto-disarm itself (COM_DISARM_LAND) not run; only landed is reached in the port.
- Arming-check behaviour (no RTL from the ground) is by reading `evaluateReadiness`, not run through commander.
- Submodules were copied from the REPO checkout (offline), commits not compared.
