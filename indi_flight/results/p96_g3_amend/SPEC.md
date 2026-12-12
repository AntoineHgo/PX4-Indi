# G3 scorer amendments T1-T3 (owner Q62, 2026-12-12): spec for both keys

Approval: QUESTIONS.md Q62 "Amendments: T1, T2, T3 yes, same criterion both stacks". Limits and thresholds unchanged. Reason class (iv)
for all three: the original criterion measures something other than the property it names (see each rule). Both stacks use the same rule;
stack = run.json `stack` ("indi" | "pid"). Times: ulog base, s = t_us * 1e-6 - ulog start_timestamp; truth stamps = sim_ground_truth
`timestamp_sample` (else `timestamp`). Applies to runs with run.json `g3_timeline` (B150, PID60, re-fly). Early-exit runs: unchanged
(items 2-5 NOT REACHED). Both keys keep the old rule behind a flag (key 1: `--pre-q62`) so old and new results can be tabled side by side.

## T1: item 2 (p, q, r sustained oscillation) is scored on the event hover to hold end, both stacks
- Window W = [t_a, t_b]. t_a = `g3_timeline.event_t0_us`. t_b = `g3_timeline.hold_end_us`; for stack indi also
  t_b = min(t_b, time of the first `vehicle_status.nav_state` change after t_a), i.e. the end of the nav_state 23 segment (PID: no nav cap).
- Input: truth `sim_ground_truth.angular_velocity[0..2]` (p, q, r, deg/s) for samples with t_a <= t <= t_b only. Nothing before t_a
  (take-off, climb, settle, the stock take-off and the first segment) and nothing after t_b (land entry, land, return) enters the detector.
- Detector, skips and limits unchanged: 4 s Hann windows, 1 s step, band 2-40 Hz, peak > 20 x band median, line RMS (peak +-2 bins) >= 5 dps,
  >= 3 consecutive windows within +-10 % frequency; windows holding a fault/gust step start (event_t0, event_t0 + 12 s) are skipped;
  the 3 s nav_state-change skip stays on (G3 class C text) and is applied inside W.
- Unchanged: item 2 position limit cycle (hold, 3 x 10 s), command chatter (G4, reported only), item 1 (whole airborne span), items 3-6.
- Original: p, q, r detector over the whole airborne span (first truth sample above the key's airborne height to the last), so the INDI run
  included stock take-off, return and land-entry phases it does not control (ITEM25.md item 2 group C, draws 75, 107, 143), the PID run
  included its own. New: the same window for both stacks, the part where the stack under test flies the event hover and the hold.

## T2: item 5 part B for stack indi drops the tilt-vs-q_d term
- Applies only to stack indi, when a position reference (trajectory_setpoint) exists (G3 position runs). PID unchanged (B keeps position error and tilt vs q_d).
- B per event e (fault start t_event = event_t0, gust t_event = event_t0 + 12 s): pass iff the truth log covers [e + 5 s, e + 10 s] and
  the 3-D position error to the time-matched `trajectory_setpoint` position (z re-zeroed to the rest height, linear interpolation, NaN or
  out-of-range samples excluded) is <= 0.3 m on every sample in [e + 5, e + 10]. The term "angle between the body z axes of truth q and
  `vehicle_attitude_setpoint` q_d <= 3 deg" is removed from B (for indi, both the gate and the "attitude reference present" test).
- Truth tilt (angle of the truth body z axis from vertical, truth q) on [e + 5, e + 10] is GATED as settledness (orchestrator
  S439, reading of the owner's "position error and truth tilt"): every sample satisfies |tilt(t) - mean tilt over the window|
  <= 3 deg (the original limit). A steady wind lean (3.3-4.6 deg, ITEM25.md 5-3) passes; an unsettled or oscillating attitude
  fails. The maximum truth tilt and the maximum deviation are also reported.
- Part A, stack indi: any tilt-vs-q_d term in the band used for t_recover is dropped the same way (band = position only); report
  every draw where this changes the A result. PID unchanged.
- Part A (back in band <= 5 s, no re-excursion > 0.3 m for 5 s): limits unchanged; for stack indi the band is position only (see the bullet above), PID unchanged. Pass of an event = A and B.
- Original: B = position error <= 0.3 m and tilt error vs q_d <= 3 deg, every sample in [e + 5, e + 10]. mc_indi_control publishes no
  `vehicle_attitude_setpoint`, so the logged q_d is stale (constant 0.5 deg) and the term measures wind tilt, not control error
  (draws 26, 49, 96, 123, 147). Precedent: D-AUTO-B-G57 (G5.7 uses truth tilt for INDI edges, same reason).

## T3: item 2 window-grid phase, same origin in both keys
- Finding (ITEM2_KEYS_S395.md, type a): key 1 started the 4 s / 1 s grid at the first truth sample above 1.0 m, key 2 at the first sample
  above 0.3 m over the mean of the first 800 samples, so key 2 sat 0.72-0.75 s earlier and the windows 0.25-0.3 s apart (draws INDI 10, 34, 74,
  PID 21 disagree only through this). GATES text (Sustained oscillation, "truth p, q, r on the uniform 800 Hz grid; 4 s windows, 1 s step") fixes
  no origin and no airborne height, so neither key matches the text more closely; both heights are code readings.
- Rule: grid origin = the first truth sample at or after t_a (the T1 window start). Window k = [t_k, t_k + 4 s), t_k = t_origin + k * 1 s,
  uniform resampling at the median truth rate starting at that sample, k = 0 .. while t_k + 4 s <= last sample <= t_b. The airborne height
  no longer enters item 2 (it stays in item 1 and in the legacy --pre-q62 / key-2 flag behaviour).
- Consequence: the first window [t_a, t_a + 4) holds the fault step start t_a and is skipped (counts unflagged) in both keys.
- Original: origin at each key's own airborne sample (grid of the whole-flight span).

## GATES draft: Owner amendment 2026-12-12 G3 T1-T3
> **Owner amendment 2026-12-12 (Q62 T1-T3, reason class (iv), both stacks, limits unchanged).** (T1) G3 item 2 (sustained p, q, r
> oscillation) is scored on one window for both stacks: from the event hover start (`g3_timeline.event_t0`) to the hold end (`hold_end`; for
> the INDI mode also not beyond the end of nav_state 23), not over the whole airborne span. Take-off, return and land-entry phases do not enter
> item 2. Detector, 3 s nav_state skip, fault/gust skips and thresholds as before. (T2) G3 item 5 part B for the INDI mode scores position
> error <= 0.3 m on every sample in [event + 5 s, event + 10 s]; the tilt-vs-q_d term is dropped because mc_indi_control publishes no
> attitude setpoint (stale q_d; precedent D-AUTO-B-G57); truth tilt is gated as settledness, |tilt - window mean| <= 3 deg; the same q_d term is dropped from the part A band for INDI. PID unchanged. (T3) the item 2
> window grid starts at the first truth sample of the T1 window in both keys (the two keys previously started 0.72-0.75 s apart).
> Original criterion and result stay on record: the B150 / PID60 tallies before this amendment (TALLY_FINAL.md) and the `--pre-q62` re-score.
> All B150 and PID60 draws are re-scored from the logs under the amendment; the previous result is shown beside the new one.
