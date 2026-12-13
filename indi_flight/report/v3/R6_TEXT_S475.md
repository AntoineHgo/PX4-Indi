# R6 text changes (freeze ba446c3a) in report v3 ch. 7 and 8

Source: `indi_flight/results/p98_refly/g5b_r6/SCORES.md` (SC), stop distance `scores/n1_stop_distance.txt` (SD, also tabled in SC under N1). Old values = 0986b4b7 (`p6_refly2/SCORES_G5B.md`).

## Source error found
The `S373` columns of the G5.7 and N1 tables in SC hold the s337 (pre-fix) values. Real 0986b4b7: G5.7 thrust 1.2-2.8 %, N1 moving thrust 0.196-0.370 % PASS 3/3. So "N1 moving was 0/3" is true only for s337. The text says "passed with 0.196 to 0.370 %" on 0986b4b7. A note was appended to SC.

## 07_validation.tex
| line (item) | old -> new | SC source |
|---|---|---|
| summary G5.7 | 2.8 %; 1.37 deg -> 3/3; 3.3 %; 1.37 deg (ba446c3a) | G5.7 table |
| summary G5.8 | rc 3/3, link 3/3 0.010 s -> same, tagged by freeze | G5.8 rc, link tables |
| summary G5.9 kill / re-arm | 0.00 ms; 0.00-0.01 % -> 0.00 ms; 0.01 % | G5.9K table |
| summary N1 | 0.20-0.37 %; 0.93 deg -> 9/9; moving 1.45-1.68 %; 0.86 deg, "one scorer" | N1/N4 table |
| summary N2, N3, N4, N5 | N3 adds RMS 0.035-0.129 m; N4 hole report 9/9 (was 2 of 9 failed); "one scorer" on N1-N4 | N2, N3, N4 tables |
| sec G5 intro | "G5.7-G5.10 not flown again" -> G5.7-9 and N1-N5 flown again, G5.10 not tested | SC header |
| G5.7 paragraph | thrust 1.2-2.8 -> 2.1-3.3 %; tilt 1.25-1.37 -> 0.94-1.37 deg; speed 1.65-1.67 -> min 1.6 m/s | G5.7 table |
| G5.8 paragraph | old ref 1.013/1.014 s, 1 of 3 -> 1.011-1.018 s, 0 of 3 (0986b4b7: 1 of 3); added excursion <= 0.032 m (rc), 0.031-0.086 m (link) | G5.8 tables |
| G5.9 kill | adds: stop sample at 0 ms, motors non-zero 4.8-4.9 s until disarm from stock failsafe path; key 2 not computed (KeyError on absent `indi_rate_status`) | G5.9K section |
| G5.9 re-arm | 0.00-0.01 % -> 0.01 %; re-entry thrust 0.01-0.75 -> 0.03-0.09 %; tilt 0.029 -> 0.033 deg; dip 0.0044 -> 0.0000 m | G5.9K table |
| "Rows not flown again" subsection | replaced by "Rows flown again", Unverified note removed | SC header |
| N intro | freeze text; one scorer per row | SC N1/N4 header |
| N1 | moving thrust 0.20-0.37 -> 1.445-1.676 %; tilt 0.84-0.93 -> 0.780-0.857 deg; dip 0.063-0.075 -> 0.077-0.083 m; added stop distance (first below 0.1 m/s 1.290-1.304 m, 0.627-0.638 s, mean 1.299 m vs 1.270 and 1.377; rest after 4.86-5.20 s vs 3.47-3.65 s) | N1 table, SD |
| N3 | adds engaged <= 0.013 s, RMS 0.035-0.129 m, tilt 0.6 / 13.5-13.8 deg | N3 table |
| N4 | holes 271/281 ms -> hole report 9/9, longest 6.25 ms; edges thrust <= 1.861 %, tilt <= 0.198 deg | N4 table |
| N5 | adds overshoot -0.119 to -0.053 m, bounce 0.20 m | N5 table |

## 08_limits.tex (sec:lim_passed)
- G5.8 link sentence: 1.013-1.014 s in 2 of 3, 13-14 ms -> 1.011-1.018 s in 3 of 3, 11-18 ms.
- Entry and mode usage: 0.20-0.37 % -> 1.445-1.676 %.
- Logging gaps: "271 and 281 ms in two exit-silence runs" -> nine exit-silence runs show no gap above 6.25 ms; Unverified note updated to say N4 hole reports were read on ba446c3a.
- G5.11 text unchanged.

## Unverified / left as is
- Marked \textit{Unverified} in text: the attribution of post-kill motor commands to the stock failsafe path (SC says "attribution by status only").
- "heartbeat-to-flag delay 5.26-5.27 s in both stacks" (08_limits) not in SC, left unchanged, not re-checked.
- "after the entry check was added" (ch. 7 subsection) rests on the earlier chapter text; not in SC.
- The summary-table cell for the 0986b4b7 N3/N2/N5 columns uses the old chapter wording (6/6, 9/9, 3/3), which matches SCORES_G5B.md.
- Meaning of the "fs" N1 case is not stated in SC; the text says "a third case (fs)".

Compile: lualatex via latexmk on host into /tmp/o7 (PDF in repo not rebuilt): rc 0, no undefined references.
