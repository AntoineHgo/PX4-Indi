# Route check S353 (orchestrator, no agent: route_check_342 is one session old and still applies)

1-3. Shortest path unchanged: P6.FW.GAP -> P6.REFLY2 -> new freeze -> B150/PID60. The difficulty is not a decision
but sizing: the GAP leaf (coder ~$1+) does not fit a ~$1.07 session cap after the startup reads (~$0.45 here).
4. Fresh start: split GAP into session-sized leaves and keep a ready brief on disk so a session launches it at once.
5. Moved since 342: nothing (S352 and S353 were bookkeeping-only sessions).
6. Act: PLAN P6.FW.GAP split into CODE1, CODE2, KEY2, PROBE007; brief design/gap_code1_brief.md. Next session: read
   the startup files, launch that brief immediately, nothing else first. If CODE1 still does not fit one session,
   ask the owner about the session cap (one session >= $2 for CODE1+CODE2).
