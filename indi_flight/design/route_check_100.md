# Route check 100 (S511, 2026-12-27, supervisor: no verified DONE leaf in 2 sessions)

Read: STATE, QUESTIONS directive 2026-12-26 (items 1-12), PLAN P15 rows, JOURNAL tail, PR4_REVIEW_CHECK (rows 1-4), DECISIONS headings, ANOMALIES head, route_check_99 head. No source read.

1. Shortest path? Direction yes, pace not yet. P15 follows the directive order and nothing is off-plan. But the directive's "check all 36 items, then fix" puts 3 check leaves (P15.0.2-4, about 28 items) before the first fix, and the two sessions so far produced 4 rows. The check also repeats work a fix agent has to do anyway (read the same code).
2. Cause: directive item 2 ("check first, then fix, no checkpoint in between") as one global table, plus the S510 session being a $1.2 intake (worktree, sources, PLAN). Sonnet/high agents at ~8 findings each is sound; the cost is the table-before-fix ordering, not the verification itself. No design decision from DECISIONS is involved (last entries are D-OWNER-Q70, D-AUTO-C-P14-ESCRPM, unrelated).
3. Fresh start: same scope and order a-h, but check and fix per group. One agent per group reads the findings, writes the table rows, and fixes CONFIRMED ones in one pass. The table is still complete at the end, so item 2 holds in substance. Start with the BLOCKERs (a, b: rows 1-4 are already CONFIRMED, so fix a and b now).
5. Moved since route_check_99: nothing from P4 is relevant now. P4-P14 are DONE, v4 frozen and pushed (S507), P14 closed S509 (Q70 A). New since: P15 added S510 (P15.0 to P15.q), P15.0 split S511 into 0.1-0.4, P15.0.1 DONE. Gates: no change (v4 verdicts stay with 03b1f01046). Not moved: P15.0.2-4, a-h, s1, v, r, q.
6. Drop or simplify (directive kept: second keys for a, b, c, 7, 10; final review; verification flights):
   - Merge check and fix per group (see 3); keep the table file as the record. Rows 1-4 are done: start P15.a and P15.b fixes immediately, and run the P15.0.2 check agent for c-d rows in parallel (2 agents max).
   - Docs/board findings (g: 9, 27-29, 31, S3, S4; also f: 21, 22, 24-26, 32 if trivial): sonnet/medium, one agent, check and fix in one commit each, no second key (directive asks none).
   - Second keys: run a, b, c as one review over three commits in one session (the directive is per group, not per session); 7 and 10 in the same pass as final review where it can sit, but keep the separate key for them.
   - Verification P15.v: one driver, one batch of at most 30 flights; do not run the smoke separately per group. Fly only after a-e (control-law groups) are in; docs groups need a build only.
   - S1: do the Gazebo reproduction only once, inside P15.v's batch; the structural-fix hunt stays capped at one session.
   - h (finding 23, pure move) last and cheap: if budget is short, leave it as the droppable commit with a note in Q71.
   - Per session ~$6: target one group (fix + commit + check) per session; do not start a session on intake or table formatting alone.
