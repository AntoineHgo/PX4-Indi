# Route check 100 (S289, 2026-12-04)

Read: STATE, plan.py, PLAN.tsv P4-P7, JOURNAL tail, QUESTIONS Q40, route_check_99, D-MODE-SETPOINTS. No source read.
Supervisor: no new verified DONE leaf in 2 sessions (S287 closed P4.d2, S288 design study).

1. Shortest path? Mostly yes. The ACTIVE item P4 is 18/21; the remaining leaves are P4.e.1-3 (PRs). Work on the setpoint
   fix is not on that path (it serves P6, not P4.e) but it is small, unblocked and needed before any P6 trajectory row.
   S288 itself produced no leaf (study only), which is the cause of the supervisor flag, not a detour.
2. Cause: two decisions. (a) The owner's rule that the mode is its own flight mode with stock zero diff
   (directive 2026-12-02 late): it makes the mode hold-only unless it requests offboard setpoints, which was found
   only at the first flight (S287). (b) Q40: the sim prune (which injectors stay in pr/indi-sim) is tied to the P5
   campaign option, so the PRs wait for the owner.
3. Fresh start: same design. Fly the pre-test flight (hold plus one setpoint leg) right after d2.6, not after d2.9 and
   two key-2 rounds, so the missing setpoint source would have shown in S285 and the fix would have been a fixup of
   d2.6. Also open the sim PR as soon as it is keyed, and ask the prune question with the PR, not as a gate on it.
4. Blocker of P4.e.1: owner answer to Q40 (prune now or after the option), nothing else; the PR itself is ready.
   The session is not blocked on the owner for the setpoint fix: it needs a commit, gtests, SITL build and key 2.
   A WAIT_OWNER is not warranted while that work runs.
5. Moved since RC99 (S283): P4.d2.4-d2.9 reached verified DONE, then P4.d2 itself (746546e2fd) and P4.f (Q40 asked).
   P4 went 11/21 to 18/21. Gates: none moved (v1 verdicts frozen; P6 rows come after P5). P5, P6, P7 untouched.
6. Cuts, concrete:
   - Setpoint fix: one commit on pr/indi-control, one key 2 on that single line against D-MODE-SETPOINTS (sonnet
     medium, one interface); no new design note beyond PR_CONTROL_SETPOINT_NOTES.md.
   - Fix probe: reuse the pre-test harness (constant LOCAL_NED leg, then sender stop); no new scorer, no campaign.
   - Do not wait for Q40 to do P4.e prep: draft both PR bodies now; if the owner is silent for one session, open
     pr/indi-sim with the prune as a follow-up commit (RC99 e) instead of blocking.
   - Keep the NaN-field check of a position-only setpoint to one gtest; leave the MINORs recorded in STATE as they are.
   Setpoint fix as its own PLAN leaf? Yes: P4.d2.10 with commit:<sha>@pr/indi-control plus the probe result file, since
   it is a real firmware commit that P6 depends on; this also gives the supervisor a verified leaf.
