# Route check 376 (2026-12-06)

1. Shortest path? Mostly yes (order RATE, ACCEL, STEP, FREEZE, B150), but the last two sessions only wrote
   tables and STATE trims. RATE is the only flown-and-unscored leaf; ACCEL/STEP cells are not in chain.sh yet.
2. Blocker: in-window telemetry holes > 10 ms (max 26 ms roll_267 s1) need the GATES leave-out check, and the
   S375 table (RE-FLY 5 / LEAVE-OUT 4 / VALID 6) is unverified. Minimal set: (a) run the keyed rule B
   leave-out script on the 4 LEAVE-OUT cells, (b) re-fly the 5 RE-FLY cells directly, without verifying the
   table (re-fly is the cheap, conservative action; a wrong RE-FLY costs one cell, a wrong VALID would be
   caught by the leave-out script anyway), (c) rescore, write SCORES_RATE verdict, close the leaf.
   Only open check: is indi_control_status in the controller class per GATES G1 (decides if the 5 are real).
3. Consequence of D-OWNER-Q56/Q57 (one full re-fly) combined with the S337 whole-log 10 ms hole rule
   (D-AUTO-C-G4AGREE style precedent) being re-derived instead of applied mechanically.
4. Fresh start: apply the S337 hole verdicts per cell in the same session as scoring, re-fly any cell with
   an in-window hole >10 ms or a class fraction over bound without classifying, no haiku table, no STATE
   prose for rules already in README l.99-130.
5. Moved since 369: none closed. G5A FAILED (S371), G5.2 PID reference closed NOT PASSED (S372, rule A),
   G5B FAILED (S373/374). RATE, ACCEL, STEP, FREEZE still TODO.
6. Cuts: drop the verification agent for the S375 table; drop gt sim-info 13 % check unless a bound exists;
   no more route checks or STATE trims until RATE closes; fold ACCEL/STEP cell flying into the same re-fly
   batch as the 5 RATE cells (closes gap item c at once); settle G5.8 linkq by rule C, not new analysis.
