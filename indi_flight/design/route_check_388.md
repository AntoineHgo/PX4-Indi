# Route check 388 (2026-12-07)

1. Shortest path? Yes in direction, slow in pace. Firmware is frozen (D-FREEZE-0986b4b7), every row that can be
   re-flown is scored, and B150 plus PID60 are the last two flight leaves before P7. S386/S387 produced no DONE
   leaf, but they were the pre-test (wind check, 3/3 pass), which the plan requires. The risk is a third session
   spent on side questions before launch (chatter reading, scipy, item 7).
2. Difficulty follows from D-OWNER-Q40 (option B ranges, no stacked saturation + weak-motor corner) combined with
   the earlier "G5.10 skipped, covered by G3 C3". That left a coverage hole which D-G510-COVER (S388) closed by
   keeping G5.10 SKIPPED and listing it as a report limit. Item 7 is therefore settled; nothing blocks B150 but the
   chatter reading and the scipy path.
3. Fresh start: write down at freeze time which gate item each G3 draw covers (including saturation), accept the
   33 Hz-stream chatter as a known item-2 exclusion in the scorer before the pre-test, install scorer deps once,
   and launch B150 in the same session as the pre-test score instead of a separate decision session.
4. P6 leaves not closed: P6.G3.B150 TODO (needs chatter item check + scipy in /tmp/indi_pr_pydeps, then launch
   0-149); P6.G3.PID60 TODO (no blocker, reported only; run after or beside B150 on the same binary); the ACTIVE
   row is the P6 parent rows left open until those two close. G5.10 SKIPPED (final, D-G510-COVER). FAILED leaves
   (G2.ATT, G2.ACCEL, G2.STEP_RP, REFLY2.ACCEL/STEP/G5A/G5B) are verdicts, not work.
5. Moved since route_check_376: RATE closed DONE (S378); G4 chatter PASS by owner decision (S379); G5.8 link 3/3
   on Q48 ref; ACCEL FAILED (S381, xy PM 30.5-32.8); STEP FAILED (S382, STEP_RP 6/6 never settle, YAW 3/3);
   FREEZE DONE and N1 DONE (S385); B150 pre-test 3/3 (S387); D-G510-COVER (S388).
6. Drop/simplify: (a) no new anomaly or MINOR work; all deferred anomalies stay parked and go into the v2 limits
   list. (b) Do not re-investigate xy accel PM or STEP_RP: they are FAILED with existing evidence and no firmware
   fix is pending (freeze text). (c) Run PID60 in parallel with B150 (reported, not a pass condition). (d) Score
   B150 by one script with a fixed pass rule (rule A for shared PID failures) and no per-run agent review.
   (e) Start v2 skeleton (results-first table from existing SCORES_*.md) while B150 flies; the "no v2 drafting"
   cut can lift once the launch is done. (f) No further route checks until B150 is scored.
