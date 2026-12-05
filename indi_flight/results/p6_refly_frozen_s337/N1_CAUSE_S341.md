# N1 moving-entry thrust step, cause check (S341)

Method: `bench/n1n4_edges.py` read, then re-measured from the .ulg of old (results/p6_g5_n1n4_move_fs_s295/{move,hover}N, still on disk) and new (build/p6_refly_frozen_s337/work/n1n4_{move,hover_seed}N). Throwaway scripts in build/n1cause/ (not in repo). Scorer and firmware untouched.

## 1. What the scorer measures
- Signal: collective = mean of the 4 `actuator_motors` control[0..3] (linear thrust command), on both sides of the edge.
- Step = |mean over [e, e+0.1 s] - mean over [e-0.1 s, e]|, e = vehicle_status.nav_state edge into the INDI id (23).
- Denominator: `MPC_THR_HOVER` from the log's initial parameters (script line 267). Not MC_INDI_THR_HOV, not the hover estimate.

## 2. Numbers (step in motor-mean units, percent of the scorer denominator)
Denominator is 0.137 in old and new logs alike (MPC_THR_HOVER unchanged; MC_INDI_THR_HOV was 0.5 old, 0.137 new, which the scorer ignores).

| run | pre-edge collective | abs step old | abs step new | % old | % new |
|---|---|---|---|---|---|
| move1 | 0.1354 / 0.1351 | 0.0108 | 0.0207 | 7.85 | 15.12 |
| move2 | 0.1351 / 0.1352 | 0.0125 | 0.0207 | 9.13 | 15.11 |
| move3 | 0.1349 / n/a | 0.0113 | 0.0204 (JSON) | 8.28 | 14.91 |
| hover 1-3 | 0.1363-0.1368 | 0.0001-0.0002 | 0.0001-0.0009 | 0.08-0.15 | 0.05-0.69 |
move3 new .ulg is not readable now (work dir being rewritten); its JSON value used.

## 3. Conformance
Denominator 0.137 vs logged hover collective just before the edge 0.1349-0.1368 (same window rules): conformant, difference 1 %. Percent against the pre-edge collective: moving old 7.94 / 9.25 / 8.41, new 15.33 / 15.31 (move3 about 15.1). Hypothesis (denominator changed) REFUTED. No rule B (i) scorer conformance candidate from this.

## 4. The step is real: it doubled in absolute terms (0.011-0.0125 -> 0.0207)
Logged `indi_control_status` (20 ms bins after the edge), new move1/2: collective jumps in the first sample to 0.158 and plateaus at 0.160 within 0.15 s (thrust_measured 0.148 -> 0.160, thrust_increment small and smooth, |acceleration_setpoint| 7.5 -> 8.8 m/s^2, almost all braking along y). Old move1: the command was noisy (thrust_increment +-0.04, motor_command swinging 0.12-0.21 at ACT_TC 0.05) and the mean climbed slowly, 0.1354 -> 0.1461 -> 0.1497 -> 0.1639 -> 0.1734 in 0.1 s windows, so the first 0.1 s window caught only half of the rise. Both entries demand the same braking acceleration (about 8.3-8.7 m/s^2, tilt before edge 8.3-8.6 deg); the new loop (ACT_TC 0.033, K 8.5) delivers it in the first window and settles at 0.160 (+0.025 over hover, 18 %), while old overshot later to 0.173 (outside the window). vehicle_thrust_setpoint (stock) is flat at -0.135 before and after; it is silent after the edge, so only the INDI command moves. The thrust "term" that jumps is the commanded collective from the braking acceleration setpoint, not an increment term.

## Conclusion
Not a scorer artefact. Same denominator (0.137), true hover 0.135-0.137; absolute step about 1.7-1.9x larger, because the faster, less noisy loop reaches the braking collective inside the 0.1 s window. The N1 FAIL (14.9-15.1 %) stands.
Unverified: why the commanded braking acceleration is applied as a step at the edge rather than ramped (firmware, not chased); old binary was not re-run on the frozen parameters, so the split of the doubling between ACT_TC, K and the 0.5 vs 0.137 THR_HOV is not separated.
