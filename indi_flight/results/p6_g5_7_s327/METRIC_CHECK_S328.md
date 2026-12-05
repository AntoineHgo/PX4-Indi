# G5.7 attitude metric check (S328): jump at the edge or braking peak?

## Definitions
- GATES.md:478-482 (G5.7 exact test, S139): attitude jump = max truth tilt ERROR (angle between truth body z and the
  `vehicle_attitude_setpoint` body z) over [edge+0.3 s, edge+1.0 s] <= 5 deg. GATES.md:482-484 says the setpoint legitimately
  changes at a switch (hold brakes from 3 m/s); first 0.3 s is rise, reported, not gated. Row text: GATES.md:379 "attitude jump <= 5 deg".
- Scorer key 1: bench/g57_check.py:36-47 `tilt_metrics` implements exactly that (truth z vs interpolated setpoint z, max over
  [te+0.3, te+1.0]); `rise_peak_err_deg` = same error over [te, te+0.3).
- N1 scorer: bench/n1n4_edges.py:25 and :106-113 `_tilt_jump`: |mean truth tilt over [e, e+0.1] - mean over [e-0.1, e)|
  (owner Q40b a), truth tilt from vertical, no setpoint involved. Gate 5 deg (TILT_LIM).
- So the two differ in kind: G5.7 = tracking error to the setpoint topic over 0.3-1.0 s after the edge (a post-edge window);
  N1 = step of the truth tilt across the edge in +-0.1 s.

## Numbers (existing scripts only, S327 raw logs runs/*/flight.ulg present)
`python3 bench/n1n4_edges.py --mode-id 23 runs/<s>/flight.ulg`, entry edges (nav 2 -> 23), 4 runs:
| edge | speed m/s | N1 tilt jump deg (pre/s1/s2/s3) | truth tilt max after edge (s1) | G5.7 key1 err deg (s1) | rise-peak err (s1) | setpoint step (s1) |
| 1 P->I | 2.1-2.2 | 0.74 / 0.56 / 0.64 / 0.55 | 26.6 | 32.25 | 26.1 | 1.16 deg |
| 3 P->I | 1.6 | 1.05 / 0.95 / 0.89 / 0.97 | 20.9 | 26.37 | 22.7 | 1.18 deg |
H/A/S->I entries (edges 5,7,9): N1 jump <= 0.07 deg, speed 0.
Under the N1 definition all P->I edges would PASS (<= 1.05 deg vs 5 deg), as N1 did for the 3 m/s entry (0.64 deg, tilt max 41.6,
results/p6_g5_n1n4_move_fs_s295/move1/n1n4.txt).
Setpoint step at the edge is only 1.2 deg, yet the error is 22-26 deg already in 0-0.3 s and 26-34 deg at 0.3-1.0 s: the
truth tilts to brake (26.6 / 20.9 deg max) while the logged `vehicle_attitude_setpoint` stays near the pre-edge value.

## Verdict: ambiguous, leaning peak (metric measures the braking response, not the jump at the edge)
- Truth tilt does not jump at the edge (<= 1.05 deg); the 26-34 deg is the braking tilt developing in 0.3-1.0 s.
- The scorer matches the GATES text (no scorer/text discrepancy in definition), but the text itself is at odds with its own
  stated intent (lines 482-484: the setpoint changes legitimately when holding brakes): a tracking error against a setpoint
  topic is only meaningful if that topic carries the controller's attitude command.
- Unverified: whether in INDI mode (nav 23) `vehicle_attitude_setpoint` is published with the INDI command at all. The numbers
  (setpoint step 1.2 deg, error ~ truth braking tilt) suggest it is stale/posctl-last or not the INDI target. Not checked in
  firmware/log (no new analysis code written). If true, the G5.7 error is a measurement artefact of the setpoint source
  rather than an INDI attitude-tracking failure.
- Also note: the N4 verdicts printed by n1n4_edges on these logs are FAIL (status_silent on the exit edges); irrelevant to this
  question, not analysed.

## Orchestrator check (S328): point 5 resolved
`mc_indi_control` on pr/indi-control 3f7ff4996f publishes only actuator_motors, indi_control_status, setpoint_config,
arming_check_reply and the ext-component requests: no vehicle_attitude_setpoint, and IndiControlStatus has no attitude
field. In nav_state 23 the topic is stale (last stock value before the edge), so the 26-34 deg G5.7 error on P->I edges
is truth tilt while braking minus a frozen setpoint: a measurement artefact, not a tracking error. Owner question Q53.
