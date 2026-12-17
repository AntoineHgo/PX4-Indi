# INDI report v4 outline (freeze D-FREEZE-84a82071, binary sha256 688d81b6). Source: PLAN_V4.md section 1

Tree: report/pdf_v4/chapters/*.tex (copy of v3). Evidence: results/p12_pr3, results/p12_refly.

| # | Chapter (file) | v4 status | Fix |
|---|---|---|---|
| 1 | Summary (00_summary) | waits for R3F | new freeze id; G3 and STEP_RP rows ready, RATE/ACCEL/STEP_YAW/G4/G5 take R3F numbers |
| 2 | INDI vs PID (02_background / comparison) | carry over | PID numbers unchanged; INDI side kept, each caption names its old freeze (D-R4-SCOPE) |
| 3 | Architecture (03) | edit | C1 base state, C2 allocator priority/clamp/MPC_THR_MAX, C3 landed, C6 mode shell, C7 stock limits; re-check stock zero-diff after C8 |
| 4 | Inner loop (04) | edit | C1 law, fault hold, C4 stale-rpm bridge (replaces F1), Q67 MeasuredRotor rule, C6 entry bounds and latch |
| 5 | Outer loop (05) | edit | C5 anti-alias accel path, C3 landed handling, check z fix and F5 wording |
| 6 | Validation G2 (06/07) | waits for R3F | RATE/ACCEL/STEP_YAW numbers wait; STEP_RP text edit now (0/6, OS 14.6-23.8 %); 6 cells re-flown after R3F |
| 7 | Validation G3 (07) | edit | full replace from g3_q67 scores: NOT PASSED (items 2, 5); classify items 2, 5, refused draws 75/76/143 |
| 8 | G4, G5, N | waits for R3F | all numbers re-flown on 688d81b6 |
| 9 | Limits (08) | waits for R3F | G3 part editable now; rest after R3F |
| 10 | Bring-up (09) | edit | C6, C7, C9, parameters checked against ROMFS |
| 11 | Conclusion (10) | waits for R3F | verdict rewrite |
| A | History, parameters, review changes, traceability (A, B, C) | edit | add chain ba446c3a -> C1-C9 -> 95a59131 -> Q67 -> 84a82071; traceability rows last |
