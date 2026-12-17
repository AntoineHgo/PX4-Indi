# T9 G5 text, S505

Placeholders "[pending owner decision Q68]" replaced with the Q68 verdict (N4 8/9 NOT PASSED, v4.G5 NOT PASSED). Paths relative to indi_flight/report/pdf_v4/chapters/.

- 00_summary.tex:8: "G5 verdict ... [pending]" -> "G5 verdict is not passed: N4 8 of 9, first status sample 285 ms vs 250 ms allowance"
- 00_summary.tex:28: "N4 and G5 [pending]" -> "N4 not passed (8 of 9 ...; cause search inconclusive), overall G5 not passed"
- 07_validation.tex:4: "N4 row and G5 verdict [pending]" -> "N4 row (8 of 9) and G5 verdict not passed"
- 07_validation.tex:71: three [pending] cells -> "8/9; first status 285 ms vs 250 ms (84a82071)" / "max 222.5 ms, 0/9 over 250 ms (95a59131)" / "not passed"
- 07_validation.tex:444: "overall G5 verdict [pending]" -> "not passed, because of the N4 row"
- 07_validation.tex:522: "N4 row is [pending]" -> "N4 row is not passed (8 of 9)"
- 07_validation.tex:545: "N4 result and verdict [pending]" -> N4 paragraph: 8 of 9, 285 ms vs 250 ms, max/median 285/137.5 (1/9 over) and 222.5/72.5 (0/9), max in-window gap 12.5 ms, cause search inconclusive, no amendment, limit + bring-up item
- 08_limits.tex:204: "N4 hole row is [pending]" -> new paragraph "Latency of the first status sample (N4)", cites \path{results/p12_refly/r3f/N4_CAUSE_Q68.md}
- 10_conclusion.tex:13: "G5 verdict is [pending]" -> "G5 is not passed, because of the N4 row, 8 of 9"
- 10_conclusion.tex:19: "N4 and G5 verdict [pending]" -> "N4 not passed (8 of 9 ...), overall G5 not passed"
- B_review_changes.tex:124: "N4 row and G5 verdict [pending]" -> "N4 row 8 of 9 and G5 verdict not passed (... N4_CAUSE_Q68.md ...)"
- C_traceability.tex:36: N4 "[pending]" -> "NOT PASSED: 8/9 ..."; evidence + R3F/N4_CAUSE_Q68.md, D-OWNER-Q68
- C_traceability.tex:37: G5 overall "[pending]" -> "NOT PASSED (N4)"; "GATE_STATUS.tsv row v4.G5 (open)" -> "(NOT PASSED)"
- 09_bringup.tex:92 (new item, first-flight list): bench measurement of mode entry -> first status sample and -> logger write

Build: `bash indi_flight/report/pdf_v4/build.sh` rc 0, no LaTeX errors, 0 undefined references (only pre-existing overfull-box and font-shape warnings). grep for "Q68]" and "pending owner" in chapters/ returns nothing.

Unverified / flagged:
- The 95a59131 value in the N4 reference column is from the task facts (max 222.5 ms, 0/9 over 250), not re-read from N4_FIRST_STATUS_LATENCY.md.
- B_review_changes.tex:101 ("G5 passed on this freeze", about freeze 95a59131) was left as is; it is history of that freeze, but check it is not read as the final verdict.
- GATE_STATUS.tsv itself was not opened; the text assumes its v4.G5 row says NOT PASSED.
