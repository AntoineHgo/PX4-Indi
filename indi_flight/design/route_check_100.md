# Route check 100 (S357, 2026-12-06)

Written by the orchestrator (session cap $1.06, startup reads used half; no agent affordable).

1. Shortest path? Yes: P6.FW.GAP (Q57 B) is the only firmware fix left before P6.REFLY2, new freeze, B150.
2. Difficulty from: D-Q57-GAP (per-motor gain estimate in IndiAllocator) and the small session caps, which
   split one coder task into CODE1/CODE2 and left the leaves undone for 2 sessions.
3. Fresh start would: mark CODE2 DONE from its commit at once (01d061f94c, 189 gtest, 3 break-checks,
   results/p6_fw_gap_code2/CODE2.md) and run the SITL compile check before the key-2 review.
4. Blocker of the next leaf (KEY2): the px4_sitl_indi build of pr/indi-control at 01d061f94c is not done
   (module wiring of g_i publication not compile-checked) and make format is unconfirmed.
5. Moved since check 99: CODE1 DONE (c9dbfd53f2), CODE2 DONE (01d061f94c).
6. Cut: no 017 probe, no B150, no v2 work, no wrapper MINORs before KEY2 and PROBE007. One task per session:
   S358 SITL build + make format (haiku low), then KEY2 (sonnet high) in the same or next session.
