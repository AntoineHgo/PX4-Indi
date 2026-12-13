# Route check 100 (S443, 2026-12-13, supervisor: no verified DONE leaf in 2 sessions)

Read: STATE, PLAN P9 rows, JOURNAL tail 5, open ANOMALIES rows (A-4, A-6, A-34, A-35, A-74), D-OWNER-Q62, D-FREEZE-ba446c3a, route_check_99 head. No logs, code or archives.

1. Shortest path? Yes in direction, no leaf is missing from the plan. Order is the owner's (RS, re-fly, report v3). The delay is wall clock, not wrong work: INDI B150 is 89/150 at ~2.7 min (~2.7 h left), then PID60 and PID item-4 draws, then scoring. Two CPU jobs share one machine, so the RS re-score probably slows the re-fly (and the reverse). P9.6.RS and P9.8 are single big TODO leaves, so nothing counts as DONE while the jobs run: the stall is a leaf-granularity artefact.
2. Cause: D-OWNER-Q62 (re-fly the full B150 + PID60 on a new freeze, D-FREEZE-ba446c3a, with the whole three-part rule for old rows) plus the owner-fixed order that makes the re-score and the re-fly sequential in plan but concurrent in CPU. Secondary: F5/F5b iterations (S436-S439) each needed probe, key 2 and a new binary before the freeze could be declared; the freeze was only fixed S439, so the 150-draw flight started S440.
3. Fresh start: (a) fix scorer amendments T1-T3 (P9.6) BEFORE any F-fix, because the scorers define which draws fail and thus which fixes matter (F5 chase of item 5 ended as a stated limit anyway: D-P95-F4/F3); (b) declare stated limits (F3, F4, F5 onset) at the first probe that misses by design margin, not after 3 probe rounds; (c) fly B150 in chunks of 50 with an interim score so a scorer problem (A-57 false stale trip, rc 1 on draws 75/76) shows after 1 h, not after 7 h; (d) run RS and re-fly staggered or niced.
5. Moved since route_check_99 (that check was S283, P4 stage; gates then unmoved): G2.ACCEL z PASSED (P9.4, 4/4 INDI, 3/3 PID); G2.STEP_RP NOT PASSED on shaped step (P9.1, 0/6); G5.11 removed (P9.2); G3 items classified (P9.3), F1-F5 fixed or stated limits, freeze declared (P9.5, P9.7); G3 T1-T3 scorer amendment keyed twice and written into GATES (P9.6.K1/K2, S442). No G3 verdict yet; no new gate row passed since P8.
6. Drop or simplify:
   - A-4, A-6, A-34, A-35 are open but not on the G3/report-v3 path: mark PARKED with a one-line limit in report ch limits, no work. Keep A-74 (H1 z_rms) only as a v3 limit sentence unless the three-part rule re-flies lemniscate anyway; keep A-57, A-72 as scoring-time checks only.
   - Defer F5 MINORs (5), F5b MINORs, M1 glue-unpinned, F1 MINORs 4 unpinned behaviours, A-75 STEP_RP jerk: all already "no fix asked"; do not open leaves.
   - Defer "unexamined draw 120 167 deg tilt in a stock window" to a v3 limit sentence unless scoring flags it as a verdict-changing draw.
   - STATE: cut Notes "Recorded, not fixed" and Report v2 unverified bullets to archive; they are not read at launch.
   - Do not start P9.9 prose before B150 is scored; but P9.9 skeleton (results-first structure, P8 and P9.1-P9.4 numbers, which are final) can be drafted now as the CPU is busy and the writer is not: that is the one parallel gain available.
   - Do not re-fly PID item-4 draws beyond the minimum (>= 60 draws as the rule says); no extra draws.
7. Split of P9.8 (each finishable in 1-2 sessions; sessions only launch, check status, score):
   - P9.8.a INDI B150 flown (150 draws, rc!=0 draws listed; evidence: status.txt 150/150 + list of rc-nonzero draws). Remaining: ~2.7 h, detached, 1 check session.
   - P9.8.b INDI B150 scored both keys (g3p6_final_score.sh --src build/g3p6/p98_b150, wrappers for early-exit draws), item table + A-57/A-72 closing tests. 1-2 sessions.
   - P9.8.c PID60 flown + scored both keys (new rules). 1-2 sessions (can run while 8.b is scored: only if the CPU is idle).
   - P9.8.d PID item-4 draws >= 60: flown + scored. 1 session.
   - P9.8.e G3 verdict row written in GATES/D- record (PASSED / NOT PASSED per item, stated limits F3/F4/F5 cited), then P9.8.f three-part rule rows on freeze 8bd32ce9: list which position-mode rows are re-flown (list first, 1 session), re-fly + verdicts (1-2 sessions).
   Put P9.6.RS DONE evidence as the 4 RS summaries read (haiku low) so its leaf closes the moment the job ends.
Note: D-FREEZE-ba446c3a re-flies EVERY position-mode row (G2 vel/pos margins, G5.2, G5.3H/M, G5.5, G4 profiles, nominal tracking) because F5 is on their path. This is the largest hidden cost after B150; P9.8.f needs its own size estimate before report v3 can be promised.
