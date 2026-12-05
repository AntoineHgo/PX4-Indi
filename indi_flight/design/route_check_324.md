# Route check S324 (2026-12-05)

Written by the orchestrator, not by a sonnet agent: the session cap ($1.24) does not cover a route-check agent and
the startup reads together. Inputs: STATE.md, PLAN.tsv P6.G4 leaves, JOURNAL S321-S323, route_check_320.

1. Shortest path? Yes on content: P6.G4.CHATTER is the next leaf (PROFILES DONE S321, prerequisite (ii) closed S322).
   No: on means. S323 and this session launched nothing because the only task left, item (i) "extend
   g4_chatter_skip_key1/2 with an INDI-window argument and a 3 s entry-edge skip, self-test, second key" was sized as
   one sonnet-high agent, and a $1.24 session cannot hold twice its cost after the startup reads (~$0.45).
2. Decision behind the stall: the brief size, not a design decision. Q50/Q51/Q49 still block their own rows only.
3. Fresh start would: launch the work agent right after the startup reads, before any other turn, and size it to one
   script per session.
4. (5) Moved since route_check_320: P6.G4.PROFILES DONE; G4.CHATTER prerequisite (ii) closed. Nothing since.
5. (6) Cut: item (i) is split into three session-sized tasks, each one agent, sonnet medium, launched first:
   (a) key 1: `--indi-window` + 3 s entry-edge skip in g4_chatter_skip_key1 with a synthetic self-test;
   (b) key 2: the same in g4_chatter_skip_key2, written without reading (a) (second key = independent implementation);
   (c) haiku low: score the 18 S320 logs with both keys, PID guard for the 33.3 Hz line, write SCORES and mark the leaf.
   G5.7 and G2.RATE stay queued behind G4 (one sim batch at a time). No new leaves are added to PLAN.tsv (owner rule).
