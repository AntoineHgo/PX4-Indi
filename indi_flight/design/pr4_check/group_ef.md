# PR #4 groups e and f (branch pr/indi-control-upstream, fe55de27b5..495b5515d9, not pushed)

## Commits
| finding | commit |
|---|---|
| 6 remove MC_INDI_INC_MAX | f2b110b543 |
| 13 invalid parameters reported while inactive | 947e671117 |
| 14 not-ready latch | faffac2482 |
| 15 uint64 request id (start time; modeRequestId removed) | 07a922416b |
| 16 timeout_ms 100 on direct actuators | 9c0683373c, doc 495b5515d9 |
| 17 status on mode exit | 5d45bf0a26 |
| 21 read MC_REF_W_N/FF/FF_MAX | 1f6f860cbd |
| 22, 25, 26, 32 status message, unread members | 113bff0999, 3017e388d2, 60dadbe364 |
| 24 MC_INDI_POS_LPF max 40 | 047e650f6e |

17 files, +72 -125.

## Finding 14: which NotReady reasons latch
Latch: set while the mode is active (armed, selected, not killed) and `nav_state_user_intention` is the INDI mode; cleared when the intention is another mode.
The current reason is reported first, the latched one only when the current one is None.

| reason | latches |
|---|---|
| ParametersInvalid, GeometryInvalid, AngularVelocityStale, RotorSpeedMissing | yes, if it occurs while active |
| EstimatesUnusable (position lost in the mode) | yes |
| CycleNotRunning (refused or late entry) | yes |
| TiltOrRateTooHigh | only if reported while active (the entry check is skipped then, so in practice no) |
| Landed | no: not produced while active and armed |

No latch from disarmed-on-ground reasons, a kill, or a normal exit.
Consequence: after a failsafe, selecting INDI again without first selecting another mode stays refused.

## Finding 21
Stock defaults 50 rad/s, 0, 100 deg/s equal the former fixed values: no flight change at defaults.
A vehicle with non-default MC_REF_* (tuned for PID) now applies them in INDI too.

## Checks
- px4_sitl_indi (tree /tmp/indi_upstream_c) built at 3017e388d2, no "warning:" or "error:" from the INDI files; 60dadbe364 and 495b5515d9 (blank line, doc) not rebuilt.
- First build failed (`_lead_gain` still written after its accessor was removed): fixed in 3017e388d2.
- `git diff --check` clean after 60dadbe364; astyle per file passed; module yaml schema validation passed (in the image).
- Finding 6, fe55de27b5 vs new, same output: law/random_upsets, unsaturated_sync, sanity, touchdown, echo_k20, alloc/weak_motor, yaw_gust_scenarios, return_blend (ignoring the removed u_state_feedback column).

## Bench programs (REPO, uncommitted)
New `bench/pr4_review/compat.hpp`; law/sim.hpp, unsaturated_sync, echo_k20, echo_k20_trace, alloc/weak_motor, yaw_gust_scenarios, yaw_gust_sweep, return_blend adapted to build on old and new trees (return_blend prints nan for the state on new trees).
law/inc_max_slope and inc_max_and_jerk_ff test the removed parameter: old trees only.

## Deviations
- 22: also removed the getters and members that only fed the listed ones (getFilteredTorque, getFilteredAngularAccel, _nu, _lead_gain).
- 25: message kept unversioned; new fields appended at the end.

## Unverified
- No flight, no SITL run: latch against the commander's failsafe and return-to-intention, 100 ms timeout in a real entry, status on exit.
- 16 timing was read from ModeManagement only: the watch starts when the config is applied, motors are published every gyro sample.
- NuttX build not run (no toolchain in the image); `make check_format` (prek) and the uORB message format check not run.
- yaw_gust_sweep, echo_k20_trace and the other bench programs not listed above were not rebuilt.
