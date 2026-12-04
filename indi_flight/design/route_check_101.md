# Route check 101 (S307, 2026-12-04)

Read: STATE, PLAN.tsv P6 rows, JOURNAL tail (S302-S306), ANOMALIES head, D-OWNER-Q40..Q45, route_check_100. No source, no runs.
Supervisor: no new verified DONE leaf in 2 sessions (S305, S306).

1. Shortest path? Partly. S305/S306 (G5.8 rc row, 3 seeds, 2 keys) are real work but the leaf cannot close:
   P6.G5.8 stays TODO until the link row (Q47). The G2 accel z peak search is a cause search for a leaf that is
   already FAILED (z as written, Q42 B); it can only make a leaf DONE if firmware changes, and the budget was
   too small for it (S305). Neither is on the shortest path to a new verified leaf.
2. Consequence of: (a) Q43/Q44 shaped setpoint (G5.2, G5.3M fail on both stacks, INDI <= PID, Q46), and
   (b) Q42 B "artefact check first" (G2 accel stays open as a search, not a verdict), and (c) the G5.8 gate row
   bundling rc and link rows, with the link reference only 1 Hz logged (Q47). Underneath: gates written against
   PID-era limits (xy overshoot, speed) that stock also misses.
3. Fresh start on P6: run all free harness rows first (G5.11, G5.10, G5.5, G2.RATE/ATT, G4) with existing
   scorers, ask Q46/Q47 together with the first data, and set a one-session bound on any cause search with a
   pre-stated stop (verdict FAILED with the probe as evidence). Do not re-fly after a failure without an owner answer.
4. Moved since RC100: P4 closed to PRs #2/#3 open; P6 DONE: S1-S4, PRE, N1-N5, G3.WIND_PID, G5.3H, FW.KILL,
   G5.9K, G5.9R, G2.ACCEL_INV; FAILED: G2.ACCEL. G5.2/G5.3M and G5.8 are WAITING/TODO on Q46/Q47. Since S302
   (last DONE) nothing new closed; rc row is progress inside an open leaf.
5. Cuts: stop the G2 accel cause search after one probe session (bound already in STATE item 3) and record FAILED
   with the S304 inversion as evidence; do not fly rc 3 m/s before a moving setpoint stream is confirmed (note it
   as untested if absent); do not re-fly G5.2/G5.3M/link.
   NEXT LEAF, unblocked: P6.G5.11 (EKF reset in hold, GATES row 383, Q12 B+D amended: xy truth excursion <= 0.5 m,
   no oscillation, tilt jump vs 95th percentile at no-event instants for yaw). No open question touches it. Cheapest
   path, existing scripts only: bench/run_wt_control.sh + bench/g5_events.py (ev_est_reset event) -> bench/g511_check.py
   (scorer, 3 seeds, fly serially, A-66) -> key 2 via the existing g5 key-2 script; results/g511_fix_s161 is the
   v1 reference for the layout. Risk: the ev_est_reset injector may exist only on pr/indi-sim; confirm it is in the
   worktree build first, else the leaf is not a one-session leaf (then use G5.10 via bench/g510_check.py).
   Split G5.8? Not as progress theatre. A split is justified here only because the two rows have different
   evidence (rc: rc-loss timeout, truth log; link: heartbeat reference at 1 Hz) and different blockers, and the
   rc row already has 3 seeds on both keys with the 3 m/s case the only open part. Recommend: do NOT split now; ask
   the owner in Q47's answer or amend the leaf note to "link row waits". If the owner prefers rows as leaves,
   split into P6.G5.8RC (after the 3 m/s case or its stated limit) and P6.G5.8L (Q47).
