# Report v5 numbers check against result files (S525, independent reader)

Scope: result files -> report text only. `pdf_v5/chapters/` = `ch/`, `indi_flight/results/p16_refly/` = `P16/`.
One BLOCKER, on the title page (B1, fixed). Gate verdicts agree across chapters 00, 07, 08, 10, B, C and with `GATE_STATUS.tsv` rows v5.*.
FIXED = corrected in the .tex. OPEN = needs judgement, text not changed.

| id | sev | file:line | report says | source says (path:line) | proposed / applied text | status |
|---|---|---|---|---|---|---|
| B1 | BLOCKER | pdf_v5/main.tex:27 (title page) | "Freeze D-FREEZE-84a82071 (84a820713c, sha256 688d81b6)" (v4) | `GATES.md` S521 and S525: D-FREEZE-4d47c8d3, 4d47c8d3b3, cdb0d9c4; G3 on be1ef261 | replaced with these ids | FIXED |
| R1 | MAJOR | ch/08_limits.tex:216 | 14 of 18 chatter cells differ by > 2 % between the two scorers | Value carried from v2 (`pdf_v2/chapters/07_validation.tex:215`). P16 raw outputs `build/p16_refly/score/r3/chat1_*.md` vs `chat2_*.out`, worst-line RMS: 9 of 18 (8 hover, 1 cruise) | "On the RMS of the worst line, 9 of 18 chatter cells (8 hover, 1 cruise) differ by more than 2 % ..." | FIXED |
| R2 | MAJOR | ch/07_validation.tex:469 | o2 to o7, lem6, vstep; "o1 was not part of this set" | lem6 is scenario o1_lemniscate (`P16/SCORES_G5_R1.md:42`); the table (07:63) says o1 to o7 | "the lem6 trajectory (scenario o1_lemniscate)", o1 sentence removed | FIXED |
| R3 | MAJOR | ch/07_validation.tex:128 | "31 deg on that freeze"; no freeze named, reads as the current one | first freeze 0986b4b7 (`ch/08_limits.tex:21`) | "on the first freeze 0986b4b7" | FIXED |
| R4 | MAJOR | ch/08_limits.tex:122 | refused entry "because the stock mode left the body rate above the 1 rad/s entry limit"; "The guard acted as designed" | refusal reason not decoded (`P16/g3b/RC1.md:42`); ch/07:319 says the link rests on code reading and rate values | "the mode refused entry; the body rate left by the stock mode exceeded the 1 rad/s entry limit (peaks ...). That this is the reason rests on the code reading; the reply was not decoded." Drop "acted as designed" or mark it the same way | FIXED (orchestrator) |
| R5 | MINOR | ch/07_validation.tex:22 | four rows have one scorer (accel cells, kill, re-arm, stock regression) | N1, N2, N3, N4 also single scorer (`P16/SCORES_R6.md:16-21`; ch/07:513) | "... kill in flight, re-arm and the rows N1 to N5 have only one scorer" | FIXED |
| R6 | MINOR | ch/06_analysis.tex:77 | worst PM "over all 9 cells" | 15 cells (`P16/SCORES_R4_G2RATE.md:6`); 9 is the number of table rows | "over all 15 cells" | FIXED |
| R7 | MINOR | ch/06_analysis.tex:137 | 8 Hz peak test, no freeze named | earlier freeze, not repeated (ch/07:138, ch/08:31) | added "(on an earlier freeze, not repeated on 4d47c8d3)" | FIXED |
| R8 | MINOR | ch/07_validation.tex:505; ch/08_limits.tex:168 | G5.10 0.054 s / 0 s, no freeze named | `results/p6_g5_10_s311/README.md:21` (earlier freeze) | added "earlier freeze, not repeated" | FIXED |
| R9 | MINOR | ch/08_limits.tex:180 | 50 Hz chatter probe, no freeze named | `results/p6_g4_chatter50_s346/README.md`; ch/07:423 says earlier freeze | added "flown on an earlier freeze" | FIXED |
| R10 | MINOR | ch/07_validation.tex:310 | frozen rpm not flagged because "the command varies less than the MC_INDI_FRZ_T threshold there" | command range on the frozen draws not read; reason taken from the stated limit (`P16/g3b/SCORES_INDI.md:63`). `GATES.md` S525 verdict states it as fact too | "...was not flagged ...; this is the stated limit Q41 (command varying less than MC_INDI_FRZ_T); the command range was not read" | FIXED (orchestrator) |
| R11 | MINOR | ch/08_limits.tex:212 | single-scorer rows: kill, re-arm, accel margins | N1-N5 also single scorer (`P16/SCORES_R6.md:16-21`) | add "The rows N1 to N5 have one scorer each." | FIXED (orchestrator) |
| R12 | MINOR | ch/08_limits.tex:200 (N4/G3 limits) | not mentioned | draw 46, an INDI-only item-5 fail, has a 5 ms sample gap on key 2, as have 19, 48, 123 (`P16/g3b/SCORES_INDI.md:57-59`) | add to sec. Robustness campaign: "Key 2 reports a 5 ms sample gap on draws 19, 46, 48 and 123; draw 46 also failed item 5 in the first batch without it." | FIXED (orchestrator) |
| R13 | MINOR | ch/08_limits.tex (G3) | draw 93 only in ch/07:185 | why the simulation stalled is not known (`P16/g3b/RC1.md:40`) | add one sentence: draw 93 aborted by a simulation stall of unknown cause, re-flown once | FIXED (orchestrator) |
| R14 | MINOR | ch/08_limits.tex (N2, G7) | not mentioned | N2 refusal reason is the last not-ready report about 6 s before the request (`P16/g3b/SCORES_N2L.md:20`); G7 submodule contents not checked, `make check_format` ends rc 2 on a local copy defect (`results/p16_carry/G7_MECH_8051a3ae.md:8,18`; ch/07:5 says "formatting clean") | add to sec. "Limits attached to passing rows" | FIXED (orchestrator) |

Numbers that matched: rate and accel margin tables, step R/P and yaw, G4, G5 R1 and R6 rows, G3 counts, item 4 table,
item 5 draws, rotor-loss timing, G7 counts and flash, B "after 84a82071", C gate table, `\path{}` evidence files
(bare script names and source paths resolve under `P16/score_scripts/`, `bench/report_figs_v3/`, branch `pr/indi-control`).

Not checked: figure-derived statistics of ch/07 "Tracking compared with the PID reference" and the figure captions
(median RMS, effort, weak-motor split, p10 figures); PID and earlier-freeze history numbers; ch/01-05, 09, A.

Layout (pages 1, 11, 53, 57, 58, 71 viewed at 45 dpi; build 98 pages, 0 undefined refs, 3 overfull, none > 20 pt):
figure g3_err_ecdf, right panel, has crowded log tick labels that merge into black blocks, and its caption says
"horizontal (top) and vertical (tail panel)" while the panels are side by side (left ECDF, right exceedance). Caption FIXED; the tick labels are readable in the figure PDF, not changed (MINOR, L1).
