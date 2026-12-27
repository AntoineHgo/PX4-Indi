# G3 re-fly on freeze 4d47c8d3 (binary cdb0d9c4): INDI scores (facts only, no verdict)

Source: `SCORE_SUMMARY_INDI.md` (g3p6_final_score.sh unedited, `--src build/p16_refly/g3`, work dir `score_work/`,
150 draws, master seed 20261207). v4 = 84a82071 (`../../p12_refly/g3_q67/`).
PID = p98 run (`../../p98_refly/SCORES_PID.md`,
reused; sampler_seed equal on all 150 draws). Key 1 and key 2 agree on every draw and item. The fresh key 1/key 2
item results also match the per-flight JSONs in build/p16_refly/g3/checks (no difference).

## READ FIRST: simulated eRPM loss is not detected on this freeze
- Commit b15502d1e1 counts a rising ESC error count as a failed frame only if esc_connectiontype is DShot
  (McIndiControl.cpp line 335). The SITL bridge (GZMixingInterfaceESC.cpp) simulates a lost eRPM frame as
  error count + 1 with the last rpm and a fresh time, and never sets the connection type. All 150 v5 logs show type 0.
- So the module takes the held rpm as good. v4: all 28 erpm_loss draws left INDI (nav_state 23 -> 5) and were
  early-exit. v5: none leaves INDI; all 28 are now
  scored on items 2-5 while flying on a held rpm during the 2 s loss.
- 76 draws have eRPM error count > 0 (28 erpm_loss, 48 other failed-frame draws). Results on them are not a
  like-for-like comparison with v4. Frozen-rpm faults add no error count and are not affected by this.
- Read from code and logs; not re-flown with the connection type set. A real DShot ESC is not tested here.

## Fail counts (key 1 / key 2 / combined)
| item | 4d47c8d3 | of | v4 comb (of) | PID comb (of 150) |
|---|---|---|---|---|
| 1 | 0 / 0 / 0 | 147 | 0 (147) | 0 |
| 2 | 0 / 0 / 0 | 147 | 9 (119) | 7 |
| 3 | 0 / 0 / 0 | 147 | 0 (119) | 1 |
| 4 | 13 / 13 / 13 | 147 | 4 (119) | 150 |
| 5 | 9 / 9 / 9 | 147 | 12 (119) | 3 |

Loss of control (item 1 fail): 0 (v4 0). Early-exit draws: 0 (v4 28). Draws with any fail: 22 (v4 23).
Draws with no fail: 125 (v4: 96 not early exit).

## Failing draws
- Item 1, 2, 3: none.
- Item 4: 13 [15, 22, 41, 87, 89, 114, 118, 125, 135, 136, 137, 138, 139]
- Item 5: 9 [12, 46, 47, 108, 145, 146, 147, 148, 149]

## INDI-only vs shared with PID (draws where INDI has a verdict)
| item | INDI-only | shared | PID-only |
|---|---|---|---|
| 2 | none | none | 4 [21, 105, 107, 120] |
| 3 | none | none | 1 [21] |
| 4 | none | 13 (all) | 134 |
| 5 | 8 [12, 46, 47, 108, 145, 146, 148, 149] | 1 [147] | none |

PID fails on the unscored draws: item 2 [75, 76, 143], item 5 [76, 143]. Item 4 after Q35 C: 0 counted (ITEM4_Q35C.md).

## Against v4
| item | still failing | newly fail | now pass |
|---|---|---|---|
| 2 | none | none | [13, 30, 34, 55, 74, 82, 88, 92, 102] |
| 4 | [135-138] | [22, 41, 89, 114, 118, 125]; NR on v4: [15, 87, 139] | none |
| 5 | [12, 46, 47, 108, 145, 146, 147, 149] | NR on v4: [148] | [54, 100, 102, 138] |

- Draws failing now with no fail on v4: [15, 22, 41, 87, 89, 114, 118, 125, 139, 148].
- Draws failing on v4 with no fail now: [13, 30, 34, 54, 55, 74, 82, 88, 92, 100, 102].
- eRPM error count > 0 among the changed draws: item 2 now pass 13, 34, 55, 74, 88, 92, 102 (not 30, 82);
  item 4 new 15, 87, 114, 139; item 5 new 148, now pass 102 (not 54, 100, 138).
- v4 item-2 fails were 2 Hz lines on p and/or q (sustained); now no flagged window on those nine draws.

## Item 2 / item 5 INDI-only failures (item 2 has none)
Amplitude = key-2 max position error after return (key 1 quiet error agrees within 0.001 m); all pass part B.

| draw | axis | frequency | amplitude | margin to limit | v4 value | eRPM |
|---|---|---|---|---|---|---|
| 12 | position (part A) | n/a | 0.316 m | +0.016 m over 0.3 | 0.345 m | - |
| 46 | position (part A) | n/a | 0.315 m | +0.015 m over 0.3 | 0.800 m | failed frames |
| 47 | position (part A) | n/a | 0.381 m | +0.081 m over 0.3 | 0.368 m | - |
| 108 | position (part A) | n/a | 0.307 m | +0.007 m over 0.3 | 0.533 m | - |
| 145 | position (part A) | n/a | 0.335 m | +0.035 m over 0.3 | 0.644 m | - |
| 146 | position (part A) | n/a | 0.440 m | +0.140 m over 0.3 | 0.406 m | - |
| 148 | position (part A) | n/a | 0.421 m | +0.121 m over 0.3 | NOT REACHED | loss, undetected |
| 149 | position (part A) | n/a | 0.341 m | +0.041 m over 0.3 | 0.954 m | failed frames |

## Unscored (no INDI flight, listed, not dropped)
- 75, 76, 143: rc 1, mode entry refused (RC1.md). Same three as v4. PID flew them.

## Validity
- Key-2 max_dt_s: none above 0.004 s in the 147 scored draws (largest 0.0025 s; v4 largest 0.00375 s).
  So no draw is a dropout draw. ulog dropout records: none in any of the 150 logs; truth gap <= 4 ms, 75/76/143 too.
- status.txt: 147 rc 0, 3 rc 1.

## Not verified
- eRPM finding above: no flight with the connection type set; per-draw effect of the held rpm not analysed.
- PID is the p98 flight, not re-flown. One flight per draw, no spread estimate.
- score_work/ (6 MB, git-ignored by its own .gitignore) holds the re-scored JSONs.
