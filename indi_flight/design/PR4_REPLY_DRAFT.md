# PR #4 reply draft (not posted)

"Gazebo" means a headless `gz_x500` flight. "Host program" means a small program with a rigid-body model and no noise; these are not part of the PR. Flights ran on 65a0faf934; only a touchdown and the K = 20 yaw step (82bfd5e4bb) and a smoke flight (ba46c98254) were made on later heads.

## Comment 8104770345 (BLOCKER, findings 1 and 2)

**1.** A saturated yaw demand kept priority over roll and pitch because the allocator worked from the filtered motor state. Fixed in 9a852bf8b7: it now allocates the absolute torque and thrust from a zero base. Checked with host programs (yaw gust, random upsets, unchanged unsaturated command); no saturating case was flown.

**2.** Ground contact made the active mode report itself unavailable and stopped the increments, so Return was flown from the ground. Fixed in a129c19bef, e5af8e399f and e4724ecfb9: ground contact counts only after a commanded descent, and the mode stays available while active and armed. In Gazebo the old head did not disarm and the new one lands and disarms (3 runs); 0330cb9a88 keeps the thrust at zero when the position is lost after landing (host program only). If the local position stops completely, the land detector clears its own state and the hover thrust can come back on the ground before the failsafe acts. Also, a descent slower than 1.1 x `LNDMC_Z_VEL_MAX` is not treated as a touchdown.

## Comment 8104770660 (MAJOR, findings 3 to 9)

**3.** A false `ground_contact` in flight switched off attitude and rate control. Fixed in a129c19bef and e5af8e399f: without a commanded descent it has no effect, and with one it only lowers the collective until the land detector reports "maybe landed". Checked with host programs, not flown; if "maybe landed" were also falsely set, the rate loop would still stop.

**4.** When roll/pitch scale 0 did not fit, feasible scales in between were ignored. Fixed in 9a852bf8b7 and checked with a host program. The search is a grid of 1/8 steps with bisection, so a narrower feasible interval could be missed.

**5.** The jerk feedforward kept pushing past the tilt limit. Fixed in f9c0f35e04: it is dropped while a limit cuts the thrust vector. Only partly closes the overshoot: in a host program with a 45 deg limit the peak went from 55.4 to 49.8 deg (47.3 with no feedforward at all); not flown.

**6.** `MC_INDI_INC_MAX` did not limit the rate of change it described. The parameter is removed (f2b110b543, 3017e388d2); the output stays limited to [-1, 1]. Build and host programs only.

**7.** The published thrust setpoint was delivered thrust, not commanded thrust. Fixed in fe55de27b5 and e4724ecfb9 (commanded collective published, thrust limits scaled by the motor gain). Checked with host programs; the hover thrust estimator itself was not run.

**8.** With slow ESC telemetry the mode reported ready while running mostly on the actuator model. Fixed in 3a460fd973: ready only when every motor is measured; the page now states a rate of about 100 Hz and names the drivers that cannot be used. Host program only.

**9.** The linked example switched to Offboard and left INDI. The link is replaced by instructions that only publish `trajectory_setpoint` (826161bbf9). Read only: the MAVLink/ROS 2 path was not run.

## Comment 8104771034 (MINOR in the code, findings 10 to 23)

**10.** The absolute floor for learning the motor gain was above hover on high thrust-to-weight vehicles. It is now 0.3 of the hover thrust at entry (a575d01d61); host program.

**11.** The return blend started from a frozen model state. It now uses the current one (86624aa1eb); host program.

**12.** The error-count rule discarded good DroneCAN samples. It now applies to DShot only (5e4accb38c); host program, no DroneCAN hardware.

**13.** An invalid configuration after boot was not reported as not ready. Fixed in 947e671117; build only, behaviour read.

**14.** After a fault the vehicle could return to INDI by itself. It now stays unavailable until another mode is selected (faffac2482). Gazebo rpm loss: the old head went back to INDI when rpm returned; the new one stays in Return, refuses INDI again, and accepts it after Loiter.

**15.** The one-byte request id could collide. It is now a 64-bit id (07a922416b); build only, behaviour read.

**16.** No setpoint timeout was set. The direct actuator setpoint now has a 100 ms timeout (9c0683373c, documented in 495b5515d9). The timeout was not observed directly in any flight, and checking the config reply was not added.

**17.** No final status was published on a normal mode switch. Fixed in 5d45bf0a26; build only, behaviour read.

**18.** A held output kept applying the last rate feedforward. It is now zeroed (14c57a4311), also when the position loop stops running (dd4eb90006); host programs.

**19.** The rate feedforward was in the wrong frame and added after the rate limit. It is now rotated into the body frame and the sum is limited (14c57a4311); host program.

**20.** The attitude reference was not rotated on most heading resets. Fixed in 41385fd48a; host program.

**21.** `MC_REF_W_N`, `MC_REF_FF` and `MC_REF_FF_MAX` were ignored. They are read now (1f6f860cbd); the defaults equal the former fixed values, non-default values were not tested.

**22.** `fault` and `measurement_in_use` had no reader. Both are now logged in `indi_control_status`, and unused members are removed (113bff0999, 3017e388d2); build only.

**23.** Both libraries now live in `src/modules/mc_indi_control` (05bb8d05b3, a pure move with identical object code), and the copied function is replaced by `ControlMath::bodyzToAttitude` (ba46c98254). One Gazebo smoke flight passed on the result.

## Comment 8104771386 (MINOR in docs, message, parameters and board, findings 24 to 32)

**24.** The position filters stopped matching at high cutoffs. The `MC_INDI_POS_LPF` maximum is now 40 Hz (047e650f6e); read only beyond parameter validation.

**25, 32.** The message now has a description block, single-space comments and the unit/range tags (113bff0999). The uORB format check was not run.

**26.** The `allocator_valid` comment now says what the value means (113bff0999).

**27.** The simulation steps were outdated or missing; they are updated (826161bbf9). Entry with `commander mode ext1` was flown once; the rest is read only.

**28.** The developer note is removed (826161bbf9). Losing one motor's rpm in a Gazebo hover led to Return after about 0.2 s; the page now states this result and that another mode has to be selected before INDI can be entered again (1ac5d6fd7c).

**29.** The rule for refused gains is corrected (826161bbf9, 0264db6b2a). Read against the code.

**30.** The touchdown limitation is rewritten to the new behaviour (826161bbf9, 0264db6b2a, 3e42e57758, 82bfd5e4bb).

**31.** The board file now holds only its difference from the default (1e6285f0d7); the merged configuration is unchanged.

## Other points

**S1 (K = 20).** Not reproduced in Gazebo: one flight at `MC_INDI_K_R/P/Y` = 20 with a 120 deg yaw step and a 3 m step ended 0.02 m from the setpoint, with a max tilt of 37 deg. The simulated rpm rate in that flight was not measured. The review's simulation still fails at 18 and above and the cause is unknown, so the page now names 16 rad/s as the highest value that was stable there and advises small steps with a yaw step at each value (2b86a3d527).

**S2 (PR description).** Corrected text below.

**S3.** The `MC_INDI_ERPM_DLY` description now mentions gyro notch latency (25004593d6); the 1 to 2 ms figure was not measured here.

**S4.** Release note added (826161bbf9).

## Corrected PR description

Title: `feat(mc_indi_control): INDI multicopter flight mode`

## Summary

Adds INDI, an experimental multicopter flight mode for quad X. It is implemented in the new `mc_indi_control` module, which is off by default (`CONFIG_MODULES_MC_INDI_CONTROL`) and enabled in the new `px4_sitl_indi` board. This is the standalone version of #3, based on PX4 `main` at 923020339e, without the sim harness from #2. The docs are in `docs/en/flight_modes_mc/indi.md`.

## Problem

The stock cascade turns setpoints into motor commands through a full vehicle model, so drag, imbalance and thrust offsets have to be modelled or rejected through feedback. INDI needs only the control effectiveness, because it computes increments on the measured actuator state. PX4 has no INDI controller today.

## Solution

`mc_indi_control` registers as an external mode named "INDI". While it is selected, it runs its own position, attitude and rate loops plus a quad X allocator, and publishes `actuator_motors` directly. The measured actuator state comes from ESC rpm. Stock controllers and parameters are not changed. Two `gz_bridge` fixes come first because the measured-rotor path needs them in SITL: the `esc_status` counter now increments on every publish, and `esc_rpm` is reported in rpm instead of rad/s.

## Testing

All flights are headless SITL on `gz_x500` (flat ground, no wind), on 65a0faf934 unless noted. The simulated rpm is an echo of the motor speed command.

- Smoke, 3 runs on the new head and 3 on 20ef24f7a2: take off and land in stock modes, INDI flies the hover and one position step. All passed; step rise 1.15 s on both, overshoot 9.5 % (new) and 9.9 % (old).
- One more smoke flight on ba46c98254, the current head: passed, overshoot 10.4 %.
- Touchdown in INDI: landed and disarmed (2 runs, and 1 on the head 82bfd5e4bb). The old head did not disarm.
- Once each: 120 deg yaw step with a 3 m step; loss of one motor's rpm (Return); setpoint stream stopped for 3 s; entry at about 31 deg tilt (refused); `K_R/P/Y` = 20, without the yaw step, and with it on 82bfd5e4bb (one flight each).

Not flown: an accepted entry at high tilt, a false ground contact in flight, rpm loss during a manoeuvre, position loss after landing. Nothing was flown on hardware.

Builds: `px4_sitl_indi` and `px4_sitl_default` build; `px4_fmu-v5x` links with and without the module (with it, 99.5 % of flash, using a temporary board file that is not in this PR). `make check_format` was not run; the format hooks were run one by one and passed. This PR contains no unit tests.

Earlier acceptance results for this work were obtained on 03b1f01046, another branch, with a 5-inch vehicle model. They do not describe this head.

