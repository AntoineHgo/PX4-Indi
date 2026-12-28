# Route check S529 (2026-12-28): P17, re-fly chain ended

**1. Shortest path?** Yes. No flight, firmware change or cause search is needed. Left: G3 write-up (SCORES, item 4 guard on these flights, rc-1 check of
75/76/143, v6.G3 and v6.G6 rows, GATES), then P17.5 report, then the P17.7 owner question. G3 `SCORE_SUMMARY_INDI.md` is still untracked.

**2. Decision behind the difficulty.** The remaining bulk is the report: a new freeze after report v5 was built (Q72 item 4, then D-P17-REFLY-ALL,
DECISIONS.md:960) makes STATE.md:26 move eight chapters to new numbers. v6.G5 NOT PASSED is D-OWNER-Q68 applied again (DECISIONS.md:979): N4 latency
sits near its 250 ms limit, so each new freeze draws it again (v5 9/9, v6 6/9; GATE_STATUS.tsv:33, :45).

**3. A fresh start would** (a) write report verdicts and tables from the score files, with the freeze hash in one place; (b) state before the chain how
much a single-flight row can move: G3 item 5 peak, v6 minus v5, 118 draws: median +0.002 m, sd 0.032 m; (c) fly the fix model's settle claim before the owner relied on it.

**4. Contradictions in the record.**
- Q72 cause text: without the leftover, overshoot 1-2 %, settle 320-340 ms, "not flown" (QUESTIONS.md, "G2.STEP_RP: two causes" (b)). Flown: 0.0-1.1 %
  but settle 566-631 ms (GATE_STATUS.tsv:38). The settle prediction failed. The owner chose A with it in view: P17.7 and the report must say so.
- A-4 is OPEN and "blocks G2 tables at speed 4 and G6" (ANOMALIES.md:13), against the header "Nothing is frozen with an open anomaly that touches it";
  G2 rows are PASSED. `report/04_limits.md:57,91` states this limit; a grep of `report/pdf_v5/chapters/*.tex` for simulation speed / speed factor finds
  nothing. Add the speed-4 limit sentence in P17.5.
- `report/pdf_v5/chapters/00_summary.tex:5` calls 4d47c8d3 the final freeze (0 of 6); lines 36-37 report ac424d5c20. Expected mid-edit; do not build before it is gone.
- STATE.md:22-24 (only STEP_RP and G7 scored, chain in flight) is behind GATE_STATUS.tsv:40-45 and commit 1c0eebb31e.
- D-P17-JERK is overturned by "a trajectory row that gets worse in the re-fly" (DECISIONS.md:958). G3 item 5 went 7 fails (6 INDI-only) to 8 (7). Read here as
  not triggered, and this should be written in GATES: all 8 (12, 47, 78, 108, 145-147, 149) are among the 10 scored weak-motor draws (scale <= 0.765);
  new fails 12 (0.269 to 0.304) and 78 (0.246 to 0.307), 46 now passes (0.379 to 0.257); the all-draw median is unchanged. Draw 147 rose 0.370 to 0.468
  (PID 0.335): report it, no cause shown. PID reference: `build/g3p6/p98_pid/checks`.
- STATE.md:30-31 quotes draws 108/145 passing at the centre of gravity: those are v5 flights (KEY2_CG.md). Label them so in the owner question, not as v6.

**5. Moved since the last check** (route_check_514.md: no gate row). v5: G2 rate/accel/att/yaw, G4, G5, G7, report PASSED; STEP_RP, G3, G6 NOT PASSED.
v6: G2 rate/accel/att/yaw, G4, G7 PASSED; STEP_RP NOT PASSED, now on settle only; G5 NOT PASSED (was PASSED on v5); G3 scored, NOT PASSED on item 5,
row not yet written; G6 follows.

**6. Drop or simplify.**
- Report: change the freeze-dependent verdicts, summary table, and the G3, G5 and step sections; add one v6 verdict table. Where a v6 row only repeats
  the v5 verdict (G2 hover rows, G4), keep the v5 cell tables, labelled 4d47c8d3, with one line giving the v6 worst value. Do not rewrite chapters B and C
  cell by cell. One number review of the changed text only.
- No cause search on draws 12, 78, 147 (Q72 item 5: documented limit), no re-fly of N4 or item 5 cells, no new scorer or key for G3, nothing on deferred anomalies.
- P17.7: one question: push of the local branches, G3/G6, step settle, and G5 newly NOT PASSED on N4.
