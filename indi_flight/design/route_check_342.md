# Route check (S352, requested as "100"; replaces the S289 route check 100, kept in git 4cd6b5c542)

Last route check before this: design/route_check_341.md.

## 1. Shortest path? Next leaf and blocker
Yes, with one correction: P6.FW.ENTRY is already DONE and verified (PLAN.tsv, commit c7f4cf14b1; evidence
`commit:d56ef37328@pr/indi-control; file:results/p6_fw_entry_s347/SEED_KEY2.md`, `plan.py --verified` lists it). The
"leaf not marked" line in STATE.md next action 0 is stale. P6.FW is 3/4. Next leaf of the ACTIVE item P6: P6.FW.GAP
(then P6.REFLY2, then P6.G5.N1 and the other re-fly rows). Blocker: nobody has run the P6.FW.GAP coder. It was deferred
twice because the session budget ($1.05) is below one sonnet-high firmware coder plus key 2. Not a technical block:
method fixed in D-Q57-GAP. The 017 probe INDI half is a side task (Q57 owner amendment) and does not block GAP.

## 2. Decision behind the difficulty
D-OWNER-Q56/Q57 (S347): two firmware fixes in one unfreeze, followed by a single re-fly. Every leaf behind the unfreeze
(REFLY2, N1, B150/PID60) waits for the larger fix (GAP: per-motor gain, output-space limits, two keys, 0.7 motor test,
probe). Budget caps then turned each session into trim/probe work with no leaf closed. The stale-binary failure of the
017 probe is a runner/worktree issue (binary 4d2044ec predates ENTRY and names mc_indi_rate_control), not a decision.

## 3. Fresh start
Give P6.FW.GAP a dedicated full-budget session first, with no probes or state trim ahead of it; split it into leaf
sub-steps so partial progress is verifiable (GAP.CODE+unit test, GAP.KEY2, GAP.PROBE007). Build the binary once in
/tmp/indi_pr_control and have the runner refuse a binary older than the branch tip (check sha in px4.log).

## 5. Moved since route check S341
Closed: P6.FW.Q57LIT (design/q57_literature.md), P6.FW.ENTRY (two keys, J 30 kept, N1 probe 15.1 % -> 0.38 %),
S344/S345 G3 PRE flown and scored 1/19 with its a)-c) items closed, Q55 freeze at K 8.5, Q56/Q57 answered. Not moved:
P6.FW.GAP, P6.REFLY2, P6.G5.N1, G3 B150/PID60. G2.ATT/G2.ACCEL FAILED and G5.11 FAILED (verdicts as written).

## 6. Cuts
- Mark ENTRY DONE: nothing to do, it is DONE; fix STATE.md action 0 (delete the "not yet marked" clause).
- Next session task = P6.FW.GAP coder only; no route check, no state trim, no probes first.
- Defer the 017 probe INDI half until after P6.FW.GAP: one re-fly of every INDI row follows anyway, and the probe
  would fly a binary that is about to change; run its PID half result as already taken.
- Run the 017 INDI half, if kept, only on the post-GAP binary, with a sha check against the branch tip.
- Key 2 for GAP in the same session as the coder (one reviewer, targeted), as in ENTRY.
- Draw-007 probe over tau_g {0.2,0.3,0.5,1.0}: start at 0.2 and 0.3 only; add 0.5/1.0 only if those fail (D-Q57-GAP
  already doubts 0.5-1 s).
