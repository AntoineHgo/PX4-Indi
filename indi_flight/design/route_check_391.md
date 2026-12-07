# Route check S391 (2026-12-07, supervisor request: 5 sessions without a verified PLAN leaf)

Written by the orchestrator without an agent: the answer is unchanged from route_check_388 and the
session cap is $1.20.

1. Shortest path? Yes. The next leaf P6.G3.B150 waits only on CPU time. Runs 0-46 are done (rc 0) and
   run 47 is in flight at about 2.6 min/run, so about 4.5 h remain. PID60 (reference) runs 1-59 fly
   alongside.
2. Which decision causes the difficulty? None. The cause is the campaign size (D-OWNER-Q40 B, 150 runs).
3. Fresh start? It would do the same: one binary (0986b4b7) and one keyed checker (g3_checks plus rule A).
5. Gate items moved since route_check_388: none scored. B150 went from run 3 to run 46, and PID60 was
   launched.
6. Drop or simplify: nothing more to cut. v2 drafting stays cut (S341). The PRs have no owner comments
   (checked S391). The session ends after the commit, and no agent is spent while the batches run.
Next session: if both status files end, commit the metrics and score B150 items 1-5 with PID60
alongside (sonnet/medium). Otherwise commit the progress and end.
