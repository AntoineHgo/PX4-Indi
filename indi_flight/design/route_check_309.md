# Route check 103 (S309, 2026-12-04; replaces the S103 note of the same name, still in git history)

Read: STATE, DECISIONS tail (D-OWNER-Q46/Q47), ANOMALIES tail (A-65..A-67), JOURNAL tail (S302-S305+), RC101, RC102, plan.py P6 rows.
Trigger: no new verified DONE/FAILED leaf for S305-S308. P6 = 16/33 leaves.

1. Shortest path? Yes now, if the order is kept. Q46 (B) and Q47 (C) are answered, so G5.2/G5.3M re-fly and the G5.8 link
   row are plain flights with a defined verdict. Risk: all three are re-flights of rows already flown, they can close only
   G5.2, G5.3M, G5.8. G5.11 has had a free injector since S308 and is still unflown.
2. Decision behind the difficulty: D-OWNER-Q43/Q44 (shaped setpoint) plus the gate limits written for PID-era runs
   (xy overshoot, speed) that stock also misses; and the bundled G5.8 row (rc + link) whose link half waited on Q47. Not an
   engineering problem: leaves stalled behind owner answers and re-flights.
3. Fresh start: fly every free harness leaf first (G5.11, G5.10, G5.5, G2.RATE/ATT, G4) with the existing scorers, bundle
   all owner questions after the first data, and give every cause search one probe with a stated stop. Merge flights that
   share an entry (G5.8 link + G5.11 reuse the same hover/entry driver).
5. Moved since RC101/RC102: P6 DONE unchanged since S303 (G5.9K, G5.9R); Q46, Q47 closed (D-OWNER-Q46, D-OWNER-Q47);
   G5.11 injector confirmed (S308); G5.8 rc row 3 seeds both keys PASS (S306); G2.ACCEL stays FAILED.
6. Cuts, ranked:
   a. Fly G5.11 first, in the same session as the G5.8 link seeds (same driver entry); both can close in one session.
   b. G5.2 + G5.3M: one serial re-fly (12 flights, A-66), close FAILED-as-written if both stacks still fail xy os / speed
      (Q46 text already says so). No tuning, no re-fly after.
   c. G5.8 link row: one check log, 3 seeds, verdict; do not split the leaf.
   d. G5.10, G5.5: use existing scorers (g510_check.py); close FAILED-as-written on first scored result if a limit is a
      PID-era limit stock also misses (report INDI <= PID).
   e. G2.RATE/ATT: score from existing v2 cells (24 rate cells, 6 attitude cells) before any new flight.
   f. Defer: G2 accel z cause search, rc 3 m/s case (no moving setpoint stream), A-65/A-67 closing tests (no verdict depends).
   g. G3.PRE/B150/PID60 last: 230 runs of compute, only after G4/G5 verdicts; G3 is already NOT PASSED in v1.

Blocker per TODO P6 leaf:
- G2.RATE, G2.ATT: scorer/data reuse check (nothing owner-side); G2.STEP_RP, G2.STEP_YAW: harness (step hook unconfirmed).
- G3.PRE, G3.B150, G3.PID60: compute/time (serial runs); G3.PRE first, nothing else.
- G4.PROFILES, G4.CHATTER: nothing (existing harness, serial flights).
- G5.2, G5.3M: nothing (flights, Q46 B); G5.8: nothing (Q47 C, driver logging change).
- G5.5, G5.7, G5.10: nothing (existing scorers; G5.7 needs S1, DONE); G5.11: nothing (injector confirmed S308).
