# C7C: item 23, reuse stock limits and hover thrust

Commit cb0e139be4 on pr/indi-control (worktree /tmp/indi_pr_control), parent 79eeb5f535. Type `fix` (hover follows the estimate at entry), trailer `Assisted-by: Claude Code`. Not pushed.

## Files
ROMFS/px4fmu_common/init.d-posix/airframes/4040_gz_quad5in (only file in the tree outside the module and docs that set a removed name: line `MC_INDI_THR_HOV 0.137` deleted; MPC_THR_HOVER 0.137 and MPC_THR_MIN 0.05 are already set there), docs/en/flight_modes_mc/indi.md (5 table rows removed, THR_HOV link in Position Loss replaced, prose added in Position Loop; no table added), src/modules/mc_indi_control/{IndiControlCycle.hpp, IndiControlCycleTest.cpp, McIndiControl.cpp, McIndiControl.hpp, mc_indi_control_params.yaml}. No other ROMFS/Tools/params file names the five (git grep).

## Stock defaults vs the removed INDI values (read from the yaml in the tree)
| removed | stock replacement | old default | stock default | equal |
| --- | --- | --- | --- | --- |
| MC_INDI_XY_VMAX | MPC_XY_VEL_MAX | 12 m/s | 12 m/s | yes |
| MC_INDI_VMAX_UP | MPC_Z_VEL_MAX_UP | 3 m/s | 3 m/s | yes |
| MC_INDI_VMAX_DN | MPC_Z_VEL_MAX_DN | 1.5 m/s | 1.5 m/s | yes |
| MC_INDI_TILT_MAX | MPC_TILTMAX_AIR | 45 deg | 45 deg | yes |
| hard-coded roll rate | MC_ROLLRATE_MAX | 220 deg/s | 220 deg/s | yes |
| hard-coded pitch rate | MC_PITCHRATE_MAX | 220 deg/s | 220 deg/s | yes |
| hard-coded yaw rate | MC_YAWRATE_MAX | 200 deg/s | 200 deg/s | yes |
| MC_INDI_THR_HOV | estimate, else MPC_THR_HOVER | 0.5 (4040: 0.137) | 0.5 (4040: 0.137) | yes, plus estimate |
No `param set-default` added to 4040 (4040 sets none of the stock ones). Ranges differ: MPC_TILTMAX_AIR max 89 deg (old INDI 89 too, both above the library 85.9), MC_*RATE_MAX min 0 (rate limit 0 is accepted by the rate config, as before for non-negative), MPC_XY_VEL_MAX min 0 (config refused while 0, previous config kept / not ready at boot).

## Hover rule
- IndiControlCycle.hpp: `HoverThrustLatch::latch(valid, estimate, parameter, thrust_min, thrust_max)`: estimate if valid, finite and strictly MPC_THR_MIN < estimate < MPC_THR_MAX, else MPC_THR_HOVER; `value()` returns it until the next latch (initial NaN so an unlatched value is an invalid config).
- Estimate valid but outside the thrust limits: falls back to MPC_THR_HOVER (decision).
- McIndiControl::latchHoverThrust() copies hover_thrust_estimate (last sample, no age check, like the stock position controller) and latches. Called in updateConfiguration() (init, deferred param update while not running) and in enterMode() before positionConfig(). Config only changes while not running (ConfigLatch), so the value is constant while active.
- Validation unchanged (isValidPositionConfig: thrust_min < hover < thrust_max). enterMode now refuses entry (returns false) when setPositionConfig() rejects the config; before the return value was ignored. Behaviour change: also reachable if the estimate-based value later turns invalid on fallback.
- Level hold after position loss uses cycle `_hover_thrust`, set from config.hover_thrust in setPositionConfig, i.e. the latched value.
- Tilt: `tiltLimit(deg)` = min(radians, IndiAccelControl::kMaxTiltLimit) (NaN stays NaN). Rate limits: `rateLimit(roll, pitch, yaw deg/s)` -> rad/s, set in rateConfig(). IndiRateLoop::Config keeps its 220/220/200 struct default (library default, always overwritten by the module).

## Tests (IndiControlCycleTest.cpp)
IndiControlCycle binary 66 -> 76: VehicleLimitsTest x3 (tilt clamp at 85.9 deg incl. 89, 180, NaN and config validity; stock defaults equal the position config defaults; rate limits per axis, deg to rad, equal to the old defaults), HoverThrustTest x5 (valid used; invalid/NaN -> parameter; outside limits and at the limits -> parameter; unlatched value invalid; value unchanged while the estimate moves until next latch), PositionLossTest x2 (level hold thrust equals configured hover 0.3 and 0.7; hover at either thrust limit refused).
Other binaries unchanged, all passing: IndiPositionLoop 65, IndiRateLoop 28, IndiAllocator 40, IndiAccelControl 71 (before = after).

## Break-checks (each alone, rebuilt, restored; final 76 pass)
- tilt without min -> TiltLimitIsInRadians... fails.
- rate limit axes swapped -> RateLimitsAre... fails.
- valid flag ignored -> InvalidEstimateGivesTheParameter fails.
- thrust bounds ignored -> EstimateOutsideTheThrustLimits... fails.
- latch does not store -> 3 HoverThrustTest cases fail (incl. ValueStays...).
- boundary inclusive (>=) -> EstimateOutsideTheThrustLimits... fails.
- cycle level hold uses the default hover instead of the config -> LevelHoldUsesTheHoverThrustOfTheConfiguration fails.
- First level-hold tolerance 1e-3 failed at 0.7 (error 1.03e-3); set to 3e-3 (0.3 and 0.7 are 0.4 apart).

## Build, format
- Unit targets in /tmp/indi_pr_control_build_s482 (PYTHONPATH=/tmp/indi_pr_pydeps_s482), run directly. SITL `ninja -C build/px4_sitl_indi px4` links; generated parameters.xml has none of the removed names.
- fix_code_style.sh then check_code_style.sh on module files clean. Diff grepped for project ids, paths, owner/gate/freeze: empty.

## Compile-only / unverified
- McIndiControl.cpp/.hpp: hover_thrust_estimate subscription and copy, latchHoverThrust(), the MPC_*/MC_*RATE_MAX param reads and their units, call order at entry, entry refusal on rejected config. Compiled and linked, not run.
- Not done: boot 4040 SITL old vs new head with `param show` diff (spec "Behaviour on the 5-inch" check) and the hover/step log comparison.
- The estimate topic is read without an age check; at first entry (no estimate yet) MPC_THR_HOVER is used.
