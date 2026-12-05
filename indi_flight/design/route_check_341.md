# Route check S341 (read-only; STATE, PLAN P6 rows, JOURNAL tail, route_check_339, Q55 + 2026-12-05 directive, SCORES_G2_G4)

1. Shortest path? Yes for the scoring half: one frozen 112-flight chain, scripted scoring, no per-row agents. No for what is
   left after it: G2.STEP_RP/YAW, G3 (PRE/B150/PID60), G5.11 xy and G2.ATT xy each need NEW flights; nothing else is on the path to P7.
2. Root decisions: D-OWNER-Q50 (re-fly every DONE row on one final config) + D-OWNER-K-RESPONSIVE (freeze tied to a tracking
   test), then D-FREEZE-K85 after Q55. Six sessions went to margin tuning, the Q55 wait and the chain, not to closing leaves.
3. Fresh start: PID reference first, STEP_RP read against drag before tuning, one freeze, one chain, and a "closes directly from
   cells" leaf list written before flying, so scoring and closing happen in the same session as the flights.
4. Blocker: no owner wait now (Q55 answered). Leaves did not close because every one needed frozen cells, and the cells were
   flown S338-S340. The "no DONE in 6 sessions" report is stale: PLAN shows 14/32 (G2.RATE DONE S340, was 13). The chain
   also produced FAILED verdicts (G2.ACCEL, G4.CHATTER, G5.2) that count as closed but not DONE. G5+N scoring is the only
   thing between the chain and 6 more leaves (G5.5, G5.8, G5.9K/R, N1, N3-N5).
5. Moved since 339: chain flown and committed; G2.RATE 15 cells PASS both keys (yaw PM 49.9 after A-69); G2.ACCEL z and
   G4.CHATTER FAILED on frozen evidence; G4.PROFILES DONE; hole check on cells applied by hand (no leave-out scorer built).
   G5+N in progress. G2.ATT, STEP_*, G3, G5.11 unchanged TODO.
6. Cut/simplify: (a) close G5.5, G5.8, G5.9K/R, N1, N3, N4, N5 straight from SCORES_G5_N.md, DONE or FAILED, no re-fly.
   (b) rule A for any shared PID/INDI limit miss (G4.CHATTER is already PID-guarded); keep the 2x exception for G5.9/N1-N5.
   (c) G2.ATT: close NOT PASSED/INVALID "xy not flown" under rule C (cf. G2.ACCEL z) unless xy is cheap; do not fly it.
   (d) G5.11 xy: per D-OWNER-Q49 fallback B after one pre-test pair; skip the 3 seeds if the pre-test fails.
   (e) G3: size to what proves the claim: PRE 20 first; run B150 + PID60 only if the pre-test is not a shared fail (rule A), else close all three on PRE. Defer the v2 draft until G3 verdicts exist.
Next 5 actions:
 1. P6.G5.N1/N3/N4/N5 (and N2 recheck): finish SCORES_G5_N.md, close from it, one digest line each.
 2. P6.G5.5, G5.8, G5.9K, G5.9R: close from the same file (rule B only for scorer fits, rule A for shared fails).
 3. P6.G2.ATT: close from existing accel cells, state xy not flown (decide, no flights).
 4. P6.G2.STEP_RP then STEP_YAW: Q55-A accel-vs-setpoint scorer, 3 seeds, frozen binary, two keys.
 5. P6.G3.PRE (20 runs, option B wind) then decide B150/PID60 sizing by rule A; P6.G5.11 xy pre-test in idle CPU between.
Then P7 (report v2) from the verdict files.
