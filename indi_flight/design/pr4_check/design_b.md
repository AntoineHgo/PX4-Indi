# Group B design: touchdown in the INDI mode (PR #4 findings 2, 3, 30)

Tree: /tmp/indi_upstream (pr/indi-control-upstream, on 9a852bf8b7). Owner choice: QUESTIONS.md directive 2026-12-26 item 4.

## Touchdown state (small class in src/modules/mc_indi_control, no parameter)
Input at the position rate: `ground_contact`, `maybe_landed`, `landed`, vertical velocity setpoint of the position loop
after its position P term and limits (NED, `local_setpoint.vz`; exposed in `IndiPositionLoop::Output`), whether the
output was held, dt.
- Descent evidence: velocity setpoint >= 1.1 x LNDMC_Z_VEL_MAX (same threshold as the stock detector) without
  interruption for 0.5 s. A held or non-finite output clears the timer. A setpoint with acceleration only gives no
  evidence: the mode then stays at minimum thrust (document it).
- Enter touchdown: evidence AND `ground_contact`.
- Leave at once: none of ground_contact / maybe_landed / landed is set, or the velocity setpoint is a climb of more
  than 0.1 m/s, or the position estimate is lost, or the mode is re-entered.
- The state holds while the setpoint stops descending (setpoint stream ends, hold at the current height).

## Use
- Collective: factor 1 -> 0 linear in 0.5 s on the position-loop thrust while in touchdown, back to 1 in one step when it
  is left. Never outside touchdown (`landed` alone does not lower it).
- Rate loop `landed` input = `landed || touchdown`. No longer `ground_contact` alone.
- Position loop `landed` input (clears the horizontal integral) = the same expression.
- With the published thrust at 0 the stock detector can reach maybe_landed then landed, then auto-disarm.
- Readiness: `NotReady::Landed` only while the mode does not control the vehicle in flight, i.e. not when `_mode_active`
  AND armed. Disarmed on the ground with INDI selected must stay "not ready" (no arming into the mode on the ground).
  The entry check at start of the cycle keeps `landed || ground_contact`.
- Docs: indi.md:257 rewritten (ground contact is detected, what the mode does, acceleration-only case); event text in
  McIndiControl.cpp and the mode page stay consistent with the new readiness rule.

## Checks (fail before, pass after; programs in indi_flight/bench/pr4_review/)
1. `law/ground_contact`: false trigger on the +-1 m sine, hover 0.137: tilt 0 and no thrust cut.
2. New `law/touchdown`: rigid body + ground plane + the detector port (ground_contact, maybe_landed, landed with its
   thresholds): descent to the ground reaches landed; time from contact to landed; no bounce; then a climb setpoint
   while in touchdown lifts off without a tilt transient.
3. False trigger in flight WITH descent evidence (force ground_contact true for 0.5 s during a real descent, trim
   torque 0.01): height and tilt lost until the flag clears, recovery. Report the numbers; no loss of control.
4. `unsaturated_sync`, `sanity`, `random_upsets`: unchanged against 9a852bf8b7.
5. SITL board px4_sitl_indi builds in the px4-indi-sim image.
