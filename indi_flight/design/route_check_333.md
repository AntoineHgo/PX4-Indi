# Route check S333 (2026-12-05)

Written by the orchestrator, not a sonnet agent: the session cap ($1.49) does not fit an agent that re-reads
STATE/DECISIONS/ANOMALIES/journal to restate route_check_328, whose findings still hold.

1. Shortest path? Yes for the one unblocked leaf. Every other P6 leaf waits on Q49-Q53 (asked today); P6.G2.RATE is
   the only leaf that can move without an answer.
2. Root decision: gate scorers and validity rules were fixed before INDI mode flights (route_check_328); for G2.RATE,
   the PM 45 deg limit against an INDI rate loop whose PM sits at 43-45 deg on every cell.
3. Fresh start: fly the PID reference of the failing cell first (owner rule), then ask or search, not build key 2 first.
4. (5) Gate items moved since S328: P6.G2.RATE key-1 scores (15/15 flown, roll/pitch PM below limit). No DONE leaf.
5. (6) Cut: no key-2 script, no yaw re-fly, no notes on blocked rows until the PID reference is in. If PID PM is also
   < 45 deg: Q54 (row may be a test defect), then WAIT_OWNER since no unblocked leaf remains. If only INDI fails: one
   session of cause search (attitude/rate loop delay budget), then re-open the decision it points at.
