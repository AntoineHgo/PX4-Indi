# G3 re-fly on freeze 84a82071 (Q67 B150): INDI scores (facts only, no verdict)

Source: `SCORE_SUMMARY_INDI.md` (g3p6_final_score.sh, `--src build/q67_b150`, work dir build/q67_score; 150 draws 0-149, master seed 20261207, binary sha 688d81b6). Reference: ba446c3a re-fly (`../p98_refly/SCORES_INDI.md`) and PID (`../p98_refly/SCORES_PID.md`, reused: same draws and sampler seeds, PID stack unchanged).
Rules as in the p98 summary: key-1 skip-nav-change, early-exit draws item 1 only (items 2-5 NOT REACHED, neither pass nor fail), item-2 key disagreement = FAIL. Key 1 and key 2 agree on every draw and item (no disagreeing draw).

Scored: 147 draws have a key-2 verdict on item 1 (28 early-exit draws item 1 only, so items 2-5 have 119 verdicts). Not computed: 75, 76, 143 (rc 1, INDI entry refused, see RC1.md). The summary header says "150 scored of 150" because it counts rows; the three rc 1 rows are `-` in the per-draw table.

## Fail counts (key 1 / key 2 / combined)
| item | 84a82071 k1 / k2 / comb | ba446c3a comb | PID comb (of 150) |
|---|---|---|---|
| 1 | 0 / 0 / 0 (of 147) | 0 | 0 |
| 2 | 9 / 9 / 9 (of 119) | 34 | 7 |
| 3 | 0 / 0 / 0 (of 119) | 1 | 1 |
| 4 | 4 / 4 / 4 (of 119) | 9 | 150 |
| 5 | 12 / 12 / 12 (of 119) | 15 | 3 |

Pass counts: item 1 147/147; item 2 110 pass, 9 fail; item 3 119 pass, 0 fail; item 4 115 pass, 4 fail; item 5 107 pass, 12 fail (of 119 with a verdict, both keys).
Draws with any fail: 23 (ba446c3a 49). Draws with no fail, not early exit: 96. Early-exit draws: 28 (listed in the summary; same count as ba446c3a). Loss of control (item 1 fail): 0 (LOC count 0, ba446c3a 0, 0986b4b7 4).

## Failing draws (both keys identical)
- Item 1: 0 none
- Item 2: 9 [13, 30, 34, 55, 74, 82, 88, 92, 102]
- Item 3: 0 none
- Item 4: 4 [135, 136, 137, 138]
- Item 5: 12 [12, 46, 47, 54, 100, 102, 108, 138, 145, 146, 147, 149]

## INDI-only vs shared with PID (same-draw, draws where INDI has a verdict; PID lists from SCORES_PID.md)
- Item 2: INDI fails 9; INDI-only 9 [13, 30, 34, 55, 74, 82, 88, 92, 102]; shared 0 []; PID-only 3 [21, 105, 107].
- Item 3: INDI fails 0; INDI-only 0 []; shared 0 []; PID-only 1 [21].
- Item 4: INDI fails 4; INDI-only 0 []; shared 4 [135, 136, 137, 138]; PID-only 115 (all other verdict draws).
- Item 5: INDI fails 12; INDI-only 11 [12, 46, 47, 54, 100, 102, 108, 138, 145, 146, 149]; shared 1 [147]; PID-only 0 [].
- Item 1: 0 vs 0.
  PID fails on draws with no INDI verdict (not in the comparison): item 2 [75, 76, 120, 143]; item 5 [76, 143]; item 4 on all 31 early-exit/unscored draws.
  Item 4 after the Q35 C guard: 0 counted against INDI (4 of 4 shared with PID, INDI lower horizontal RMS on all 4), see ITEM4_Q35C.md.

## Side-by-side with ba446c3a (items 1-5)
| item | 84a82071 | ba446c3a | change |
|---|---|---|---|
| 1 | 0 | 0 | fixed 0, new 0, still failing 0 |
| 2 | 9 | 34 | fixed 28, new 3, still failing 6 |
| 3 | 0 | 1 | fixed 1, new 0, still failing 0 |
| 4 | 4 | 9 | fixed 5, new 0, still failing 4 |
| 5 | 12 | 15 | fixed 4, new 1, still failing 11 |

- Item 1: still failing []; failed before, now passing or not scored []; failing only now [].
- Item 2: still failing [34, 74, 82, 88, 92, 102]; failed before, now passing or not scored [3, 10, 12, 28, 36, 41, 59, 65, 72, 90, 94, 99, 100, 104, 107, 108, 109, 118, 119, 121, 126, 132, 133, 134, 138, 142, 144, 146]; failing only now [13, 30, 55].
- Item 3: still failing []; failed before, now passing or not scored [123]; failing only now [].
- Item 4: still failing [135, 136, 137, 138]; failed before, now passing or not scored [96, 100, 102, 114, 116]; failing only now [].
- Item 5: still failing [12, 46, 47, 100, 102, 108, 138, 145, 146, 147, 149]; failed before, now passing or not scored [18, 78, 104, 113]; failing only now [54].
  Of the ba446c3a-only failures, those draws that are now early-exit or unscored (no verdict on this freeze): {}

## Unscored / NOT COMPUTED (listed, not dropped)
- 75, 76, 143: rc 1 in status.txt (INDI entry refused by the entry rate bound), no INDI flight data, no score. Cause in RC1.md. PID flew them (item 2 fails on all three, item 5 on 76 and 143).
- Early-exit draws (28): item 1 PASS on key 2 and key 1; items 2-5 NOT REACHED.

## Not verified
- PID reference is the p98 PID run (not re-flown on this freeze); same-draw identity checked by sampler_seed on draw 96 only, other draws assumed from the identical master seed and samples dir.
- Failing lists for ba446c3a are read from its SCORES_INDI.md, set differences computed by script, not by re-opening its check files.
- Scorer environment: the first scoring pass in this session ran without scipy on PYTHONPATH (/tmp/indi_pr_pydeps_s482 has none), which made key 1 fail on all 28 early-exit draws; rerun with /tmp/f1_pydeps added fixed it. Normal-draw key files were the 541 files from the earlier attempt, reused after json validity check and not re-scored, but they were scored with the same script rules (they agree key 1 vs key 2 on every draw).
- Why the earlier tally said 3 scored: the 541 files sat in build/q67_b150/checks, while the tally reads WORK_DIR/b150/checks; in addition the early-exit key 1 needs scipy. Inferred from the script, the earlier call itself was not inspected.
