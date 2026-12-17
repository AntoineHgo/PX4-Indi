# r3f: G2/G4 + R1 (G5) + R6 INDI re-fly on binary 688d81b6

What: G2/G4 47 + R1 33 + R6 39 INDI flights on sha256 688d81b6 (binary /tmp/indi_pr_control/build/px4_sitl_indi/bin/px4), per DECISIONS D-R3P-PART3. Strictly sequential.

Launch (from repo root, detached):
    setsid nohup indi_flight/results/p12_refly/r3f/chain.sh > build/r3f_688d_chain.out 2>&1 < /dev/null &
Chain pid: see chain_status.txt history / `pgrep -f '[c]hain.sh'` (pid recorded in the launch report).

Status files: r3f/chain_status.txt (loop start/end UTC, CHAIN DONE), r3f/g2g4_status.txt, r3f/g5_status.txt, r3f/r6_status.txt.
Raw dirs: build/r3f_688d/g2g4/, build/r3f_688d/g5/, build/r3f_688d/r6/ (per-row .out logs in the same dirs/ next to them).
Docker containers: r3f_g2g4_*, r3f_g5_*, r3f_r6_*.

Resume: rerun `indi_flight/results/p12_refly/r3f/chain.sh`; rc-0 cells in each status file are skipped.

Diff vs originals (only these lines differ; wrappers byte-identical):
- g2g4_loop.sh: sha 733fdd59 -> 688d81b6; WRAP/STATUS -> r3f/; OUT -> build/r3f_688d/g2g4; container prefix p98g2g4_ -> r3f_g2g4_ (run and cleanup filter); driver output args ../p12_g2g4/ -> ../r3f_688d/g2g4/.
- g5_loop.sh: sha -> 688d81b6; WRAP/STATUS -> r3f/; OUT -> build/r3f_688d/g5; sed target build/p12_g5/ -> build/r3f_688d/g5/; prefix p12g5_ -> r3f_g5_; driver args ../p12_g5/ -> ../r3f_688d/g5/.
- r6_loop.sh: sha check -> [[ $H == 688d81b6* ]] (old tail check *6647 dropped, it was specific to 733fdd59); WRAP/ST -> r3f/; B -> build/r3f_688d/r6; prefix p12r6_ -> r3f_r6_ (run, G7 gate, cleanup filter). Params file unchanged (p6_g5_7_s327/params.params).
- *_run_wt.sh: unchanged copies.

## Scoring

Scores on binary 688d81b6: SCORES_R2_G2ACCEL.md, SCORES_R4_G2RATE.md, SCORES_R3_G4.md. Last column = S493 (95a59131) key-1 value of the same cell, not p98.
Scripts in score_scripts/ are copies of g2g4/score_scripts/ with this diff: run_r2r4.sh and run_g4.sh raw root build/p12_g2g4 -> build/r3f_688d/g2g4, outputs -> build/r3f_688d/score/{r2,r4,r3}; gen.py S -> build/r3f_688d/score, reference P (last column) -> indi_flight/results/p12_refly/g2g4, chatter reference column -> key 1 with 8-cell rows, and INVALID label for invalid rate cells.
Run: PYTHONPATH=/tmp/f1_pydeps PATH=/usr/bin:$PATH bash score_scripts/run_r2r4.sh; ... G4OUT=build/r3f_688d/score/r3 bash score_scripts/run_g4.sh; /usr/bin/python3 score_scripts/gen.py (repo root).
Result: G2.ACCEL xy 6/7 (x_amp1.0_s3 FAIL, PM 44.96), z 4/4; G2.RATE 14/15 both keys (pitch_400hz_s1 key 1 INVALID, gap 102.5 ms in c); STEP_YAW 3/3; G4 18/18 profiles and chatter on both keys.

## STEP_RP (8 cells, binary 688d81b6)

What: G2.STEP_RP shaped R5 re-fly, same 8 INDI cells as S494 (step_rp/, binary 733fdd59), on binary 688d81b6. Order: roll j4 s1-s3, pitch j4 s1-s3, roll j8 s1, pitch j8 s1.

Launch (from repo root, detached):
    setsid nohup indi_flight/results/p12_refly/r3f/step_loop.sh > build/r3f_688d/step_loop.out 2>&1 < /dev/null &

Status: r3f/step_status.txt (one line per cell: name rc ulg UTC; DONE at end). Raw: build/r3f_688d/step/<cell>/, run logs build/r3f_688d/step/run_<cell>.out. Docker containers: r3f_st_<cell>. Resume: rerun step_loop.sh; rc-0 cells are skipped.

Diff vs step_rp/ originals (only these lines differ; step_run_wt.sh byte-identical to run_wt.sh):
- step_loop.sh: sha 733fdd59 -> 688d81b6; WRAP/STATUS -> r3f/ (step_run_wt.sh, step_status.txt); OUT build/p12_step -> build/r3f_688d/step; driver arg ../p12_step/<cell> -> ../r3f_688d/step/<cell>; container prefix p12st_ -> r3f_st_ (run and cleanup filter).
- Header comment lines 2-3 still mention 733fdd59 and build/p12_step (not updated; the code above is authoritative).

## Scoring G5 (R1 33 + R6 39, binary 688d81b6)
- Tables: `r3f/SCORES_G5_R1.md` (G5.2, G5.3M, G5.3H, G5.5: 33/33 PASS) and `r3f/SCORES_R6.md` (G5.7, G5.8, G5.9K, N1-N5: see tally inside). Each has the S494 (95a59131) value of the same row.
- Commands: `r3f/score_scripts/score_g5_r3f.sh`, `score_r6_r3f.sh`, `score_g5b_n5row_r3f.py`, `score_stopdist_r3f.sh` (S494 recipes, only the raw root changed; `/usr/bin/python3` + `PYTHONPATH=/tmp/f1_pydeps`, no Docker). Raw outputs in `build/r3f_688d/score/` (g5/, r6/).
- Open items: N4 hole report n1n4_fs1 FAIL (285 ms indi_control_status hole per tool; not reproduced by a quick full-log gap check, cause open). G5.9K key 2, G5.9b, G5.9d NOT-COMPUTED (same as S494). linkq1/2 key 1 old-reference FAIL (info, as S494). ESC errorcount check not re-run.
- 2026-12-17 REFLY_PITCH400_S1.md: pitch_400hz_s1 re-flown alone on 688d81b6; key 1 PM 51.14 / GM 8.14 / DM 40.75 ms, key 2 PM 51.15 / GM 8.14 / DM 40.77 ms, both valid PASS (replaces INVALID_PITCH400_S1 count).
