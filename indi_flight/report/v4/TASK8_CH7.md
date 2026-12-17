# TASK8 ch7 (G4, G5, N rows) edits

Files: report/pdf_v4/chapters/07_validation.tex, 08_limits.tex. Backups of the pre-edit files: /tmp/07.bak, /tmp/08.bak.
Sources: results/p12_refly/r3f/SCORES_R3_G4.md, SCORES_G5_R1.md, SCORES_R6.md; GATES.md "G2/G4/G5 re-fly on freeze 84a82071"; GATE_STATUS.tsv v4.*.

- Summary table rows G4 profiles, G4 chatter, G5.2, G5.3 hold, G5.3 mission, G5.5, G5.7, G5.8, G5.9 kill, G5.9 re-arm, N1, N2, N3, N5: ba446c3a numbers -> 84a82071 numbers (SCORES_*). N4 row INDI and verdict cells -> [pending owner decision Q68].
- Section G4: freeze/binary -> 84a82071/688d81b6, "timeout discarded" sentence dropped (not in new source); effort numbers (R20 0.007028 / 0.03211 / 0.03219, R4 0.01842 / 0.1329, C20 1.28e-4 / 8.01e-4, clip 0); "both scorers" -> "both keys"; "agree within 0.4 %" and "noise floor" sentences dropped; chatter RMS 6.7 to 6.9e-4 (key 1); figure caption ranges (C20 2.01e-5 to 1.28e-4, R20 0.002645 to 0.007028 %); "20 Hz line stands out in spectra" dropped.
- Section G5: intro, G5.2 (z 0.038, x 0.114, settle 0.08; 2 % band sentence for INDI dropped), G5.3 hold, mission, G5.5 (8 groups, o1 not flown, 0.5685 o2 limit and altitude deviation dropped, 12 m/s offset/integral explanation and its Unverified note dropped), G5.7 (lowest-speed and no-LOC sentences dropped, not re-extracted), G5.8 (key 1 old reference 1 of 3, 1.012/1.016/0.013 s; "within one-hertz sampling" dropped), G5.9 kill (post-kill 4.8 to 4.9 s sentences dropped), re-arm (0.01 %, G5.9b/d not computed; thrust/tilt/dip sentence dropped), "flown again" subsection.
- Section N: lead sentence ("all five pass" -> N4 pending), N1 (new numbers, stop distance), N2 (rule B), N3, N4 paragraph (pending; v3 numbers removed; 0986b4b7 comparison kept), N5.
- 08_limits.tex l.70-72: p10_vstep caption: mixed provenance clause (INDI R3F 688d81b6, PID older build/p10_figflights); rise 0.34 to 0.35 s, overshoot 7.3 to 8.5 % (TASK8_FIGS.md); the "4 to 5 % above 2 m/s at 5 s" and 5 % band claims dropped (no new source).

Unverified / open:
- Intro line 4 ("Of 22 gate rows, 19 passed, 2 did not pass ... 1 not tested") not touched; stale (G2 accel not passed, G5/N4 pending).
- G5.9 re-arm row: the 0.01 % first-second change is taken from the G5.9K table; mapping to the re-arm row and its verdict "passed, one scorer" kept from v3.
- Table verdict cells for rows other than N4 kept from v3; G5 row verdicts not re-stated in sources individually except R1/R6 pass counts.
- Cruise R4 and "worst" values chosen by me as max over the table (key 1 unless stated).
- Vstep overshoot 7.3 to 8.5 % is a figure-script metric, not a gate (TASK8_FIGS.md).
