# Route check 99 (S283, 2026-12-04, supervisor: no verified DONE leaf in 2 sessions)

Read: STATE, plan.py, PLAN.tsv P4*, JOURNAL tail, QUESTIONS directives 2026-12-02 late (items 3-14) and 2026-12-03, DECISIONS/ANOMALIES by id only. No source read. Latest earlier check: RC267 (2026-11-28, PDF stage).

1. Shortest path? Yes in direction, no in pace. Work is on the plan's next leaf (P4.d2.4) in plan order, no detour. But P4 is 11/21 and d2.4 has cost S281-S283 (3 sessions) for one leaf, with 5 leaves (d2.5-d2.9), 3 PR leaves and P4.f still ahead.
2. Cause: the key-2 rule applied one leaf at a time (build, then full review, then fix pass, then targeted re-check, each in its own session) plus the S282 split of one fix pass for budget (K2-2 in S282, K2-1/5/6/7 in S283). The rule is the owner's (item 10: two keys on control-law and allocator commits). The serial scheduling and the MINOR fixes inside the pass are our choice, not the owner's.
3. Fresh start: same design (MODE_DESIGN is sound), but (a) write d2.4 and d2.5 back to back and give both commits to one key-2 review (the note cites each 10-char sha; the owner rule is per commit, not per session); (b) fix only BLOCKER/MAJOR in the first pass, collect MINORs into the d2.9 cleanup; (c) run tests plus break-checks as the re-check of a test-only fix instead of an agent.
4. Blocker of d2.4: only K2-1 (no adaptAttitudeSetpoint after an EKF heading reset), in flight now as a fixup in S283, then the targeted MAJOR re-check and autosquash. Evidence needs a commit sha on pr/indi-control plus the KEY2 file; the sha will change at autosquash, so record it after that. No owner question and no external wait.
5. Moved since RC267: P4.a, b, b2, c, d1.1-d1.4, d2.1-d2.3 reached verified DONE (11/21); d2.4 committed (745fe2368a), K2-2 closed (f0afd3715a). Gates: none moved (v1 verdicts frozen; GATE_STATUS unchanged by owner rule, P6 rows come after P5). P5, P6, P7 untouched.
6. Drop/defer/simplify (rules kept: two keys on control law and allocator, F-10, stock zero diff):
   - d2.4: leave K2-5/6/7 and the other MINORs to d2.9 (item "closes MINORs"), close d2.4 on K2-1 plus the re-check.
   - d2.5: one key-2 pass jointly with the second control-law commit, no per-leaf session; use the 2 allowed agents (reviewer for d2.4 recheck while the coder starts d2.5).
   - d2.6/d2.7: no key 2 needed (not control law or allocator); do in one session, single commit each, tests only for entry/N3 hold/refusals already specified.
   - d2.8 (docs page): write in parallel with d2.6/d2.7, it has no code dependency; keep short (G1/G2 identification text from MODE_DESIGN).
   - P4.e.1: sim PR is already keyed (PR_SIM_KEY2); defer the prune (injectors, baro, quad5in model row 4) to a follow-up commit and open the sim PR as soon as d2.9 is green, since P5's campaign list is not needed to open it. Alternative if the owner prefers a pruned diff: keep the quad5in airframe out of the PR (row 4 option b), which costs nothing.
   - P4.f: draft the retest plan (one question from MODE_GATE_AMENDMENTS rows) while d2.9 runs, so P5 starts at once.
   - Defer A-60 and the carry-over limits (tiltrotor/heli, reversed motors) to the docs page text; no new work.
