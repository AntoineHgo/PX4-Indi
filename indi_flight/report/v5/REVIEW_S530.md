# S530 review: results -> report/pdf_v5 (diff 93c54aeefe..a8347b0c8e)

Counts: BLOCKER 0, MAJOR 1, MINOR 9. Verdicts of G2 step, G5, G3, G6 agree in 00, 01, 07, 08, 10, B, C and match GATE_STATUS v6.
Paths: chapters are in pdf_v5/chapters; sources are under indi_flight/.

| sev | file:line | text | correct / issue | source |
|---|---|---|---|---|
| MAJOR | 07_validation.tex:491 | largest thrust step "2.0 to 2.9 %" per run | 2.1 to 2.9 (per-run max 2.36, 2.91, 2.05 = 2.1) | build/p17_refly/score/r6/g57_s{1,2,3}.key2.txt |
| MINOR | 10_conclusion.tex:24 | step: overshoot 0.0-1.1 % at centre of gravity | no "scorer changed after the results", no original 6.4-7.7 % beside it | GATES.md post-result scorer change |
| MINOR | 00_summary.tex:36-37; 06_analysis.tex:148 | 00 says "after the results" without the original value; 06 gives the original without saying the change came after the results | state both in both places | same |
| MINOR | 00:36, 06:148, 07:56, 10:24 | "settle 566 to 631 ms" | key 1 unfiltered; key 1 gated value is "never" on 5/6 (604 on one), key 2 gated 569-630. Said only in 07:~162 and 08 | results/p17_step/CG_KEY1.md, CG_KEY2.md |
| MINOR | 07_validation.tex:205-206 (unchanged) | T2: for INDI item 5 position is "0.3 m on every sample from 5 to 10 s" | all v6 fails are the part A peak in the first 5 s; T2 text describes only part B | results/p17_refly/g3/SCORES_INDI.md |
| MINOR | 07_validation.tex:312 | "median 0.002 m in magnitude, median absolute 0.017 m" | signed median -0.002 m; "in magnitude" reads as a second median absolute | SCORES_INDI.md |
| MINOR | 08_limits.tex:112; 07:313; 10:~46 | all eight failures, cause = slow weak-motor rejection | the analysis was on 4d47c8d3 logs; new fails 12 and 78 were not in it (same motor class, not analysed) | GATES.md S529, QUESTIONS.md Q72/Q73 |
| MINOR | C_traceability.tex:42 | G7 "fmu-v5x +156 B flash (22.6 kB left)" | +156 B is over 4d47c8d3; the mode adds 51.4 kB over main (07 says so); row does not say which | results/p17_step/G7_MECH_ac424d5c.md |
| MINOR | 00_summary.tex:7 | "G5 fails on one point: the first status sample" | two N4 results fail: latency 6/9 and hole report 8/9 | results/p17_refly/SCORES_R6.md |
| MINOR | 10_conclusion.tex:13 | "the ... step of G2, G3, G5 and G6 are not passed" | reads as the step of G3/G5/G6; reword | - |

## Stale v5 content
None found presented as current. All grep hits for 4d47c8d3, 45.31, 48.24, 14.1, 23.7, 0.303, 0.430 are labelled history.

## Figures
No changed figure has a wrong freeze in its caption. g4_profiles names no freeze (its section does). p10_* not redrawn: 07 text names ba446c3a, p10_vstep names binary 688d81b6. No old-data figure listed in CHANGES_V6_FIGS.md is left unlabelled.

## Honesty (other)
Item 5 is stated as a peak in the first 5 s; slow settling "cause not shown"; 320-340 ms stated as a failed prediction; no NOT PASSED row softened.

## Numbers checked per chapter (approximate)
- 00: 35 (not G3 84a82071 history)
- 01: 2
- 06: 90 (both margin tables in full)
- 07: 230 (G2, G3 counts/item 4/item 5/RC1, G4, G5, N rows)
- 08: 60
- 09: 1
- 10: 20
- B: 20; C: 25

## Not verified
- G3 figure-analysis numbers in 07 text and captions: median RMS 0.235/0.782, 86 of 119 in z, 0.039/0.049, scatter 0.13-0.60 and 0.71-0.94, fault 0.237/0.230, 0.776/0.786, motor std 0.0171/0.0136. Only CHANGES_V6_FIGS.md states them; no result file found.
- Figure PDF contents and the built indi_report_v5.pdf: not opened.
- 08 weak-motor analysis (10 draws, 0.44-0.60 s, tilt 15-24 deg) and older-freeze history numbers.

## Outcome (S530)
All 10 findings fixed in the chapters, PDF rebuilt (103 pages, no undefined reference). Also added: the open point A-4 (speed factor 4, equality shown for PID only) in 08.
The G3 median change is -0.002 m on key 2 and +0.002 m on key 1; 07 now gives both.
