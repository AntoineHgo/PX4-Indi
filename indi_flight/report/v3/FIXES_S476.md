# Fixes S476 (REVIEW_S476.md)
1 BLOCKER: applied, 06_analysis.tex sec:margin_accel (table + l.96-125) rewritten to ba446c3a (SCORES_R2_G2ACCEL.md, x_amp2 re-fly 48.40); 0986b4b7 30.5-32.8 kept as one named history sentence.
2 MAJOR: applied, 06_analysis.tex sec:margin_rate table and text l.51-90, ba446c3a worst-over-seeds from SCORES_R4_G2RATE.md k1 plus REFLY_HOLES_S472.md re-flies (worst 45.26 roll 400 s2, second scorer 45.28); trend sentence rewritten (no clean PM trend).
3 MAJOR: applied, 06_analysis.tex sec:margin_interp step paragraph: 8bd32ce9 raw 15.8-17.0 % / gap 5.8-6.9, ba446c3a shaped 14.1-25.3 % 0/6; "low phase margin" framing removed; yaw step now 1038.75-1051.25 ms, 0.03-0.08 % (ch 8). 8 Hz peak text kept (same as ch 7/8).
4 MAJOR: applied, z PM 58.44-61.73, GM >= 14.58, DM >= 232.9 (06 table + text).
5 MINOR: applied in report (07_validation.tex:184 Q40 note, C_traceability.tex row added); GATES.md not touched.
6 MINOR: applied, 07_validation.tex:124 and 08_limits.tex:31 -> 0.52 deg.
7 MINOR: applied, 07:256 and 08:103 name freeze 8bd32ce9 (ITEM1.md tree 8bd32ce9b5; ITEM4.md uses the same build/g3p6/b150 campaign).
8 MINOR: applied, 07_validation.tex:56 "Items 1 to 5 fail on 0, 7, 1, 150, 3 of 150 draws".
9 MINOR: applied, 00_summary.tex:30 and 10_conclusion.tex:20 "above 5 % in 6 of 6 flights (0 of 6 pass)".
10 MINOR: not applied (no source re-read for ba446c3a chatter/logging-gap; reviewer gave no direct text change).
Open: figure g2_margins (image) caption/content not regenerated (sources are PNG scripts; may still show 0986b4b7 points); 06 f_c column dropped (no source value on ba446c3a); rate-table GM/DM are min over seeds from k1 scores.
