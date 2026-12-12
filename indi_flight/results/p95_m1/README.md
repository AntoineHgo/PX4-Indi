# P9.5 M1: the mode is offered only when it can start, and left when it does not run (D-P95-M1)

Worktree /tmp/indi_pr_control, branch pr/indi-control, on top of 2ca437a08a. Not pushed.

Change (commit bb1063494f, one commit):
- EntryEstimates gained omega_rad_s, rotor_valid, geometry_valid; entryEstimatesUsable() now covers omega finite, rotor valid, geometry valid, attitude age,
  acceleration age, finite force/quaternion, xy/z/v_xy/v_z valid. McIndiControl::entryEstimates(now) builds it once; enterMode and evaluateReadiness use it.
- evaluateReadiness while the mode is not active: after the existing checks (tilt 20 deg / rate 1 rad/s kept) returns NotReady::EstimatesUnusable (event reason 7).
- New WaitTimeout (IndiControlCycle.hpp). Run() feeds it (mode active && cycle not running) with kRotorSpeedLoss_us (100 ms); when expired,
  readiness returns NotReady::CycleNotRunning (reason 8), so the commander leaves the mode as for rotor loss. Event text updated.
- No gain, parameter default or running control law change; stock modules untouched.

Tests (Docker via /tmp/f1_docker.sh, build/px4_sitl_test, same as the F2 run; astyle clean via check_code_style.sh):
IndiControlCycle 34 pass (was 32; +RotorSpeedGeometryAndRateMustBeValid, +WaitTimeoutTest.ExpiresOnlyAfterTheWindowOfAnUnbrokenWait; existing
OnlyRecentFiniteEstimatesAreUsable extended with rotor/geometry), IndiAccelControl 69, IndiAllocator 32, IndiPositionLoop 48, IndiRateLoop 28,
MeasuredRotor 15, functional-IndiAllocatorEffectiveness: all pass, 0 fail. (unit-ModeActivation/EstimatorResets/SetpointHold executables are not built in this
build dir: "Not Run", not touched.)

Break-checks (break, build, run, restore; all failed as wanted, file restored and compared):
| break | failed |
| rotor_valid term removed | RotorSpeedGeometryAndRateMustBeValid |
| geometry_valid term removed | RotorSpeedGeometryAndRateMustBeValid |
| omega finite check removed | RotorSpeedGeometryAndRateMustBeValid |
| acceleration age removed | OnlyRecentFiniteEstimatesAreUsable |
| attitude age removed | OnlyRecentFiniteEstimatesAreUsable |
| v_z_valid removed | OnlyRecentFiniteEstimatesAreUsable |
| timeout never expires | WaitTimeoutTest.ExpiresOnlyAfterTheWindowOfAnUnbrokenWait |
| wait not cleared when it ends | same |
| window doubled | same |
| wait start re-taken every call | same |

SITL: ninja -C build/px4_sitl_indi (Docker) ok, bin/px4 sha256 eef0cb6fd26be224c5ee3741976a0bac08f37ca7e75257ba42c401c4906aa111 (HEAD bb1063494f).

Not verified:
- The glue in McIndiControl (evaluateReadiness calling the predicate while inactive, _start_overdue feeding reason 8, enterMode using the shared builder) is not in the
  unit build: compiled in SITL only, not covered by a test; removing those calls passes the unit suite. Nothing flown or run in SITL.
- That the commander really leaves the mode on can_arm_and_run false while selected (assumed from the rotor-loss behaviour, as in the spec).
- The commander switch can still come up to ~300 ms after the last readiness reply, so a window remains in which (b) is the backstop.
