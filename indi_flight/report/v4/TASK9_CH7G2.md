# TASK9 ch 7 G2 on freeze 84a82071 (report/pdf_v4/chapters/07_validation.tex)

Sources: results/p12_refly/r3f/{SCORES_R4_G2RATE,REFLY_PITCH400_S1,SCORES_R2_G2ACCEL,SCORES_STEP_RP,EXPLAIN_XCHECK_R3F}.md, GATE_STATUS.tsv v4.G2.*, GATES.md "G2/G4/G5 re-fly on freeze 84a82071"; wording per 06_analysis.tex.

- l.51-55 table rows: ba446c3a values -> 84a82071 values, ba446c3a kept as labelled comparison.
  - G2 rate: worst PM 45.26 -> 49.47 (SCORES_R4_G2RATE, pitch_267hz_s1), passed.
  - G2 att: 7/7 passed -> "6/7 via same cells, PM 44.96; no v4 verdict recorded" (no v4.G2.ATT row in GATE_STATUS.tsv, none in GATES re-fly section).
  - G2 accel: passed -> not passed; xy 6/7 PM 44.96-47.94, z 4/4 PM 58.46-62.37 (SCORES_R2_G2ACCEL).
  - G2 step r/p: 0/6, OS 13.77-24.03 (SCORES_STEP_RP). Step yaw: OS 0.12-0.15, settle 1023.75-1040.00 (SCORES_R4_G2RATE).
- G2 section (l.76-end of G2): whole section rewritten from the sources.
  - Intro: freeze ba446c3a -> 84a82071; accel stated as not passed.
  - Rate: all per-axis ranges, pitch_400hz_s1 re-fly values (REFLY_PITCH400_S1); ba446c3a PM 45.26 and K 8.5 sentence kept as labelled history (K statement from 06_analysis).
  - Dropped (inferred or ba446c3a-only, no R3F source): 0.1 deg/0.1 dB scorer-agreement sentence, "PM within 1 deg by design", loaded-host roll_400 s1 paragraph (44.87 vs 45.84) and its G1 interpretation, "INDI lower PM than PID by 4-7 deg" comparison, "mean drop 4.7 deg", open anomaly x amp2 s1 2.55 Hz bin text, "lowest PM 0.52 above limit".
  - Accel: new numbers, x_amp1.0_s3 failure, G2 att statement, 17 bins / 15 F5 / 2 in A-86 (EXPLAIN_XCHECK_R3F); 95a59131 comparison from 06_analysis.
  - Peak-at-8-Hz test: "not repeated on ba446c3a" -> "not repeated on 84a82071" (kept Unverified; it was not flown on either).
  - Yaw step: new values; truth settle 1231.2, 1322.5, nan replaces the older Unverified sentence.
  - Roll/pitch step: 0/6 both keys, OS 13.77-24.03, settle k1 never x5 + 1012, k2 677-972, gap -5.89 to -7.02, jerk-8 44.15/44.61. Two-cluster seed paragraph dropped (no longer holds on 84a82071 values).

Unverified / to check by owner:
- "predicted lag 4.6-5.0 deg" (from earlier text and EXPLAIN_XCHECK_R3F, not re-derived on 84a82071; sentence says so).
- Note in the old text that the step was "flown again to see whether the freeze changed anything" was replaced by the owner directive wording from 06_analysis (2026-12-12).
- A-86 id taken from the task brief; not checked in ANOMALIES.md.
- ba446c3a numbers in comparisons (45.26, 45.52-48.40, 58.44-61.73, 14.1-25.3, 1038.75-1051.25, 321.3-369.1) carried over from the old text, not re-checked.
