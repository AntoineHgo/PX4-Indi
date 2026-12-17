# Recheck v4 S503: fixes of 19c34cbcca against score files (BLOCKER/MAJOR + finding 23)
Truth: results/p12_refly/r3f/*, results/p12_refly/g3_q67/*, GATE_STATUS.tsv v4.*. Chapters under report/pdf_v4/chapters/. Read-only.

| # | class | location now | verdict | note |
|---|---|---|---|---|
| 1 | BLOCKER | 08:6-22 | CLOSED | G2.ACCEL/ATT not passed; xy PM 44.96-47.94, GM 7.30-8.10, DM 319.1-363.1, z 58.46-62.37 / 16.05-16.23 / 238.5-258.7 match SCORES_R2_G2ACCEL.md; ba446c3a cause labelled |
| 2 | BLOCKER | 08:32-34 | CLOSED | worst PM 49.47 pitch 267 s1, GM 7.82, DM 37.6 match SCORES_R4_G2RATE.md; 51.14/51.15 match |
| 3 | BLOCKER | 08:41 | CLOSED | step, accel, att not passed; rate, yaw step pass |
| 4 | BLOCKER | 08:78-83 | CLOSED | 9/12 of 119, item 4 four shared (0 counted), items 1, 3 none; ba446c3a 34/1/9/15 history (SCORES_INDI.md) |
| 5 | MAJOR | 07:126 | CLOSED | "not passed", matches v4.G2.ATT |
| 6 | MAJOR | C:30 | CLOSED | G2.ATT row present, NOT PASSED, 6/7, 44.96 |
| 7 | MAJOR | 07:236 | CLOSED | STALE marker gone, caption on 84a82071, PID item 4 raw noted (FIGS_G3_V4.md 0/9/0/4/12) |
| 8 | MAJOR | 07:338-389 | CLOSED | 0.223/0.782 m, z 77/119, 0.14-0.57 and 0.71-0.94 m, 0.0167/0.0136, fault 0.229/0.221 vs 0.774/0.785 match FIGS_G3_V4.md; no STALE markers; closing sentence points to items 2, 5 |
| 10 | MAJOR | 08:52-63,70 | CLOSED | 13.77-24.03 %, gap -5.89..-7.02, k1 never 5/6 + 1012, k2 677-972, jerk 8 44.15/44.61 match SCORES_STEP_RP.md |
| 11 | MAJOR | 08:63 | CLOSED | 1023.75-1040.00 ms, 0.12-0.15 % match |
| 12 | MAJOR | 08:88-90 | CLOSED | fails 13,30,34,55,74,82,88,92,102; old cause labelled ba446c3a only |
| 13 | MAJOR | 08:106-107 | CLOSED | 12 fail, 11 INDI only, 147 shared; ba446c3a 15 labelled |
| 14 | MAJOR | 08:123-128 | CLOSED | item 4: 4 (135-138), item 3: 0 (123 was ba446c3a) |
| 15 | MAJOR | 08:36 | CLOSED | y_amp1.0_s3 2.55 Hz, z_amp1.0_s3 0.40 Hz, 8/11 cells, 17 bins, 15 F5 (EXPLAIN_XCHECK_R3F.md) |
| 16 | MAJOR | 08:188 | CLOSED | 0.104-0.120 m/s (SCORES_G5_R1.md) |
| 17 | MAJOR | 08:202-207 | CLOSED | no 271/281/285 ms; 8 of 15 rate-cell hole fails, 280-804 ms match; N4 = Q68 placeholder |
| 19 | MAJOR | C:7 | OPEN | C:9 and C:142 fixed, but C:7 still says "RF ... the re-fly of G2 and G4 on the final freeze ba446c3a". Correct: ba446c3a is a previous freeze (final is 84a82071, GATE_STATUS v4.*) |
| 23 | MINOR | 07:57,406 | CLOSED | key 1 0.03211, key 2 0.03219 = SCORES_R3_G4.md indi_g4_cruise_harsh_s2 |
| N-1 | NEW (cosmetic) | 08:52-53, 64-65, 81-83 | NEW | duplicated lines introduced by the rewrite: "\paragraph{Result.}" twice, the 0986b4b7 raw-step sentence twice, "Item 1 has no failure" twice (80-83). No wrong number |

## Greps
- ba446c3a as final freeze, present tense: only C:7 (above). All other ba446c3a hits in 00, 06, 07, 08, C (and 10) are labelled "earlier/previous/history" or sit in the history table (C:11 declares it).
- N4 numbers: none. N4 appears only as "[pending owner decision Q68]" (07:4,71,522,545; 08:207; C:35,36). No 271/281/285 ms, 9/9 edges or hole counts for N4 in the four chapters.
- STALE/TODO/TBD markers: none left in the chapters.
- Aside (outside the four chapters): 01_introduction.tex:46 still says "items 2, 3 and 5 fail"; final is items 2 and 5.

Counts: CLOSED 17, OPEN 1, NEW 1.
