# Ch 6 v4 draft (task 7)

Changed (report/pdf_v4/chapters/06_analysis.tex):
- Rate and acceleration tables: all values `[R3F: pending]` (binary 688d81b6). 95a59131 values only in text, labelled as such (GATES.md l.1028 ff).
- New subsection "Limit of the linear margin model": margins_models.py does not model the C1 synchronised base; PM moved +4-9 deg on 95a59131; model not changed.
- STEP_RP: NOT PASSED 0/6 both keys, OS 14.6-23.8 % vs 5 %, settle >= 685 ms or never vs 450 ms, gap -6.5..-7.6 %; jerk 8 reported only; ba446c3a comparison 14.1-25.3 %. Source: results/p12_refly/step_rp/SCORES.md, GATES.md l.1028.
- STEP_YAW 3/3 on 95a59131 stated as such; final value pending. G4/G5 are not in this chapter file (nothing to placeholder here).
- Figure caption of g2_margins marked pending.

Figure: step_rp_overlay regenerated from build/p12_step ulg (8 flights present). Script bench/report_figs_v3/step_rp_overlay.py repointed to build/p12_step and results/p12_refly/step_rp/SCORES.md; trace OS equals SCORES for all 8. Chapter 6 references it via \cref{fig:step_rp_overlay} (figure float lives in ch 8).

Not done: C_traceability.tex rows still cite ba446c3a (other task). Ch 8 text on step_rp still v3.
Build: report/pdf_v4/build.sh OK, 92 pages, no undefined references (see count above).
