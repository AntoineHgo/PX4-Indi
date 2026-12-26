# PR #4 findings 7, 8, 10, 11, 12: fixes on pr/indi-control-upstream (/tmp/indi_upstream, base f9c0f35e04, not pushed)

| Finding | Commit | Change |
|---|---|---|
| 11 | 86624aa1eb | blend is u_model + w (u_meas - u_model); `_blend_start_state` deleted |
| 10 | a575d01d61 | gain floor 0.3 x hover thrust, set by `IndiAllocator::setHoverThrust()` in `enter()` |
| 12 | 5e4accb38c | `MeasuredRotor::Input::dshot`; failed-frame rule only for DShot |
| 8 | 3a460fd973 | `RotorSpeedReadiness` (IndiControlCycle.hpp), used by McIndiControl; indi.md requirements and rotor-speed loss |
| 7 | fe55de27b5 | thrust setpoint = collective of u_cmd; position loop and position-loss branch use hover x mean gain |

## Before -> after (before = git archive of f9c0f35e04 in /tmp/indi_before_d; outputs in /tmp/indi_d_out)

- 11, alloc/return_blend at t=0.400: state error -0.103, roll torque fed back +0.042 -> 0.000, 0.000.
- 10, alloc/weak_motor, max tilt (deg), motor 0.9/0.8/0.7 (all five commits):
  - hover 0.150: 6.6/13.8/21.4 -> 6.6/14.0/21.7
  - hover 0.137: 13.7/18.9/25.2 -> 6.1/12.9/20.2
  - hover 0.100: 6.5/14.8/51.6, gain stuck at 1.00 for 0.9 and 0.8 -> 4.4/9.6/15.3, gain learned
  - The small rise at 0.150 (and 0.1 to 0.4 deg elsewhere against commit a575d01d61 alone) comes with finding 7.
- 12, alloc/errorcount_fuzz: usable 0.0 % -> 100.0 % when not DShot; DShot unchanged at 0.0 %.
- 8, alloc/esc_ready (new, links the module class; "old" column is a copy of the replaced expression):
  - 50 to 80 Hz: old rule ready in the mode all the time -> never ready, inactive or active. 90 Hz and up: 100 % ready.
  - One motor lost up to 97 ms in the mode: ready throughout, as before. Permanent loss: unavailable at 100 ms, as before.
  - Two motors lost in turn, 20 to 60 ms each: ready throughout.
- 7, alloc/thrust_unit, motor gain 0.8, hover delivers 0.592 (hover command 0.740):
  - published thrust: 0.592 -> 0.740 (= command)
  - hover thrust the estimator converges to: 0.592 -> 0.740 (from the published value; the estimator itself was not run)
  - position loop thrust model: the estimate as it is -> 0.740 x 0.8 = 0.592
  - position lost with a 0.740 estimate (entry from stock flight): command 0.925 -> 0.740
  - position lost with a 0.592 estimate: command 0.740 -> 0.592; after the fix the estimator no longer yields this value in this case.
- Must not get worse: unsaturated_sync 7.45e-08 -> 5.96e-08; sanity, random_upsets, esc_rate identical;
  touchdown identical but one 146.1 -> 146.0 deg (forced ground contact case); latch_cases all ok (55 unsaturated steps, was 35).

## Deviations from the decided fix

- 8: not the blend weight of the cycle itself, which only runs in the mode. A class applies the same 50 ms hold to the usable flags
  in both states. In the mode it needs all four usable at once within 100 ms (old rule) and every motor measured within 150 ms
  (100 ms + hold), so a single loss under 100 ms does not become stricter.
  Stricter than before: a motor kept unmeasured for 150 ms by repeated short dropouts.
  After a single loss just over 100 ms (mode already reported unavailable) the flag can toggle once more until the hold is over.
- 7: the conversion is per cycle with the current mean gain (`IndiPositionLoop::setMotorGain`), not latched once.
  Side effect: the latched hover command belongs to the gains it was learned with. A motor that weakens in flight lowers
  the modelled hover thrust by its share (mean gain), until the next latch.

## Bench changes in REPO (not committed)

errorcount_fuzz (DShot case), thrust_unit (both estimates, position loss), weak_motor (no longer prints the removed constant),
new alloc/esc_ready (not in the README table). alloc/esc_rate still has its own copy of the hold and blend logic.

## Checks and unverified

- astyle check clean on the changed sources. McIndiControl.cpp: g++ -fsyntax-only with the headers of build/px4_sitl_indi, no error.
- Not run: SITL, firmware build, flight. `make check_format` on the whole tree not run.
- Minimum ESC rate: the bench model (ESC phases T/5 apart) passes at 90 Hz and fails at 80 Hz; other phases or jitter move this.
  The doc says "about 100 Hz".
- MPC_THR_MIN / MPC_THR_MAX still limit the delivered thrust in the position loop, not the command (unchanged).
- Drivers: no `actuator_function =` in actuators/voxl_esc, actuators/vertiq_io, cyphal (grep).
