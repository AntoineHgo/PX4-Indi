# Route check S328 (2026-12-05)

Inputs: STATE, plan.py (P6 21/32), JOURNAL S321-S327, QUESTIONS Q49-Q52, route_check_324. Read only, no results trees opened.

1. Shortest path? No. P6 went 21/32 with no leaf verified since P6.G4.PROFILES (S321). S322-S327 added evidence on
   open rows (G4.CHATTER scored, G2.ACCEL z re-fly, G5.7 flown) but every scored row ended INVALID or "pending owner".
   The unblocked work (G5.7, G2.RATE) is the only path that can still move a leaf without an owner answer.
2. Decision behind the difficulty: leaf definitions and scorers were fixed before the first INDI flights, and each one
   misfits the INDI mode as built. G2.ACCEL z: validity window below the 0.67 Hz crossover (Q51). G4 cruise: GATES
   chatter rule trips on a 33.3 Hz line that is the driver's 30 ms setpoint stream and also appears in PID (Q52). G5.11:
   the injection is a transient estimate glitch, not a reset (Q49). G5.7: the sequence list lacks nav_state 23 and
   the 1.5 m/s entry rule does not hold from H/A/S at rest. Plus the S318 root: MC_INDI_THR_HOV was never set on 4040 (Q50).
3. Fresh start: write each scorer's validity rule against one pre-test flight of the real mode before the batch; set
   vehicle params from the airframe file at mode entry (hover thrust); put the leaf's pass rule and its known
   exclusions (driver stream line, hold-at-entry mode) into GATES before flying; ask one question per misfit at
   the pre-test, not after the batch.
4. Blockers, leaf -> blocker: G4.CHATTER -> Q52 (cruise 0/9 on the 33.3 Hz line); G2.ACCEL (FAILED row) -> Q51 (z
   validity) and Q50 (re-fly scope); G5.11 -> Q49 (xy); G5.7 -> scorer fix (nav_state 23) plus a metric check
   (jump vs braking peak) plus the PID P->Hold reference, and possibly an owner question; G2.RATE -> nothing (tooling
   READY, pre-test then 3 axes x {800, 400} x 2 seeds); G2.ATT, G2.STEP_*, G3.PRE/B150/PID60 -> order (G3 last).
5. Moved since route_check_324: nothing reached DONE. G4.CHATTER: scored (hover 9/9, cruise 0/9), Q52 asked. G2.ACCEL
   z: Q51 asked, c->a 1.04, INVALID. G5.7: flown S327, both keys INVALID, 10/10 edges, thrust worst 0.27 %. Q49, Q50 open.
6. Cuts, ranked:
   a. Do not WAIT_OWNER as a whole session: Q49-Q52 each block only their own rows and two leaves are free. Spend
      only on G2.RATE and G5.7; do not touch G4, G2.ACCEL, G5.11 rows until answered.
   b. Fly P6.G2.RATE now (pre-test cell first, then the 12-cell grid): it is the only leaf that can turn DONE with
      no owner input, so it is the shortest path. Skip the 267 Hz reported cells if the budget is short.
   c. G5.7: spend one cheap check (scorer window vs N1 braking peak; one haiku/sonnet-medium agent, plus the
      scorer fix to accept nav_state 23 and rest-entry edges) and the PID P->Hold reference flight, which the owner
      rule requires. If the INDI P->I 26-34 deg is still a peak at a 1.6-2.2 m/s entry, the 5 deg limit is a
      test-definition misfit for a mode that holds position at entry (N1 already tests entry): make it Q53
      (options: keep the limit on rest entries only / judge the jump not the peak / row FAILED as written) and block only
      G5.7. Do not search a cause or touch firmware before the PID reference exists.
   d. Ask Q53 together with a reminder of the oldest open question so the owner answers in one pass; no new
      leaves in PLAN.tsv (owner rule).
   e. Drop: the exit-edge NaN thrust cause search and any G4/G2.ACCEL re-scoring until their answers arrive.
