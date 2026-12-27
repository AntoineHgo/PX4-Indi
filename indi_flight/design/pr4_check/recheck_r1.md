# R1 recheck: thrust on a landed vehicle when the position is lost (65a0faf934 vs 82bfd5e4bb, host g++)

`PR_TREE=<tree> bench/pr4_review/build.sh bench/pr4_review/law/touchdown_position_lost.cpp <out> && <out>`
Old tree: `git archive 65a0faf934 src platforms boards`. Land detector flags are scripted. x500 and light airframe,
position lost as "no position cycle" and as "cycles without position/velocity": same results.

| Case | 65a0faf934 | 82bfd5e4bb |
|---|---|---|
| A landed, then lost 5 s: max thrust (x500 / light) | 0.500 / 0.137 = hover, after 1.00 s: FAIL | 0.000: PASS |
| B landed true in flight, lost 2 s: thrust while flags set | hover | 0.000 |
| B same, after the flags clear: back above 0.95 hover | 0.001 s | 0.001 s (one cycle) |
| B ground_contact or maybe_landed only, lost: hover after | 1.001 s (the loss timeout) | 1.001 s |
| C normal touchdown, position valid: thrust and motor command hash | f91db74e / 44f731df | identical |

## Verdict: the code change does what it says; R1 is NOT FIXED for a full loss of the local position
Fixed while `landed` stays true (e.g. only v_xy lost, v_z still valid).

Traced in `MulticopterLandDetector.cpp`, not run: if `vehicle_local_position` stops for 1 s, or v_z and z_deriv are
both unusable, `vertical_movement` is true, so ground_contact clears (:187-200, :272-275). maybe_landed then needs
ground_contact (v_z still valid) or 8 s of minimum thrust (no vertical estimate, :318-320), and landed follows it.
So on the ground, less than about 8 s after touchdown, `landed` clears at about the time of the INDI loss timeout,
the touchdown is reset and the hover thrust is commanded, as before the fix. R1 names "position stops" as a trigger.
Case A passes only because the program keeps `landed` set.

## Side effects on the other users of position_lost
Level attitude setpoint and dropped feedforwards are unchanged; the rate increments stay stopped while landed.
Landed without an active touchdown (never entered, or ended by a climb setpoint) still gets hover thrust on loss.
A reset is not undone if `landed` returns while the position is still lost: only updatePosition starts a touchdown.

## Unverified
The land detector sequence above (no closed loop with the real detector, no SITL or flight); NuttX build; unit tests.
