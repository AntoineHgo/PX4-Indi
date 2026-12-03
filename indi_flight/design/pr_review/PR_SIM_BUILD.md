# pr/indi-sim build notes

Worktree `/tmp/indi_pr_sim`, branch `pr/indi-sim` from `main` (7d362c6f380). Not pushed. Sources taken from `indi-fw-pr`
(sim-side files only). Nothing from `mc_indi_*`, `indi_*` libs, `default.px4board` or the sysid injection.

## Commits (hash, title; every body ends with `Assisted-by: Claude:claude-sonnet-5-5`)
- e15f19e449f fix(gz_bridge): report esc_status esc_rpm in rpm
- 221e258ea2d feat(gz_bridge): simulate rotor rpm and eRPM telemetry
- 74a41870c96 fix(gz_bridge): express the simulated baro pressure at the world altitude
- 787d86948a5 feat(simulation): publish SimGroundTruth at the physics step rate
- d3a232f448a feat(gz_bridge): add simulation fault injectors
- cc1cf96cf5f feat(simulation): add sim_scenario_player
- a5b94d4ba5e feat(airframes): add 4040_gz_quad5in

## rpm units finding (item 3)
- `main` `GZMixingInterfaceESC.cpp:132`: `esc_status.esc[i].esc_rpm = actuators.velocity(i);` publishes the motor speed command
  of the gz `Actuators` message, which is in rad/s, as `esc_rpm`: WRONG units on main (SIM_GZ_ESC_FB 0 equivalent).
- `indi-fw-pr` `GZMixingInterfaceESC.cpp`: modes 1 and 2 are in rpm (`jointStateCallback`, lines ~319-320: rad/s * 60 / 2 pi,
  times rotorVelocitySlowdownSim 10); the echo branch (line ~268) still published rad/s.
- Fix on the branch (commit e15f19e449f, first commit): `esc_rpm = (int32_t)roundf(velocity * 60 / (2 pi))`; the
  `SIM_GZ_ESC_FB` description says "converted to rpm". Behaviour change for every gz user of the echo mode (only the unit).
  I did not audit consumers of `esc_status.esc_rpm` for a rad/s assumption.

## Airframe 4040_gz_quad5in (item 4)
Dropped: `MC_INDI_W_MAX 2700`, `MC_INDI_ACT_TC 0.033` and their two comments (pr/indi-control adds them). The old file had no
`MC_RATE_CTL_TYPE`. Kept (all exist on main or in this module.yaml): vehicle, CA_*, `SIM_GZ_EC_*` (mixer-generated),
`SIM_GZ_ESC_FB 2`, `SIM_GZ_ERPM_POL 14`, `THR_MDL_FAC 1`, MPC_THR_*, NAV_DLL_ACT, EKF2_BCOEF/MCOEF, stock MC_*RATE_*, MC_*_P.
The model `quad5in` is not in PX4-gazebo-models (comment in the airframe says to set PX4_GZ_MODELS).

## Decisions
- `sim_scenario_player` `att` row removed (cleanly separable: parser branch, `Stream::ATTITUDE`, `publish_attitude`, `_att`,
  hover-thrust read of `sp_hold`, `vehicle_attitude_setpoint` publication, ALT_KP/KD, `KIND_ATT`; `KIND_PVA`/`KIND_SP_BACK`
  renumbered 9/10 since the module is new). Kept: arm, disarm, mode_offboard, sp, sp_hold, sp_back, pva, takeoff, land, anchor.
- `server.config` `dynamic_pose_hertz 10000`: kept, with the reason in the SimGroundTruth commit (affects every gz user; the
  bridge reads `dynamic_pose/info`).
- Board `boards/px4/sitl/indi.px4board`: copy of `raptor.px4board` WITHOUT `CONFIG_MODULES_MC_RAPTOR` and `CONFIG_LIB_RL_TOOLS`
  (not needed), plus `CONFIG_MODULES_SIMULATION_SIM_SCENARIO_PLAYER=y`. pr/indi-control adds `CONFIG_MODULES_MC_INDI_CONTROL=y`.
- Extra commit not in the spec list: `fix(gz_bridge): express the simulated baro pressure at the world altitude`
  (74a41870c96). It was in `indi-fw-pr`'s GZBridge diff (gz-sensors ignores reference_altitude, baro stepped ~488 m under
  SENS_BARO_AUTOCAL). It changes baro behaviour for every gz user; owner: drop the commit if no campaign needs it (isolated,
  `git rebase --onto` or revert). UNVERIFIED whether a campaign needs it.
- Injector commit is one commit (DLY_ACT/IMU/GPS, THR_SC, IMU_NSC, VIB_*, SEED reuse, unthrottled parameter_update). The spec
  says keep only injectors a campaign uses: no campaign list is fixed, all were kept. Owner decides which to drop.
- Comments with project wording ("benchmark", "flown", "hook B") were reworded; code otherwise as in `indi-fw-pr`.

## Checks
- `git diff main` grep for `indi_flight|indi_project|\bS[0-9]{2,3}\b|\bQ[0-9]{2}\b|D-[A-Z]`: empty.
- Format: `Tools/astyle/check_code_style.sh` (host astyle 3.1) clean on every changed C/C++ file.
